"""Offline T29 registration verifier. Does not import inference code or create any result."""
from pathlib import Path
from collections import Counter
from itertools import combinations,permutations
import json,hashlib
ROOT=Path(__file__).resolve().parent
def check(value,reason):
 if not value:raise ValueError(reason)
def sha(b):return hashlib.sha256(b).hexdigest()
def pack(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
def relabel(e):
 return [[a.translate(str.maketrans('bf','fb')),b.translate(str.maketrans('bf','fb'))] for a,b in e]
def code(g):
 v='abcdef';keys={e:i for i,e in enumerate(combinations(v,2))}
 return min(sum(1<<keys[tuple(sorted([q[a],q[b]]))] for a,b in g) for q in (dict(zip(v,item)) for item in permutations(v)))
def verify(root=ROOT):
 record={}
 for row in (root/'FROZEN.sha256').read_text('utf8').splitlines():
  s,q=row.split('  ',1);check(q in {'plan.json','worlds.json','PREREGISTRATION.md','check_design.py','README.md'} and q not in record,'membership')
  check(sha((root/q).read_bytes().replace(b'\r\n',b'\n'))==s,'checksum '+q)
  record[q]=s
 check(len(record)==5,'missing frozen file')
 plan=json.loads((root/'plan.json').read_bytes());cases=json.loads((root/'worlds.json').read_bytes())
 check(sha(pack(cases))==plan['roster_sha256'] and plan['model']=='cascade_on','identity')
 check(plan['prospective'] and plan['model_calls_at_registration']==0,'stage')
 history=[]
 for older in ('s6','g28'):
  old=json.loads((root.parent/older/'worlds.json').read_bytes())
  history.extend([r for r in old if older=='s6' or (r['view']=='bare' and r['role']=='D')])
 seen={code(q['edges']) for q in history}
 check(len(seen)==26 and len(cases)==52,'unseen roster')
 for j in range(13):
  block=cases[4*j:4*j+4];d={w['case']:w for w in block}
  check(set(d)=={'late','sham','early','open'},'paired groups')
  e=d['late']['edges'];shape=code(e)
  check(shape not in seen and len(e)==len({tuple(sorted(k)) for k in e}),'overlap')
  seen.add(shape)
  check(e==d['open']['edges']==d['early']['edges'] and d['sham']['edges']==relabel(e),'graph labels')
  for arm in block:
   check(arm['structure']==shape and arm['world']=='T%02d'%j and arm['seed']==29129000+j and arm['calibration']==(j==0),'world')
   check(arm['caps']=={'A':4096,'B':4096 if arm['case']=='sham' else 8192} and sorted(arm['arms'])==['A','B'],'treatment')
   check(arm['step']=={'late':3,'sham':3,'early':2,'open':1}[arm['case']],'timing')
   n={v:{y if x==v else x for x,y in arm['edges'] if v in (x,y)} for v in 'abcdef'}
   check(arm['view']==d['late']['view'] and arm['start']=='d' and arm['target']=='c' and n['d']=={'a',arm['bridge']} and n['d']&n['c']=={arm['bridge']},'route')
   reached={'d'}
   for _ in range(5):reached.update(set().union(*(n[x] for x in list(reached))))
   check(len(reached)==6,'connectivity')
 for name in ('open','late','early','sham'):
  area=[u for u in cases[4:] if u['case']==name]
  check(Counter(q['arms'][0] for q in area)=={'A':6,'B':6},'execution balance')
  check(Counter(len(q['edges']) for q in area)=={6:3,7:3,8:3,9:3},'density')
  check(Counter((q['bridge'],q['view']) for q in area)=={(k,v):3 for k in ('b','f') for v in ('bare','local')},'label balance')
  check(Counter(ix%4 for ix,q in enumerate(cases[4:]) if q['case']==name)=={i:3 for i in range(4)},'order')
  for f in ('view','bridge'):
   for v in set(q[f] for q in area):check(Counter(q['arms'][0] for q in area if q[f]==v)=={'A':3,'B':3},'stratification')
 check(sum(sum(q['caps'].values()) for q in cases)==585728,'ceiling')
 return dict(structures=12,calibration_structures=1,planned_pairs=52,planned_model_calls=104,old_graph_overlap=0,results_in_registration=0)
if __name__=='__main__':print(json.dumps(verify(),sort_keys=True))
