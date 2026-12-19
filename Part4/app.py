"""Local, single-operator review demo. Start with python app.py PATH_TO_ORRERY."""
from pathlib import Path
import os
import sys
import secrets
import subprocess
from uuid import UUID
from threading import Thread
from flask import Flask, jsonify, render_template, request, abort
from verify import run, REVIEWER

ROOT = Path(__file__).resolve().parent


def serve(repo):
    import workflow as wf
    from monitor import Monitor
    from sqlalchemy import text
    app = Flask(__name__)
    app.config.update(TRUSTED_HOSTS=["localhost", "127.0.0.1"], MAX_CONTENT_LENGTH=16384)
    token = secrets.token_urlsafe()
    from scenario import revisions
    revs=revisions(repo)
    subprocess.run(["psql","-v","c="+revs[2],"-v","d="+revs[3],"-v","e="+revs[4],"-X","-q","-w","-v","ON_ERROR_STOP=1","-f",str(ROOT/"examples.sql")],check=True)
    from monitor import git
    with wf.engine.begin() as db:
        for row in db.execute(text("SELECT task_id,commit_sha FROM delivery_version")).all():
            title=git(repo,'show','-s','--format=%s',row.commit_sha)[:140]
            db.execute(text("UPDATE task SET title=:title WHERE task_id=:task"),dict(title=title,task=row.task_id))
            db.execute(text("UPDATE scope_revision SET scope_summary=:summary WHERE task_id=:task"),dict(summary='Review: '+title,task=row.task_id))
    monitor = Monitor(repo)
    from activity import start
    start(app,monitor)
    from followup import register
    register(app,monitor)
    wf.refresh(repo)
    assert len(wf.pending()) == 4
    files = {}
    with wf.engine.connect() as db:
        commits = db.scalars(text("SELECT DISTINCT commit_sha FROM orrery.delivery_version")).all()
    wf.git_counts(repo, commits, files=files)
    patches = {}
    for sha, changed in files.items():
        for i, file in enumerate(changed):
            # Only serve files in the demo's immutable delivery list.
            patches[sha, i] = subprocess.check_output([
                "git", "-C", str(repo), "--literal-pathspecs", "show", "--no-ext-diff",
                "--no-textconv", "--no-color", "--format=", "--unified=3", sha, "--", file["path"]
            ], encoding="utf-8", errors="replace")

    @app.get("/patch/<sha>/<int:index>")
    def patch(sha, index):
        if (sha,index) not in patches:
            abort(404)
        return jsonify(patch=patches[sha,index])

    @app.get("/")
    def index():
        return render_template("index.html", token=token)

    @app.get("/library")
    def library():
        def read(*args):
            return subprocess.check_output(["git","-C",str(repo),*args],encoding="utf-8",errors="replace")
        rev=read("rev-parse","HEAD").strip()
        paths=read("ls-tree","-r","--name-only",rev,"--","docs/decisions","docs/backlog.md").splitlines()
        docs=[]
        for path in paths:
            if path=="docs/backlog.md" or (path.startswith("docs/decisions/") and
                path.split("/")[-1][:5] in {"0062-","0067-","0077-","0078-","0083-"} and path.endswith(".md")):
                docs.append(dict(path=path,body=read("show",rev+":"+path)))
        return jsonify(rev=rev,docs=docs)

    @app.before_request
    def protect():
        if request.method == "POST" and request.headers.get("X-Review-Token") != token:
            abort(403)

    @app.get("/state")
    def state():
        with monitor.lock:
            history = list(reversed(monitor.history))
            model_id = monitor.active[0]
        with wf.engine.connect() as db:
            rows = db.execute(text("""
                SELECT t.readable_code,t.title,d.task_id,d.version_no,d.scope_rev_no,d.commit_sha,
                       (SELECT display_name FROM orrery.execution e JOIN orrery.session USING(session_id)
                        JOIN orrery.participant USING(participant_id)
                        WHERE e.task_id=d.task_id AND e.exec_no=d.exec_no) AS owner,
                       cp.label,cp.counts,rc.verdict,r.summary,r.reviewed_at,
                       d.delivered_at,
                       (SELECT scope_summary FROM orrery.scope_revision s WHERE s.task_id=d.task_id AND s.scope_rev_no=d.scope_rev_no) AS scope,
                       EXISTS(SELECT 1 FROM orrery.scope_authorization s WHERE s.task_id=d.task_id AND s.scope_rev_no=d.scope_rev_no) AS authorized,
                       ARRAY(SELECT up.readable_code FROM orrery.scope_dependency dep
                         JOIN orrery.task up ON up.task_id=dep.up_task_id
                         WHERE dep.down_task_id=d.task_id AND dep.down_scope_rev_no=d.scope_rev_no) AS upstream,
                       (SELECT json_agg(json_build_object('suite',tr.suite,'no',tr.test_no,'result',tr.result,'at',tr.run_at)
                           ORDER BY tr.test_no) FROM orrery.test_run tr
                           WHERE tr.task_id=d.task_id AND tr.version_no=d.version_no) AS tests,
                       q.task_id IS NOT NULL AS pending,
                       ARRAY(SELECT up.readable_code FROM orrery.scope_dependency dep
                         JOIN orrery.task up ON up.task_id=dep.up_task_id
                         WHERE dep.down_task_id=d.task_id AND dep.down_scope_rev_no=d.scope_rev_no
                         AND NOT EXISTS (SELECT 1 FROM orrery.v_accepted_version a
                            WHERE a.task_id=dep.up_task_id AND a.scope_rev_no=dep.up_scope_rev_no)
                       ) AS blockers,
                       (SELECT result FROM orrery.test_run tr WHERE tr.task_id=d.task_id
                         AND tr.version_no=d.version_no ORDER BY test_no DESC LIMIT 1) AS test
                FROM orrery.delivery_version d JOIN orrery.task t USING(task_id)
                LEFT JOIN orrery.technical_inbox q USING(task_id,version_no)
                LEFT JOIN LATERAL (
                    SELECT label,counts FROM orrery.commit_profile
                    WHERE commit_sha=d.commit_sha
                    ORDER BY (model_id=:model) DESC,created_at DESC LIMIT 1
                ) cp ON true
                LEFT JOIN orrery.review_coverage rc ON rc.task_id=d.task_id AND rc.version_no=d.version_no
                    AND rc.kind='technical'
                LEFT JOIN orrery.review r ON r.review_id=rc.review_id
                ORDER BY t.readable_code
            """),dict(model=model_id)).mappings()
            items = [dict(row, files=files[row.commit_sha]) for row in rows]
            agents = [dict(x) for x in db.execute(text("""SELECT participant_id AS id, display_name AS name
                FROM orrery.agent JOIN orrery.participant USING(participant_id) ORDER BY display_name""")).mappings()]
            orders = [dict(x) for x in db.execute(text("SELECT * FROM orrery.work_order ORDER BY id DESC")).mappings()]
        return jsonify(items=items, agents=agents, orders=orders, history=history, busy=monitor.busy.locked(),
                       error=monitor.error, checked=monitor.checked)

    @app.post("/orders")
    def orders():
        body = request.get_json()
        try:
            args = dict(owner=None if body["phase"]=="Backlog" else UUID(body["owner_id"]), title=body["title"].strip(), phase=body["phase"])
            if not 1 <= len(args["title"]) <= 180 or args["phase"] not in ("Backlog","Assigned","In progress","Completed"):
                raise ValueError()
            with wf.engine.begin() as db:
                if args["owner"] and not db.scalar(text("SELECT 1 FROM orrery.agent WHERE participant_id=:owner"),args):
                    raise ValueError()
                if "id" in body:
                    args.update(id=int(body["id"]), rev=int(body["revision"]))
                    result=db.execute(text("""UPDATE orrery.work_order SET title=:title,owner_id=:owner,
                        phase=:phase,revision=revision+1 WHERE id=:id AND revision=:rev"""),args)
                    if not result.rowcount:
                        return jsonify(error="Assignment changed. Reopen it to edit."),409
                else:
                    db.execute(text("""INSERT INTO orrery.work_order(title,owner_id,phase)
                        VALUES(:title,:owner,:phase)"""),args)
        except (KeyError, TypeError, ValueError, AttributeError):
            return jsonify(error="Check title, agent and status."),400
        return jsonify(ok=True)

    @app.post("/sync")
    def sync():
        Thread(target=monitor.sync,daemon=True).start()
        return jsonify(ok=True)

    @app.post("/review")
    def review():
        body = request.get_json()
        try:
            note = body.get("note","").strip()
            if len(note)>1500:
                raise ValueError("Note exceeds 1,500 characters.")
            wf.decide(UUID(body["task_id"]), int(body["scope_rev_no"]), int(body["version_no"]),
                      body["commit_sha"], REVIEWER, body["verdict"], note)
        except (ValueError, TypeError, KeyError, AttributeError):
            return jsonify(error="Review could not be saved. Refresh and check this version."),409
        if app.testing:
            monitor.sync()  # Wait for newly eligible deliveries to be scored.
        else:
            Thread(target=monitor.sync,daemon=True).start()
        return jsonify(ok=True)

    # Replay two actual snapshots to verify the source-change path on request.
    if "--check" in sys.argv:
        monitor.sync(revs[1])
        assert not monitor.error and monitor.head==revs[1]
        monitor.sync()
        assert not monitor.error and len(monitor.history)==3
        monitor.sync()
        assert len(monitor.history)==3
        print("Snapshot replay verified",monitor.history,flush=True)
        if os.environ.get("COURSE_FIXTURE") == "1":
            from scenario import check_workflow
            check_workflow(app, token)
        return
    monitor.start()
    app.run(host="127.0.0.1",port=5194,debug=False,use_reloader=False)


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(strict=True), action=serve)


