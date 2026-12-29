import argparse
import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / 'config.json').read_text())
ROLES = CONFIG['roles']
FILES = dict(zip(ROLES, ['trace','history','research','social','01','02','03','04A','04B','audit']))

def now():
    return dt.datetime.now(dt.timezone.utc)

def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf8')

def init(run, host):
    run.mkdir(parents=True)
    for name in ('internal','client','logs'):
        (run / name).mkdir()
    profile = CONFIG['profiles'][host]
    plan = {r: dict(v, model=profile['model']) for r,v in ROLES.items()}
    for role, settings in profile['overrides'].items():
        plan[role].update(settings)
    save(run/'plan.json',dict(host=host,roles=plan,channels=CONFIG['channels']))
    save(run/'access.json',{c:None for c in CONFIG['channels']})
    print(json.dumps(plan,indent=2))

def gate(run, at=None):
    access = json.loads((run/'access.json').read_text())
    channels = json.loads((run/'plan.json').read_text())['channels']
    if not channels or set(access) != set(channels):
        return False
    try:
        return all(0 <= ((at or now())-dt.datetime.fromisoformat(access[c])).total_seconds() < 1800 for c in channels)
    except (TypeError,ValueError):
        return False

def log(run,role,status,action,result,mode,model,effort,tokens):
    if role=='social' and status in ('start','done') and not gate(run):
        raise SystemExit('Social blocked')
    event=dict(at=now().isoformat(),agent=role,status=status,action=action,result=result,mode=mode,model=model,effort=effort,tokens=tokens)
    with (run/'logs'/f'{role}.jsonl').open('a',encoding='utf8') as f:
        print(json.dumps(event,ensure_ascii=False),file=f)

def check(run):
    docs={}
    errors=[]
    for role,name in FILES.items():
        path=run/('client' if role=='proposal' else 'internal')/(name+'.md')
        docs[name]=path.read_text(encoding='utf8') if path.is_file() else ''
        try:
            events=[json.loads(line) for line in (run/'logs'/f'{role}.jsonl').read_text().splitlines()]
            if not all(isinstance(e,dict) for e in events):
                events=[]
        except (OSError, ValueError):
            events=[]
        if not events or any(e.get('agent')!=role or not e.get('action') or not e.get('result') or not (e.get('at') or e.get('timestamp')) for e in events):
            errors.append('log '+role)
        if role=='social' and events and events[-1].get('status')=='blocked':
            if docs[name] or 'social' not in docs.get('trace','').lower():
                errors.append('blocked social coverage')
            continue
        if role=='social':
            try:
                if events[-1]['status']!='done' or not gate(run,dt.datetime.fromisoformat(events[-1]['at'])):
                    errors.append('unverified social')
            except (KeyError,ValueError,TypeError,IndexError,OSError):
                errors.append('invalid social evidence')
        if not docs[name].strip():
            errors.append(path.name)
    if not docs['audit'].startswith('PASS'):
        errors.append('audit')
    if re.search(r'\b[EROSQK]\d+\b|@|Lark|30/40/30|file://|/Users/',docs['04A'],re.I):
        errors.append('client disclosure review')
    rows=[s.strip('|').split('|') for s in docs['trace'].splitlines() if s.startswith('|')][2:]
    if not rows:
        errors.append('empty trace')
    seen=set()
    for row in rows:
        if len(row)!=7 or not all(x.strip() for x in row):
            errors.append('trace columns')
            continue
        for idx,prefix,name in [(0,'E','01'),(1,'O','01'),(2,'R','02'),(3,'S','03'),(5,'Q','04B')]:
            ids=re.findall(r'\b'+prefix+r'\d+\b',row[idx])
            if not ids or any(not re.search(r'\b'+i+r'\b',docs[name]) for i in ids):
                errors.append(name+' '+row[idx])
            seen.update(ids)
        if '## '+row[4].strip() not in docs['04A'].splitlines():
            errors.append('client heading '+row[4])
    for name,prefix in [('01','O'),('02','R'),('03','S'),('04B','Q')]:
        errors.extend(sorted(set(re.findall(r'\b'+prefix+r'\d+\b',docs[name]))-seen))
    return errors

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('command',choices=['init','verify','gate','log','check'])
    parser.add_argument('run',type=Path)
    parser.add_argument('--host',choices=CONFIG['profiles'],default='codex')
    parser.add_argument('--channel')
    parser.add_argument('--role',choices=ROLES)
    parser.add_argument('--status',choices=['start','done','blocked','failed','review'])
    for opt in ('action','result','mode','model','effort'):
        parser.add_argument('--'+opt,default='unknown')
    parser.add_argument('--tokens',type=int)
    a=parser.parse_args()
    r=a.run.resolve()
    if ROOT in [r,*r.parents]:
        parser.error('Use a private run outside the skill')
    if a.command=='init':
        init(r,a.host)
    elif a.command=='verify':
        access=json.loads((r/'access.json').read_text())
        if a.channel not in access:
            parser.error('Unknown channel')
        access[a.channel]=now().isoformat()
        save(r/'access.json',access)
    elif a.command=='gate':
        if not gate(r):
            raise SystemExit('Social blocked')
        print('Fresh attestations. Confirm live session.')
    elif a.command=='log':
        if not a.role or not a.status or 'unknown' in (a.action,a.result):
            parser.error('Provide role, status, action and result')
        log(r,a.role,a.status,a.action,a.result,a.mode,a.model,a.effort,a.tokens)
    else:
        errors=check(r)
        if errors:
            raise SystemExit('\n'.join(errors))
        print('PASS structure and references')

if __name__=='__main__':
    main()
