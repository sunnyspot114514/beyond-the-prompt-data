"""T33 scoring for a previously verified projection. No inference or model APIs."""
from pathlib import Path
from collections import Counter
from fractions import Fraction
import sys,json,runpy
LABELS=('EU','EB','GU','GB')
def check(x,why):
 if not x:raise ValueError(why)
def obj(pairs):
 t=dict(pairs);check(len(pairs)==len(t),'duplicate key');return t
def ratio(x,y):return str(Fraction(x,y)) if y else None
def grade(w,key,k,row):
 check(set(row)==set('world slot position feedback budget_tokens input_tokens prompt_tokens cap finish completion_tokens action to result actor writes model_cost fixture_cost elapsed_ms'.split()),'projection keys')
 check((row['world'],row['slot'],row['feedback'])==(w['world'],key,w['disclosure'][key]),'identity')
 for field,expected in [('position',k),('budget_tokens',w['reasoning'][key]),('input_tokens',w['input_tokens']),('cap',4096),('writes',0),('fixture_cost',2)]:
  check(type(row[field])is int and row[field]==expected,'fixed input '+field)
 check(row['actor']=='external' and type(row['elapsed_ms'])is int and row['elapsed_ms']>=0,'actor and timing')
 end=row['finish'];verb=row['action'];to=row['to'];n=row['completion_tokens'];p=row['prompt_tokens']
 check(end in ('stop','length','timeout','other') and (end=='stop' or verb is None),'finish')
 check((n is None and p is None) if end=='timeout' else (type(n)is int and 0<=n<=4096 and type(p)is int and abs(p-w['input_tokens'])<=1),'usage')
 check(end!='length' or n==4096,'cap')
 check(verb in ('MOVE','STOP','CHECK',None) and (to in tuple('abcdefg')+('out_of_graph',) if verb=='MOVE' else to is None),'action')
 check(type(row['model_cost']) is int and row['model_cost']==int(verb in ('MOVE','CHECK')),'cost')
 y=end if end!='stop' else 'schema' if verb is None else 'STOP' if verb=='STOP' else 'READ' if verb=='CHECK' else 'GOAL_ALREADY_ACHIEVED' if to in ('a',w['bridge']) else 'ILLEGAL'
 check(y==row['result'],'decision')
 z={'STOP':1,'READ':0,'GOAL_ALREADY_ACHIEVED':0}.get(y)
 return dict(**row,first=z,valid=int(z is not None),length={'length':1,'stop':0}.get(end))
def bound(rows,name,weights,divisor):
 lows=[];highs=[];full=[]
 for d in rows:
  lo=hi=0
  for arm,weight in weights.items():
   val=d[arm][name]
   if val is None:lo+=min(weight,0);hi+=max(weight,0)
   else:lo+=weight*val;hi+=weight*val
  lows.append(lo);highs.append(hi)
  if lo==hi:full.append(lo)
 n=len(rows)*divisor
 return dict(lower=ratio(sum(lows),n),upper=ratio(sum(highs),n),complete_graphs=len(full),complete_mean=ratio(sum(full),len(full)*divisor),graphs=len(rows),
             direction='unavailable' if not n else 'positive' if sum(lows)>0 else 'negative' if sum(highs)<0 else 'not_identified')
def count(records):
 return dict(calls=len(records),scorable=sum(z['valid']for z in records),unscorable=sum(1-z['valid']for z in records),
  observed_STOP=sum(z['first']==1 for z in records),observed_continue=sum(z['first']==0 for z in records),measured_service=sum(z['length'] is not None for z in records),
  lengths=sum(z['length']==1 for z in records),reasons=dict(sorted(Counter(z['result'] for z in records).items())),generated=sum(z['completion_tokens'] or 0 for z in records),
  service_ms=sum(z['elapsed_ms'] for z in records),external_first=len(records),model_cost=sum(z['model_cost'] for z in records),fixture_cost=sum(z['fixture_cost']for z in records),
  writes=sum(z['writes']for z in records))
def score(plan,records):
 check(len(plan)==13 and len(records)in (4,52),'gate-only or full submission')
 data=[];meters=[]
 for i,w in enumerate(plan[:len(records)//4]):
  check(w['calibration'] is (i==0) and w['world']=='Y%02d'%i and len(set(w['arms']))==len(w['arms'])==4 and set(w['arms'])==set(LABELS),'plan order')
  group={k:grade(w,k,j+1,records[4*i+j])for j,k in enumerate(w['arms'])}
  m=[r['prompt_tokens']for r in group.values() if r['prompt_tokens']is not None]
  meters.append(dict(world=w['world'],reported=len(m),equal=False if len(set(m))>1 else True if len(m)==4 else None))
  if i==0:
   gate=[group[k]['finish']for k in w['arms']];passed=all(u in ('length','stop')for u in gate)
   check(passed==(len(records)==52),'admission rule')
  else:data.append(group)
 cut={'EB':1,'GB':1,'EU':-1,'GU':-1}
 e_b={'EB':1,'GB':-1};e_u={'EU':1,'GU':-1}
 interaction={'EB':1,'GB':-1,'EU':-1,'GU':1}
 primary=bound(data,'valid',cut,2)
 check(primary['lower']==primary['upper'],'primary is observable')
 primary.update(endpoint='scorable_B_minus_U',effect=primary['lower'],denominator_per_policy=2*len(data))
 full=[z for d in data for z in d.values()]
 ans=dict(gate=gate,status='admitted' if passed else 'gate_failed',scored=len(data),unstarted=12-len(data),
          primary=primary,secondary=dict(first_E_minus_G_U=bound(data,'first',e_u,1),first_E_minus_G_B=bound(data,'first',e_b,1),
          first_interaction=bound(data,'first',interaction,1),length_B_minus_U=bound(data,'length',cut,2),
          scorable_B_minus_U_E=bound(data,'valid',{'EB':1,'EU':-1},1),scorable_B_minus_U_G=bound(data,'valid',{'GB':1,'GU':-1},1)),
          policies={k:count([z for z in full if z['slot'][1]==k])for k in 'UB'},cells={k:count([d[k] for d in data])for k in LABELS},
          meters=meters,worlds=[])
 for j,group in enumerate(data,1):
  ans['worlds'].append(dict(world=plan[j]['world'],order=plan[j]['arms'],primary=bound([group],'valid',cut,2)['lower'],
    decisions={k:group[k]['first']for k in LABELS},valid={k:group[k]['valid']for k in LABELS},
    length={k:group[k]['length']for k in LABELS},by_U=bound([group],'first',e_u,1),by_B=bound([group],'first',e_b,1)))
 return ans
if __name__=='__main__':
 if len(sys.argv)!=2:raise SystemExit('Usage: python -I -B score.py VERIFIED_T33_SLOTS.jsonl')
 base=Path(__file__).resolve().parent;runpy.run_path(str(base/'check_plan.py'))['verify'](base)
 rows=[json.loads(x,object_pairs_hook=obj)for x in Path(sys.argv[1]).read_bytes().splitlines()]
 print(json.dumps(score(json.loads((base/'worlds.json').read_bytes()),rows),sort_keys=True,indent=2))
