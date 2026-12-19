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
        # A small task graph with two independently observed stages.
        step=i//2
        if i%2:
            f=path/'docs'/'task-graph.md'
            f.parent.mkdir(exist_ok=True)
            f.write_text('# Task graph checks\n' + ''.join(
                f'- Task {n}: check visibility.\n- Task {n}: verify dependencies.\n'
                for n in range(step+1)))
            title='Document dependency checks' if i==31 else f'Document graph case {step+1}'
        else:
            changes={
              'src/tasks.py': 'def tasks():\n    return [\n'+''.join(f'        "T{n}",\n' for n in range(step+1))+'    ]\n',
              'src/edges.py': 'def prerequisites():\n    return {\n'+''.join(f'        "T{n}": "T{n-1}",\n' for n in range(1,step+1))+'    }\n',
              'src/graph.py': 'from .tasks import tasks\nfrom .edges import prerequisites\n\ndef display(index_ready):\n    nodes = tasks()\n    edges = prerequisites() if index_ready else None\n    return nodes, edges\n',
              'tests/test_graph.py': 'from src.graph import display\n\ndef test_visible():\n    nodes, edges = display(False)\n    assert edges is None\n'+''.join(f'    assert "T{n}" in nodes\n' for n in range(step+1))}
            if i>=26:
                changes['src/graph.py']=changes['src/graph.py'].replace('    nodes = tasks()', '    # Show the plan while dependency checks are pending.\n    nodes = tasks()')
            if i>=30:
                changes['tests/test_graph.py']+='\ndef test_dependencies():\n    nodes, edges = display(True)\n    assert edges[nodes[-1]] == nodes[-2]\n'
            for name,text in changes.items():
                f=path/name
                f.parent.mkdir(exist_ok=True)
                f.write_text(text)
            title={26:'Check early task visibility',30:'Test dependency refresh'}.get(i,f'Extend task graph to {step+1} nodes')
        git('add','--','.')
        git('commit','-qm',title)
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
                question='Are dependencies current when the task appears?', chosen=other)
    post('/followup',dict(args,model='obsolete'),409)
    post('/followup',dict(args,day='2026-11-02'),400)
    post('/followup',args)
    post('/followup',args,409)
    case, = get('/followup?day=2026-11-01')['cases']
    assert case['suggested']==pick['lane'] and case['chosen']==other and case['tokens']==a['tokens']
    result=dict(id=case['id'],outcome='inconclusive',note='No end-to-end refresh timing recorded')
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
    # An old pass cannot keep a version eligible after a new failure.
    from sqlalchemy import text
    from workflow import engine
    with engine.connect() as db:
        ready = text("SELECT readable_code FROM technical_inbox ORDER BY readable_code")
        assert db.scalars(ready).all() == ['B1','C','D','E']
        db.execute(text("""INSERT INTO test_run(task_id,version_no,test_no,suite,result,run_at)
                    VALUES(:t,:v,3,'regression','fail',now())"""),
                   dict(t=b["task_id"],v=b["version_no"]))
        assert db.scalars(ready).all() == ['C','D','E']
        db.rollback()
        assert db.scalars(ready).all() == ['B1','C','D','E']
    print("PASS: B1 left the inbox after a later failure and returned on rollback")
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
        if "--check" in sys.argv:
            subprocess.run([sys.executable, "-B", "-c",
                "import runpy; ns=runpy.run_path('tests/test_graph.py'); "
                "ns['test_visible'](); ns['test_dependencies']()"],cwd=repo,check=True)
            print("PASS: task names appear before the dependency map is available")
        os.environ.pop('ORRERY_USAGE',None)
        os.environ['COURSE_FIXTURE']='1'
        from verify import run
        from app import serve
        run(repo,action=serve)

