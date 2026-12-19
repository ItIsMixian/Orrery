"""Metadata-only project activity. No inferred session-to-commit attribution."""
import csv, os, re
from pathlib import Path
from sqlalchemy import text
from flask import jsonify
import workflow as wf

def start(app, monitor):
    file=Path(os.environ.get('ORRERY_USAGE',Path(__file__).with_name('sample.csv')))
    with wf.engine.begin() as db:
        db.execute(text("""CREATE TABLE activity (
          session_id uuid REFERENCES session, tick timestamptz, model text,
          calls integer, input_tokens bigint, cached_tokens bigint, written_tokens bigint, output_tokens bigint, tools integer,
          PRIMARY KEY(session_id,tick,model),
          CHECK(least(calls,input_tokens,cached_tokens,written_tokens,output_tokens,tools)>=0));
          CREATE TABLE change_day (model_id text,day date,profile text,n int, PRIMARY KEY(model_id,day,profile));
          CREATE TEMP TABLE stage(agent text,sid text,tick timestamptz,model text,calls int,
           input_tokens bigint,cached_tokens bigint,written_tokens bigint,output_tokens bigint,tools int) ON COMMIT DROP"""))
        with file.open(encoding='utf-8-sig') as f, db.connection.driver_connection.cursor() as cur:
            reader=csv.reader(f)
            assert next(reader)=='agent sid tick model calls input_tokens cached_tokens written_tokens output_tokens tools'.split()
            with cur.copy('COPY stage FROM STDIN') as pipe:
                for row in reader:
                    if row[0] not in ('Claude','Codex') or not re.fullmatch('[0-9a-f]{16}',row[1]) or not re.fullmatch(r'[\w.-]{1,80}',row[3]):
                        raise ValueError('Invalid source row')
                    pipe.write_row(row)
        db.execute(text("""INSERT INTO session(session_id,participant_id,harness_session_ref,opened_at)
            SELECT gen_random_uuid(),participant_id,'usage-'||sid,min(tick) FROM stage s
            JOIN participant p ON p.display_name=s.agent GROUP BY participant_id,sid;
            INSERT INTO activity SELECT session_id,tick,model,calls,input_tokens,cached_tokens,written_tokens,output_tokens,tools
            FROM stage s JOIN participant p ON p.display_name=s.agent JOIN session USING(participant_id)
            WHERE harness_session_ref='usage-'||sid;
            ANALYZE activity"""))
        checks=db.execute(text("""SELECT count(*),count(distinct session_id),sum(calls),sum(output_tokens)
            FROM activity""")).one()
        assert checks[0]>0 and checks[0]==db.scalar(text('SELECT count(*) FROM stage'))
        print('Activity rows, sessions, calls, output',tuple(checks),flush=True)

    @app.get('/activity')
    def metrics():
        with monitor.lock:
            mid=monitor.active[0]
        with wf.engine.connect() as db:
            points=db.execute(text("""SELECT p.display_name, right(s.harness_session_ref,16),
             extract(epoch from tick)::bigint, model,calls,input_tokens,cached_tokens,written_tokens,output_tokens,tools
             FROM activity JOIN session s USING(session_id) JOIN participant p USING(participant_id)
             ORDER BY tick""")).all()
            days=db.execute(text('SELECT day::text,profile,n FROM change_day WHERE model_id=:mid ORDER BY day'),{'mid':mid}).all()
        return jsonify(sample='ORRERY_USAGE' not in os.environ,points=[tuple(r) for r in points],days=[tuple(r) for r in days],model=mid)

def publish(repo,head,model_id,frame,groups,centers):
    from monitor import git
    dates=dict(line.split() for line in git(repo,'log','--no-merges','--format=%H %ct',head,'--').splitlines())
    from datetime import datetime,timezone
    from collections import Counter
    counts=Counter((datetime.fromtimestamp(int(dates[sha]),timezone.utc).date(),
                    'Docs' if centers.loc[k,'median_code_files']==0 else 'Code') for sha,k in zip(frame.index,groups))
    assert sum(counts.values())==len(frame)
    with wf.engine.begin() as db:
        from followup import index_changes
        index_changes(db,repo,head,model_id,frame,groups,centers,dates)
        db.execute(text("""INSERT INTO change_day VALUES(:mid,:day,:profile,:n)
            ON CONFLICT(model_id,day,profile) DO UPDATE SET n=excluded.n"""),
            [dict(mid=model_id,day=d,profile=p,n=n) for (d,p),n in counts.items()])

