"""Opt-in local export of activity metadata. No messages, commands, or paths in output."""
import argparse, csv, hashlib, json, sqlite3, re
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter

FIELDS='agent sid tick model calls input_tokens cached_tokens written_tokens output_tokens tools'.split()
def tick(s):
    return int(datetime.fromisoformat(s.replace('Z','+00:00')).timestamp())//300*300

def load(agent,path,seen):
    messages,tools,legacy={}, {}, {}
    prev=[0,0,0,0]
    with path.open('rb') as fh:
        for line in fh:
            if agent=='Codex' and not any(k in line for k in (b'token_usage_record',b'token_count',b'function_call"',b'custom_tool_call"')):continue
            try:
                e=json.loads(line)
                at=tick(e['timestamp'])
            except (ValueError,KeyError,TypeError):continue
            if agent=='Claude':
                if e.get('type')!='assistant':continue
                m=e.get('message') or {}
                for b in m.get('content') or []:
                    if isinstance(b,dict) and b.get('type')=='tool_use' and b.get('id'):tools[b['id']]=at
                u=m.get('usage')
                if not u or not m.get('id') or m.get('model')=='<synthetic>':continue
                messages[m['id']]=(at,m.get('model'),[u.get(k,0) or 0 for k in ('input_tokens','cache_read_input_tokens','cache_creation_input_tokens','output_tokens')])
            else:
                p=e.get('payload',{}); t=p.get('type')
                if t in ('function_call','custom_tool_call') and p.get('call_id'):tools[p['call_id']]=at
                if e.get('type')=='token_usage_record' or t=='token_usage_record':
                    u=p.get('usage') or {}
                    if p.get('response_id') and 'output_tokens' in u:
                        messages[p['response_id']]=(at,p.get('model'),[u.get(k,0) or 0 for k in ('input_tokens','cached_input_tokens','cache_write_input_tokens','output_tokens')])
                elif t=='token_count':
                    u=((p.get('info') or {}).get('total_token_usage') or {})
                    vals=[u.get(k,0) or 0 for k in ('input_tokens','cached_input_tokens','cache_write_input_tokens','output_tokens')]
                    if vals!=prev and all(a>=b for a,b in zip(vals,prev)):
                        legacy[tuple(vals)]=(at,'legacy',[a-b for a,b in zip(vals,prev)])
                        prev=vals
    if messages and all(v[1]=='codex-auto-review' for v in messages.values()):return
    sid=hashlib.sha256(path.stem.encode()).hexdigest()[:16]
    bins={}
    for mid,(at,m,v) in (messages or legacy).items():
        if m=='codex-auto-review':continue
        if not isinstance(mid,tuple):
            if (agent,mid) in seen:continue
            seen.add((agent,mid))
        model=m if m and re.fullmatch(r'[\w.-]{1,80}',m) else 'unspecified'
        nums=bins.setdefault((at,model),[0]*6)
        for i,n in enumerate([1]+v):nums[i]+=n
    for tid,at in tools.items():
        if (agent,tid) in seen:continue
        seen.add((agent,tid))
        bins.setdefault((at,'tools'),[0]*6)[5]+=1
    for (at,model),v in bins.items():
        yield [agent,sid,datetime.fromtimestamp(at,timezone.utc).isoformat(),model,*v]

def export(claude,codex,repo,out):
    paths=[('Claude',p) for p in sorted(claude.glob('*.jsonl'))] if claude else []
    if codex:
        with sqlite3.connect((codex/'state_5.sqlite').resolve().as_uri()+'?mode=ro',uri=True) as db:
            for cwd,p in db.execute("select cwd,rollout_path from threads where cwd like ? order by created_at,id",('%'+repo.name,)):
                file=Path(p.removeprefix('\\\\?\\'))
                if Path(cwd.removeprefix('\\\\?\\')).resolve()!=repo.resolve() or not file.is_file():continue
                if file.suffix=='.jsonl' and file.resolve().is_relative_to(codex.resolve()):paths.append(('Codex',file))
    seen=set();counts=Counter()
    with out.with_suffix('.tmp').open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f);w.writerow(FIELDS)
        for a,p in paths:
            for row in load(a,p,seen):
                counts[a]+=row[4];w.writerow(row)
    if not counts:raise ValueError('No matching samples')
    out.with_suffix('.tmp').replace(out)
    print(dict(counts))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ['repo','claude','codex','out']:parser.add_argument('--'+key,type=Path,required=key in ('repo','out'))
    export(**vars(parser.parse_args()))

