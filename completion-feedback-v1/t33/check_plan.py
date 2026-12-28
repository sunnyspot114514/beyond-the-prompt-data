"""Validate the prospective T33 registry with no third-party dependencies or network."""
from pathlib import Path
from collections import Counter
from itertools import combinations,permutations
import hashlib,json,sys
def h(b):return hashlib.sha256(b).hexdigest()
def js(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def reject_duplicate(pairs):
 out=dict(pairs)
 if len(out)!=len(pairs):raise ValueError('repeated key')
 return out
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=reject_duplicate)
def check(x,msg):
 if not x:raise ValueError(msg)
def code(edges):
 names=''.join(sorted({s for pair in edges for s in pair}))
 check(names in ('abcdef','abcdefg'),'node names')
 edge_set={tuple(sorted(x)) for x in edges}
 check(len(edge_set)==len(edges) and all(len(t)==2 and t[0]!=t[1]for t in edge_set),'simple graph')
 return len(names),min(sum(1<<k for k,(s,t)in enumerate(combinations(order,2)) if tuple(sorted((s,t)))in edge_set)for order in permutations(names))
def verify(root):
 plan=read(root/'plan.json');history=read(root/'history.json');worlds=read(root/'worlds.json')
 check(plan['model_calls_at_freeze']==0 and plan['study']=='T33' and plan['context']==32768 and plan['step']==3,'identity')
 check(h(js(worlds))==plan['roster_sha256'] and h(js(history))==plan['history_sha256'],'roster hashes')
 check(len(worlds)==13 and len(history)==78 and Counter(t['batch']for t in history)=={k:13 for k in ('s6','g28','t29','t30','t31','t32')},'history registry')
 used={code(z['edges'])for z in history}
 check(len(used)==78 and Counter(k[0] for k in used)=={6:65,7:13},'prior shapes')
 labels=('EU','EB','GU','GB')
 s=worlds[1:]
 check(worlds[0]['arms']==['EB','GU','EU','GB'] and len(worlds[0]['edges'])==8,'calibration')
 check([a['world']for a in worlds]==['Y%02d'%i for i in range(13)],'world identity')
 for i,q in enumerate(worlds):
  shape=code(q['edges']);check(shape==(7,q['structure']) and shape not in used,'overlap')
  used.add(shape)
  check(q['seed']==33122900+i and q['calibration']is(i==0) and q['step']==3 and q['case']=='reason','seed, calibration or exposure')
  check(q['view'] in ['local','bare'] and q['start']=='d' and q['target']=='c' and q['bridge'] in 'bf','roles')
  check(len(q['arms'])==4 and set(q['arms'])==set(labels),'incomplete crossing')
  check(q['caps']=={k:4096 for k in labels} and q['reasoning']=={'EU':-1,'GU':-1,'EB':3072,'GB':3072},'budget allocations')
  check(q['disclosure']=={'EU':'explicit','EB':'explicit','GU':'generic','GB':'generic'},'feedback coding')
  check(type(q['input_tokens'])is int and 0<q['input_tokens']<32768-4097,'context')
  linked={v:set()for v in 'abcdefg'}
  for x,y in q['edges']:linked[x].add(y);linked[y].add(x)
  check(linked['d']=={'a',q['bridge']} and linked['c']&linked['d']=={q['bridge']},'unique bridge')
  seen={'d'}
  for _ in range(6):seen.update(set.union(*(linked[v]for v in seen)))
  check(len(seen)==7,'connected')
 check(Counter(len(q['edges'])for q in s)=={7:3,8:3,9:3,10:3},'strata')
 check(Counter((q['bridge'],q['view'])for q in s)=={(a,b):3 for a in 'bf' for b in ('local','bare')},'bridge and view')
 sequences=[tuple(q['arms'])for q in s]
 check(Counter(sequences)=={tuple(labels[(k+i)%4]for i in (0,1,3,2)):3 for k in range(4)},'orders')
 check(all(Counter(t[j] for t in sequences)=={v:3 for v in labels}for j in range(4)),'positions')
 pairs=Counter(z for q in sequences for z in zip(q,q[1:]))
 check(pairs=={(i,j):3 for i in labels for j in labels if i!=j},'directed neighbor balance')
 for k in (7,8,9,10):
  sub=[q for q in s if len(q['edges'])==k]
  check(len({tuple(q['arms'])for q in sub})==len(set((q['bridge'],q['view']) for q in sub))==3,'density spread')
 check(sum(sum(q['caps'].values())for q in worlds)==plan['maximum_output_tokens']==212992 and plan['maximum_dispatches']==52,'total limits')
 check(plan['fixed_cap']==4096 and plan['primary']=='scorable_B_minus_U' and plan['budget_tokens']=={'U':-1,'B':3072} and plan['token_gap']==0,'estimand')
 check(plan['calibration_blocks']==1 and plan['scored_blocks']==12 and plan['model']=='cascade_on' and plan['thinking'] is True and plan['temperature']==0 and plan['top_p']==1 and plan['timeout_seconds']==360,'implementation')
 check(h((root/'PREREGISTRATION.md').read_bytes().replace(b'\r\n',b'\n'))==plan['protocol_sha256'],'protocol digest')
 items={}
 for row in (root/'FROZEN.sha256').read_text('utf8').splitlines():
  tag,name=row.split('  ',1)
  check(Path(name).name==name and name not in items and h((root/name).read_bytes().replace(b'\r\n',b'\n'))==tag,'registered file drift')
  items[name]=tag
 check(set(items)=={'PREREGISTRATION.md','history.json','plan.json','score.py','check_plan.py','worlds.json','README.md'},'inventory')
 return dict(formal_structures=12,calibration_structures=1,prior_shapes_excluded=78,overlap=0,unique_new_shapes=13,dispatch_budget=52,output_ceiling=212992,balanced_orders=True,directed_pairs=12,within_graph_token_gap=0,observations_at_registration=0)
if __name__=='__main__':print(json.dumps(verify(Path(__file__).resolve().parent),sort_keys=True))
