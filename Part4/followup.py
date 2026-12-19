"""Evidence for human follow-up. Dates are search filters, never authorship joins."""
from datetime import date, datetime
from zoneinfo import ZoneInfo
from flask import request, jsonify, abort
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
import os
import workflow as wf

DDL = """
CREATE TABLE orrery.day_change(
 model_id text, sha char(40), observed date NOT NULL, subject text NOT NULL,
 lane text NOT NULL CHECK(lane IN ('Code','Docs')),
 files integer NOT NULL, lines bigint NOT NULL,
 PRIMARY KEY(model_id,sha), UNIQUE(model_id,sha,observed,lane));
CREATE INDEX change_by_day ON orrery.day_change(model_id, observed);
CREATE TABLE orrery.followup(
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 observed date NOT NULL, model_id text NOT NULL, sha char(40) NOT NULL,
 suggested text NOT NULL, chosen text NOT NULL CHECK(chosen IN ('Code','Docs')),
 question text NOT NULL CHECK(length(trim(question)) BETWEEN 1 AND 240),
 origin text NOT NULL CHECK(origin IN ('activity','recap')),
 tokens bigint NOT NULL CHECK(tokens>=0), created timestamptz DEFAULT now() NOT NULL,
 FOREIGN KEY(model_id,sha,observed,suggested) REFERENCES orrery.day_change(model_id,sha,observed,lane),
 UNIQUE(observed,sha,question));
CREATE TABLE orrery.followup_result(
 case_id bigint PRIMARY KEY REFERENCES orrery.followup,
 outcome text NOT NULL CHECK(outcome IN ('verified','rework','inconclusive')),
 note text NOT NULL CHECK(length(trim(note)) BETWEEN 1 AND 400),
 recorded timestamptz DEFAULT now() NOT NULL);
"""

def zone():
    return 'America/New_York' if os.getenv('ORRERY_USAGE') else 'UTC'

def index_changes(db,repo,head,mid,frame,groups,centers,dates):
    from monitor import git
    subjects={s[:40]:s[41:201] for s in git(repo,'log','--no-merges','--format=%H %s',head,'--').splitlines()}
    tz=ZoneInfo(zone())
    db.execute(text("""INSERT INTO orrery.day_change(model_id,sha,observed,subject,lane,files,lines)
        VALUES(:m,:h,:d,:s,:l,:f,:n) ON CONFLICT(model_id,sha) DO NOTHING"""),
        [dict(m=mid,h=h,d=datetime.fromtimestamp(int(dates[h]),tz).date(),s=subjects[h],
              l='Docs' if centers.loc[k,'median_code_files']==0 else 'Code',
              f=int(row.files_changed),n=int(row.lines_added+row.lines_removed))
         for (h,row),k in zip(frame.iterrows(),groups)])

def volume(db,d):
    return db.scalar(text("""SELECT coalesce(sum(input_tokens+output_tokens),0)::bigint
        FROM orrery.activity JOIN orrery.session USING(session_id)
        JOIN orrery.participant USING(participant_id)
        WHERE display_name='Codex' AND tick >= (CAST(:d AS timestamp) AT TIME ZONE :tz)
          AND tick < ((CAST(:d AS timestamp)+interval '1 day') AT TIME ZONE :tz)"""),dict(d=d,tz=zone()))

def register(app,monitor):
    with wf.engine.begin() as db:
        db.execute(text(DDL))

    @app.get('/followup')
    def cases():
        try:
            d=date.fromisoformat(request.args['day'])
        except (ValueError,KeyError):
            abort(400)
        with monitor.lock:
            mid=monitor.active[0]
        with wf.engine.connect() as db:
            options=db.execute(text("""SELECT sha,subject,lane,files,lines FROM orrery.day_change
              WHERE model_id=:m AND observed=:d ORDER BY lines DESC,sha"""),dict(m=mid,d=d)).mappings()
            history=db.execute(text("""SELECT f.id,f.observed::text AS day,f.question,f.sha,f.model_id,
              f.tokens,f.suggested,f.chosen,f.origin,r.outcome,r.note,c.subject
              FROM orrery.followup f JOIN orrery.day_change c USING(model_id,sha)
              LEFT JOIN orrery.followup_result r ON r.case_id=f.id
              ORDER BY (r.case_id IS NULL) DESC,f.id DESC""")).mappings()
            return jsonify(model=mid,zone=zone(),tokens=volume(db,d),choices=list(map(dict,options)),
                           cases=list(map(dict,history)))

    @app.post('/followup')
    def save_case():
        x=request.get_json()
        try:
            with monitor.lock, wf.engine.begin() as db:
                if 'id' in x:
                    note=x['note'].strip()
                    if not 1<=len(note)<=400 or x['outcome'] not in ('verified','rework','inconclusive'):
                        abort(400)
                    db.execute(text("""INSERT INTO orrery.followup_result(case_id,outcome,note)
                       VALUES(:id,:outcome,:note)"""),dict(id=int(x['id']),outcome=x['outcome'],note=note))
                else:
                    d=date.fromisoformat(x['day'])
                    if x['model']!=monitor.active[0]:
                        return jsonify(error='Model changed. Reload before saving.'),409
                    q=x['question'].strip()
                    if not 1<=len(q)<=240 or x['chosen'] not in ('Code','Docs') or x['origin'] not in ('activity','recap'):
                        abort(400)
                    row=db.execute(text("""INSERT INTO orrery.followup
                        (observed,model_id,sha,suggested,chosen,question,origin,tokens)
                        SELECT observed,model_id,sha,lane,:chosen,:q,:origin,:tokens
                        FROM orrery.day_change WHERE model_id=:model AND sha=:sha AND observed=:d
                        RETURNING id"""),dict(d=d,model=x['model'],sha=x['sha'],chosen=x['chosen'],
                        q=q,origin=x['origin'],tokens=volume(db,d))).scalar()
                    if row is None:abort(400)
        except IntegrityError:
            return jsonify(error='Duplicate or outdated record. Reload to check the saved result.'),409
        except (AttributeError,TypeError,KeyError,ValueError):
            abort(400)
        return jsonify(ok=True)

