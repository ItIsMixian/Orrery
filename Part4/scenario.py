"""Create a disposable, offline Git project for the public walkthrough."""
from pathlib import Path
import subprocess, tempfile, os, csv, sys
from datetime import datetime,timezone,timedelta

def revisions(repo):
    return subprocess.check_output(['git','-C',str(repo),'log','--format=%H','--no-merges','-5','HEAD'],text=True).splitlines()

def fixture(path):
    path.mkdir()
    def git(*args):
        return subprocess.check_output(['git','-C',str(path),'-c','user.name=Course Demo','-c','user.email=demo@example.invalid','-c','commit.gpgsign=false','-c','core.autocrlf=false','-c','core.hooksPath=disabled-hooks',*args],env=env)
    env=os.environ.copy()
    git('init','-q')
    for i in range(32):
        t=(datetime(2026,11,1,12,tzinfo=timezone.utc)+timedelta(hours=i*9)).isoformat()
        env.update(GIT_AUTHOR_DATE=t,GIT_COMMITTER_DATE=t)
        if i%2:
            f=path/'docs'/'backlog.md';f.parent.mkdir(exist_ok=True);f.write_text('# Checkpoint notes\n'+'- Verify restore\n'*(i+1))
        else:
            for j in range(4):
                f=path/('tests/test_restore.py' if j==0 else f'src/check_{j}.py')
                f.parent.mkdir(exist_ok=True)
                f.write_text('def restore():\n    return '+str(i)+'\n'+'# check\n'*(i*3+j))
        git('add','--','.')
        git('commit','-qm','Update sample '+str(i))
def check_workflow(app, token):
    """Exercise the HTTP handlers against the disposable course database."""
    app.testing = True
    client = app.test_client()

    def get(path):
        response = client.get(path)
        assert response.status_code == 200, path
        return response.get_json()

    def post(path, body, expected=200):
        response = client.post(path, json=body, headers={"X-Review-Token": token})
        assert response.status_code == expected, (path, response.status_code)

    def deliveries():
        state = get("/state")
        assert not state["error"]
        return {row["readable_code"]: row for row in state["items"]}

    def review(row, verdict, expected=200):
        body = {k: row[k] for k in ("task_id", "scope_rev_no", "version_no", "commit_sha")}
        post("/review", dict(body, verdict=verdict, note="Course workflow test"), expected)

    assert client.get("/").status_code == 200
    points = get("/activity")["points"]
    assert len({row[1] for row in points}) == 12
    title = "Investigate sample session " + points[0][1]
    post("/orders", dict(phase="Backlog", title=title))
    state = get("/state")
    order, = [o for o in state["orders"] if o["title"] == title]
    change = dict(id=order["id"], revision=order["revision"], title=title,
                  phase="Assigned", owner_id=state["agents"][0]["id"])
    post("/orders", change)
    post("/orders", change, 409)
    saved, = [o for o in get("/state")["orders"] if o["id"] == order["id"]]
    assert saved["phase"] == "Assigned" and saved["owner_id"] == change["owner_id"]
    print("PASS: 12 sessions, assignment saved, stale edit refused")

    a = get('/followup?day=2026-11-01')
    pick = a['choices'][0]
    other = 'Docs' if pick['lane']=='Code' else 'Code'
    args = dict(day='2026-11-01',sha=pick['sha'],model=a['model'],origin='activity',
                question='Does the latest checkpoint restore?', chosen=other)
    post('/followup',dict(args,model='obsolete'),409)
    post('/followup',dict(args,day='2026-11-02'),400)
    post('/followup',args)
    post('/followup',args,409)
    case, = get('/followup?day=2026-11-01')['cases']
    assert case['suggested']==pick['lane'] and case['chosen']==other and case['tokens']==a['tokens']
    result=dict(id=case['id'],outcome='inconclusive',note='No restore test recorded')
    post('/followup',dict(result,note=' '),400)
    post('/followup',result)
    post('/followup',dict(result,outcome='verified'),409)
    saved, = get('/followup?day=2026-11-02')['cases']
    assert saved['note']==result['note'] and saved['outcome']==result['outcome']
    print('PASS: day, commit, model, override, immutable result, duplicates and stale model')

    before = deliveries()
    a, b = before["A"], before["B1"]
    assert a["pending"] and a["label"] and not b["pending"] and "A" in b["blockers"]
    review(b, "accepted", 409)
    review(a, "accepted")
    review(a, "accepted", 409)
    b = deliveries()["B1"]
    assert b["pending"] and b["label"] and not b["blockers"]
    assert [t["result"] for t in b["tests"]] == ["fail", "pass"]
    review(b, "needs_rework")
    after = deliveries()
    assert after["A"]["verdict"] == "accepted"
    assert after["B1"]["verdict"] == "needs_rework" and not after["B1"]["pending"]
    print("PASS: blocked and duplicate reviews refused, A accepted, B1 scored and returned for changes")


if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='course-sample-') as tmp:
        repo=Path(tmp)/'sample'
        fixture(repo)
        os.environ.pop('ORRERY_USAGE',None)
        os.environ['COURSE_FIXTURE']='1'
        from verify import run
        from app import serve
        run(repo,action=serve)

