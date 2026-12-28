"""Read-only T32 plan verification, without model access or a numerical package."""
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
 names=''.join(sorted({x for e in edges for x in e}));check(names in ('abcdef','abcdefg'),'vertices')
 matrix={tuple(sorted(e)) for e in edges}
 # Independent construction: relabel the order of vertices rather than permuting every edge.
 return min(sum(1<<k for k,(s,t) in enumerate(combinations(order,2)) if tuple(sorted((s,t))) in matrix)
            for order in permutations(names))
def verify(root):
 plan=read(root/'plan.json');past=read(root/'history.json');x=read(root/'worlds.json')
 check(plan['model_calls_at_freeze']==0 and plan['study']=='T32' and plan['context']==32768 and plan['step']==3,'identity')
 check(h(js(x))==plan['roster_sha256'] and h(js(past))==plan['history_sha256'],'roster hashes')
 check(len(past)==65 and len(x)==13 and [t['world'] for t in x]==['X%02d'%i for i in range(13)],'full census')
 used={(6,code(z['edges'])) for z in past};check(len(used)==65 and all(set(sum(z['edges'],[]))==set('abcdef') for z in past) and Counter(q['batch'] for q in past)=={'s6':13,'g28':13,'t29':13,'t30':13,'t31':13},'historic overlap')
 scored=x[1:];seqs=[]
 for i,q in enumerate(x):
  k=code(q['edges']);check(k==q['structure'] and (7,k) not in used,'graph reused');used.add((7,k))
  check(q['case']=='reason' and q['step']==3 and q['start']=='d' and q['target']=='c' and q['seed']==32122900+i and q['calibration']==(i==0),'fixed state')
  check(q['caps']==dict(E1=4096,E2=4096,G1=4096,G2=4096) and sorted(q['arms'])==['E1','E2','G1','G2'],'budget or arm')
  check(q['disclosure']=={'E1':'explicit','E2':'explicit','G1':'generic','G2':'generic'},'single intervention')
  for letter in 'EG':check([u for u in q['arms'] if u[0]==letter]==[letter+'1',letter+'2'],'order within disclosure')
  e=q['edges'];a={s:set() for s in 'abcdefg'}
  for s,t in e:
   check(s!=t and t not in a[s],'multigraph');a[s].add(t);a[t].add(s)
  b=q['bridge'];check(b in {'b','f'},'bridge')
  check(a['d']=={'a',b} and a['d']&a['c']=={b} and len(e) in (7,8,9,10),'graph constraints')
  reach={'d'}
  for _ in range(6):reach.update(set().union(*(a[y] for y in reach)))
  check(len(reach)==7,'unreachable')
  if i:seqs.append(''.join(u[0] for u in q['arms']))
 check(Counter(seqs)=={s:2 for s in ('EEGG','EGEG','EGGE','GEEG','GEGE','GGEE')},'allocation sequences')
 check(all(sum(s[i]=='E' for s in seqs)==6 for i in range(4)),'period balance')
 check(Counter(len(r['edges']) for r in scored)=={7:3,8:3,9:3,10:3} and len(x[0]['edges'])==8,'density')
 check(Counter((r['bridge'],r['view']) for r in scored)=={(b,v):3 for b in 'bf' for v in ['bare','local']},'representation')
 for f in ('bridge','view'):
  for v in set(q[f] for q in scored):
   check(Counter(q['arms'][0] for q in scored if q[f]==v)=={'E1':3,'G1':3},'first disclosure balance')
 check(sum(sum(q['caps'].values()) for q in x)==212992==plan['maximum_output_tokens'] and plan['maximum_dispatches']==52,'ceiling')
 check(plan['token_gap']==0 and plan['matched_on']=='full_rendered_input_tokens' and plan['scored_blocks']==12 and plan['calibration_blocks']==1,'matching specification')
 check(plan['model']=='cascade_on' and plan['thinking'] is True and plan['temperature']==0 and plan['top_p']==1 and plan['separate_reasoning_budget']==-1 and plan['timeout_seconds']==360,'model settings')
 check(all(type(w['input_tokens']) is int and 0<w['input_tokens']<32768-4096-1 for w in x),'input length')
 check(x[0]['arms']==['E1','G1','G2','E2'] and x[0]['view']=='bare' and x[0]['bridge']=='b','calibration order')
 for size in range(7,11):
  sub=[w for w in scored if len(w['edges'])==size]
  check(sum(w['arms'][0]=='E1' for w in sub) in (1,2) and len(set((w['view'],w['bridge']) for w in sub))==3,'strata')
 check(plan['feedback']=={'E':'explicit','G':'generic'} and plan['fixed_cap']==4096 and plan['primary']=='first_STOP_bounds_E_minus_G','outcome')
 check(h((root/'PREREGISTRATION.md').read_bytes().replace(b'\r\n',b'\n'))==plan['protocol_sha256'],'protocol')
 if (root/'FROZEN.sha256').is_file():
  items={}
  for row in (root/'FROZEN.sha256').read_text('utf8').splitlines():
   tag,n=row.split('  ',1);check(Path(n).name==n and n not in items and h((root/n).read_bytes().replace(b'\r\n',b'\n'))==tag,'file mismatch '+n)
   items[n]=tag
  check(set(items)=={'PREREGISTRATION.md','history.json','plan.json','worlds.json','check_plan.py','score.py','README.md'},'frozen inventory')
 else:raise ValueError('missing frozen manifest')
 return dict(formal_structures=12,calibration_structures=1,prior_shapes_excluded=65,overlap=0,unique_new_shapes=13,dispatch_budget=52,output_ceiling=212992,six_orders_twice=True,observations_at_registration=0,within_graph_token_gap=0)
if __name__=='__main__':print(json.dumps(verify(Path(__file__).resolve().parent),sort_keys=True))
