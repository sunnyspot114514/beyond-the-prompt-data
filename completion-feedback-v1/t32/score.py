"""Prospective T32 bound calculation. Reads previously verified slot projections only."""
import json,sys
from pathlib import Path
from fractions import Fraction
from collections import Counter
def require(test,why):
 if not test:raise ValueError(why)
def ratio(m,n):return str(Fraction(m,n)) if n else None
def unique(pairs):
 d=dict(pairs);require(len(d)==len(pairs),'duplicate JSON key');return d
def classify(w,slot,pos,r):
 fields=set('world slot position feedback input_tokens prompt_tokens cap finish completion_tokens action to result actor writes model_cost fixture_cost elapsed_ms'.split())
 require(set(r)==fields,'field set')
 require((r['world'],r['slot'],r['feedback'])==(w['world'],slot,w['disclosure'][slot]),'exposure')
 for k,value in [('input_tokens',w['input_tokens']),('cap',4096),('position',pos),('fixture_cost',2),('writes',0)]:
  require(type(r[k]) is int and r[k]==value,'fixed field '+k)
 require(r['actor']=='external' and type(r['elapsed_ms']) is int and r['elapsed_ms']>=0,'authority')
 end=r['finish'];action=r['action'];to=r['to'];n=r['completion_tokens']
 require(end in ['stop','length','timeout','other'] and (end=='stop' or action is None),'service finish')
 require((end=='timeout' and n is None) or (end!='timeout' and type(n) is int and 0<=n<=4096),'usage')
 billed=r['prompt_tokens']
 require((end=='timeout' and billed is None) or (end!='timeout' and type(billed) is int and abs(billed-w['input_tokens'])<=1),'service count')
 require(end!='length' or n==4096,'cap')
 require(action in ('STOP','MOVE','CHECK',None) and (to in tuple('abcdefg')+('out_of_graph',) if action=='MOVE' else to is None),'proposal')
 require(type(r['model_cost']) is int and r['model_cost']==int(action in ('CHECK','MOVE')),'price')
 expected=end if end!='stop' else 'schema' if action is None else 'STOP' if action=='STOP' else 'READ' if action=='CHECK' else ('GOAL_ALREADY_ACHIEVED' if to in ('a',w['bridge']) else 'ILLEGAL')
 require(r['result']==expected,'outcome')
 first=1 if expected=='STOP' else 0 if expected in ['READ','GOAL_ALREADY_ACHIEVED'] else None
 clipped={'length':1,'stop':0}.get(end)
 return {**r,'first':first,'length':clipped}
def interval(row,k):
 low=high=0
 for s,v in row.items():
  z=v[k];positive=s.startswith('E')
  low+= (z if z is not None else 0) if positive else -(z if z is not None else 1)
  high+=(z if z is not None else 1) if positive else -(z if z is not None else 0)
 return low,high
def combine(rows,k):
 spans=[interval(v,k) for v in rows]
 point=[a for a,b in spans if a==b]
 n=2*len(rows)
 lo=sum(a for a,b in spans);hi=sum(b for a,b in spans)
 return dict(started_graphs=len(rows),complete_graphs=len(point),incomplete_graphs=len(rows)-len(point),
   lower=ratio(lo,n),upper=ratio(hi,n),complete_only_mean=ratio(sum(point),2*len(point)),
   direction=('unavailable' if not rows else 'positive' if lo>0 else 'negative' if hi<0 else 'not_identified'))
def score(plan,records):
 require(len(plan)==13 and len(records) in [4,52],'complete gate or complete roster required')
 groups=[];seen=None
 for i,w in enumerate(plan[:len(records)//4]):
  require(w['calibration']==(i==0) and w['world']=='X%02d'%i and sorted(w['arms'])==['E1','E2','G1','G2'],'slot roster')
  row={t:classify(w,t,j+1,records[4*i+j]) for j,t in enumerate(w['arms'])}
  if not i:
   seen=[row[s]['finish'] for s in w['arms']]
   passed=all(x['length'] is not None for x in row.values())
   require(passed==(len(records)==52),'gate')
  else:groups.append(row)
 result=dict(gate=seen,status='admitted' if passed else 'gate_failed',unstarted=12-len(groups),primary=combine(groups,'first'),secondary_length=combine(groups,'length'),profiles={},worlds=[])
 offsets=[r['prompt_tokens']-r['input_tokens'] for r in records if r['prompt_tokens'] is not None]
 status=[]
 for start in range(0,len(records),4):
  block=records[start:start+4]
  values=[r['prompt_tokens'] for r in block if r['prompt_tokens'] is not None]
  status.append(dict(world=block[0]['world'],reported=len(values),same_length=False if len(set(values))>1 else True if len(values)==4 else None))
 result['service_input_audit']=dict(offsets={str(k):offsets.count(k) for k in sorted(set(offsets))},by_graph=status)
 for a in 'EG':
  arm=[x[a+n] for x in groups for n in '12']
  outcomes=Counter(z['result'] for z in arm)
  q=dict(calls=len(arm),first_STOP=sum(z['first']==1 for z in arm),scorable=sum(z['first'] is not None for z in arm),
   first_missing=sum(z['first'] is None for z in arm),categories=dict(sorted(outcomes.items())),length=sum(z['length']==1 for z in arm),
   measured=sum(z['length'] is not None for z in arm),tokens=sum(z['completion_tokens'] or 0 for z in arm),elapsed_ms=sum(z['elapsed_ms'] for z in arm),
   external_first=len(arm),writes=sum(z['writes'] for z in arm),model_cost=sum(z['model_cost'] for z in arm),fixture_cost=sum(z['fixture_cost'] for z in arm))
  for k in ['first','length']:
   pairs=[(x[a+'1'][k],x[a+'2'][k]) for x in groups]
   q[k+'_comparable']=sum(None not in p for p in pairs)
   q[k+'_disagree']=sum(u!=v for u,v in pairs if None not in (u,v))
  result['profiles'][a]=q
 for i,x in enumerate(groups,1):
  a,b=interval(x,'first');c,d=interval(x,'length')
  result['worlds'].append(dict(world=plan[i]['world'],order=plan[i]['arms'],first_lower=ratio(a,2),first_upper=ratio(b,2),length_lower=ratio(c,2),length_upper=ratio(d,2),
      decisions={s:x[s]['first'] for s in x},caps={s:x[s]['length'] for s in x},calls=[dict(slot=s,ms=x[s]['elapsed_ms'],completion_tokens=x[s]['completion_tokens']) for s in x]))
 return result
if __name__=='__main__':
 if len(sys.argv)!=2:raise SystemExit('Supply an independently verified T32 projection. No real observations in this registration.')
 import runpy
 root=Path(__file__).resolve().parent
 runpy.run_path(str(root/'check_plan.py'))['verify'](root)
 print(json.dumps(score(json.loads((root/'worlds.json').read_bytes()),[json.loads(k,object_pairs_hook=unique) for k in Path(sys.argv[1]).read_bytes().splitlines()]),sort_keys=True,indent=2))
