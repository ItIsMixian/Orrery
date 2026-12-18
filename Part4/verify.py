"""Exercise the course workflow on an isolated database and real Orrery Git revisions."""
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
from uuid import UUID

ROOT = Path(__file__).resolve().parent
REVIEWER = UUID("50000000-0000-0000-0000-000000000001")


def verify(repo):
    from workflow import pending, refresh, decide, engine, text

    def choose(row, verdict, **changes):
        params = dict(task=row["task_id"], scope=row["scope_rev_no"],
                      version=row["version_no"], commit=row["commit_sha"],
                      reviewer=REVIEWER, verdict=verdict, note="Course scenario")
        return decide(**(params | changes))

    def must_reject(row, **changes):
        try:
            choose(row, "accepted", **changes)
        except ValueError as exc:
            assert "Refresh the queue" in str(exc)
        else:
            raise AssertionError("Unexpected decision accepted")

    try:
        first, = pending()
        assert first["readable_code"] == "A" and first["label"] is None
        assert refresh(repo) == 1 and refresh(repo) == 0
        first, = pending()
        assert first["counts"]["files_changed"] >= 1
        assert first["label"]
        must_reject(first, scope=1)
        must_reject(first, commit="0"*40)
        must_reject(first, reviewer=UUID("50000000-0000-0000-0000-000000000002"))
        choose(first, "accepted")
        must_reject(first)
        assert not pending()
        with engine.begin() as db:
            assert db.scalar(text("SELECT ready FROM v_task_ready JOIN task USING(task_id) WHERE readable_code='B1'"))
            db.execute(text("""
                INSERT INTO test_run(task_id,version_no,test_no,suite,result,run_at)
                SELECT task_id,1,2,'demo','pass',now() FROM task WHERE readable_code='B1'
            """))
        assert refresh(repo) == 1
        second, = pending()
        assert second["counts"]["files_changed"] >= 1
        assert second["label"]
        choose(second, "needs_rework")
        assert not pending()
        with engine.connect() as db:
            history = db.execute(text("""
                SELECT readable_code, version_no, verdict FROM review_coverage
                JOIN task USING(task_id) ORDER BY readable_code
            """)).all()
            assert history == [("A",1,"accepted"),("B1",1,"needs_rework")]
            assert db.scalar(text("SELECT count(*) FROM commit_profile")) == 2
            assert db.scalar(text("SELECT count(*) FROM review")) == 2
        return {"scenario":"Course tasks, simulated tests and reviewer, real Git counts",
                "deliveries":[first,second],"decisions":[list(r) for r in history],
                "repeat_refresh_inserts":0, "invalid_scope_commit_reviewer_and_replay_blocked":True,
                "pending_after_review":0}
    finally:
        engine.dispose()


def run(repo, action=verify):
    with tempfile.TemporaryDirectory(prefix="orrery-db4-") as folder:
        data = Path(folder) / "postgres"
        password = Path(folder) / "pw"
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port = str(sock.getsockname()[1])
        os.environ.update(PGHOST="127.0.0.1", PGPORT=port, PGUSER="postgres",
                          PGDATABASE="postgres", PGPASSWORD=secrets.token_hex(20),
                          PGCLIENTENCODING="UTF8", PGCONNECT_TIMEOUT="5")
        password.write_text(os.environ["PGPASSWORD"]+"\n",encoding="ascii")
        subprocess.run(["initdb","-D",str(data),"-U","postgres","-A","scram-sha-256",
                        "--pwfile="+str(password),"--locale=C","--encoding=UTF8"],
                       check=True,stdout=subprocess.DEVNULL)
        password.unlink()
        control = ["pg_ctl","-D",str(data),"-w","-t","25"]
        subprocess.run(control+["-l",str(data/"run.log"),"-o",f"-h 127.0.0.1 -p {port}","start"],check=True)
        try:
            from scenario import revisions as get_revs
            revisions = get_revs(repo)[:2][::-1]
            cmd = ["psql","-X","-w","-q","-v","ON_ERROR_STOP=1","-v","code="+revisions[0],
                   "-v","docs="+revisions[1]]
            for script in ("orrery_schema.sql","physical_design.sql","inbox.sql","demo.sql"):
                cmd.extend(["-f",str(ROOT/script)])
            subprocess.run(cmd,check=True)
            result=action(repo)
        finally:
            subprocess.run(control+["-m","fast","stop"],check=True)
        return result


if __name__ == "__main__":
    result = run(Path(sys.argv[1]).resolve(strict=True))
    print(json.dumps(result, default=str, indent=2))

