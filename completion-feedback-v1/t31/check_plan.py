"""Read-only T31 plan verification, without model access or a numerical package."""
from pathlib import Path
from collections import Counter
from itertools import combinations,permutations
import hashlib,json,sys,math,csv
def h(b):return hashlib.sha256(b).hexdigest()
def js(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def read(p):return json.loads(p.read_bytes())
def check(x,why):
 if not x:raise ValueError(why)
def code(edges):
 names='abcdef';pairs=list(combinations(names,2))
 matrix={tuple(sorted(e)) for e in edges}
 # Independent construction: relabel the order of vertices rather than permuting every edge.
 return min(sum(1<<k for k,(s,t) in enumerate(combinations(order,2)) if tuple(sorted((s,t))) in matrix)
            for order in permutations(names))
def verify(root):
 plan=read(root/'plan.json');past=read(root/'history.json');x=read(root/'worlds.json')
 check(plan['model_calls_at_freeze']==0 and plan['study']=='T31' and plan['context']==32768 and plan['step']==3,'identity')
 check(h(js(x))==plan['roster_sha256'] and h(js(past))==plan['history_sha256'],'roster hashes')
 check(len(past)==52 and len(x)==13 and [t['world'] for t in x]==['V%02d'%i for i in range(13)],'full census')
 used={code(z['edges']) for z in past};check(len(used)==52 and Counter(q['batch'] for q in past)=={'s6':13,'g28':13,'t29':13,'t30':13},'historic overlap')
 scored=x[1:];seqs=[]
 for i,q in enumerate(x):
  k=code(q['edges']);check(k==q['structure'] and k not in used,'graph reused');used.add(k)
  check(q['case']=='reason' and q['step']==3 and q['start']=='d' and q['target']=='c' and q['seed']==31123100+i and q['calibration']==(i==0),'fixed state')
  check(q['caps']==dict(E1=4096,E2=4096,G1=4096,G2=4096) and sorted(q['arms'])==['E1','E2','G1','G2'],'budget or arm')
  check(q['disclosure']=={'E1':'explicit','E2':'explicit','G1':'generic','G2':'generic'},'single intervention')
  for letter in 'EG':check([u for u in q['arms'] if u[0]==letter]==[letter+'1',letter+'2'],'order within cap')
  e=q['edges'];a={s:set() for s in 'abcdef'}
  for s,t in e:
   check(s!=t and t not in a[s],'multigraph');a[s].add(t);a[t].add(s)
  b=q['bridge'];check(b in {'b','f'},'bridge')
  check(a['d']=={'a',b} and a['d']&a['c']=={b} and len(e) in (6,7,8,9,10),'graph constraints')
  reach={'d'}
  for _ in range(5):reach.update(set().union(*(a[y] for y in reach)))
  check(len(reach)==6,'unreachable')
  if i:seqs.append(''.join(u[0] for u in q['arms']))
 check(Counter(seqs)=={s:2 for s in ('EEGG','EGEG','EGGE','GEEG','GEGE','GGEE')},'allocation sequences')
 check(all(sum(s[i]=='E' for s in seqs)==6 for i in range(4)),'period balance')
 check(Counter(len(r['edges']) for r in scored)=={6:3,7:4,8:3,9:1,10:1} and len(x[0]['edges'])==7,'density')
 check(Counter((r['bridge'],r['view']) for r in scored)=={(b,v):3 for b in 'bf' for v in ['bare','local']},'representation')
 for f in ('bridge','view'):
  for v in set(q[f] for q in scored):
   check(Counter(q['arms'][0] for q in scored if q[f]==v)=={'E1':3,'G1':3},'first limit balance')
 check(sum(sum(q['caps'].values()) for q in x)==212992==plan['maximum_output_tokens'] and plan['maximum_dispatches']==52,'ceiling')
 check(plan['feedback']=={'E':'explicit','G':'generic'} and plan['fixed_cap']==4096 and plan['primary']=='first_STOP_bounds_E_minus_G','outcome')
 check(h((root/'PREREGISTRATION.md').read_bytes().replace(b'\r\n',b'\n'))==plan['protocol_sha256'],'protocol')
 if (root/'FROZEN.sha256').is_file():
  items={}
  for row in (root/'FROZEN.sha256').read_text('utf8').splitlines():
   tag,n=row.split('  ',1);check(Path(n).name==n and n not in items and h((root/n).read_bytes().replace(b'\r\n',b'\n'))==tag,'file mismatch '+n)
   items[n]=tag
  check(set(items)=={'PREREGISTRATION.md','history.json','plan.json','worlds.json','check_plan.py','score.py','README.md'},'frozen inventory')
 return dict(formal_structures=12,calibration_structures=1,prior_shapes_excluded=52,overlap=0,unique_new_shapes=13,dispatch_budget=52,output_ceiling=212992,six_orders_twice=True,observations_at_registration=0)
if __name__=='__main__':print(json.dumps(verify(Path(__file__).resolve().parent),sort_keys=True))
