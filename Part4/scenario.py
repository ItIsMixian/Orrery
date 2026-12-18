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
if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='course-sample-') as tmp:
        repo=Path(tmp)/'sample'
        fixture(repo)
        os.environ.pop('ORRERY_USAGE',None)
        os.environ['COURSE_FIXTURE']='1'
        from verify import run
        from app import serve
        run(repo,action=serve)

