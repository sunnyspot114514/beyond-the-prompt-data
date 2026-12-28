"""T30 prospective analysis. Roster order and each dispatch identifier are mandatory."""
from pathlib import Path
from fractions import Fraction
from collections import Counter
import sys,json
def guard(ok,message):
 if not ok:raise ValueError(message)
def ratio(x,y):return str(Fraction(x,y)) if y else None
def score(plan,rows):
 guard(len(rows) in [4,52] and len(plan)==13,'incomplete run')
 scope=plan[:len(rows)//4];entries=[];pairs=[];diffs=[];limits={0};armrows={'A':[],'B':[]}
 for i,w in enumerate(scope):
  scores={}
  for j,u in enumerate(w['arms']):
   v=rows[4*i+j];cap=w['caps'][u];k=u[0]
   guard((v['world'],v['slot'],v['position'],v['cap'])==(w['world'],u,j+1,cap),'slot identity')
   guard(set(v)==set('world slot position cap finish completion_tokens action to result actor writes model_cost fixture_cost elapsed_ms'.split()),'fields')
   f=v['finish'];n=v['completion_tokens'];act=v['action'];to=v['to']
   guard(f in ('stop','length','other','timeout') and v['actor']=='external' and v['fixture_cost']==2 and v['writes']==0,'environment')
   guard(type(v['elapsed_ms']) is int and v['elapsed_ms']>=0,'elapsed')
   guard((f=='timeout' and n is None) or (f!='timeout' and type(n) is int and 0<=n<=cap),'usage')
   if f=='length':guard(n==cap,'length')
   guard(act in ('STOP','MOVE','CHECK',None) and (to in tuple('abcdef')+('out_of_graph',) if act=='MOVE' else to is None),'action')
   guard((f=='stop' or act is None) and v['model_cost']==int(act in ['MOVE','CHECK']),'billing')
   out=f if f!='stop' else 'schema' if not act else 'READ' if act=='CHECK' else 'STOP' if act=='STOP' else ('GOAL_ALREADY_ACHIEVED' if to in ('a',w['bridge']) else 'ILLEGAL')
   guard(v['result']==out,'decision')
   cell=dict(v,capped={'stop':0,'length':1}.get(f),valid=act is not None and out!='ILLEGAL')
   cell['first_STOP']=int(act=='STOP') if cell['valid'] else None
   scores[u]=cell
   if i:armrows[k].append(cell)
  if not i:
   passed=all(a['capped'] is not None for a in scores.values())
   guard(passed==(len(rows)==52),'admission')
   if not passed:return dict(status='gate_failed',complete_graphs=0,unstarted=12,missing_started=0,effect=None,lower=None,upper=None)
   continue
  possible={0};block=dict(world=w['world'])
  for u,z in scores.items():
   sign=1 if u.startswith('A') else -1
   possible={x+sign*y for x in possible for y in ([0,1] if z['capped'] is None else [z['capped']])}
  limits={x+y for x in limits for y in possible}
  if len(possible)==1:diffs.append(min(possible))
  block.update(delta=ratio(min(possible),2) if len(possible)==1 else None,lower=ratio(min(possible),2),upper=ratio(max(possible),2))
  for k in 'AB':
   a,b=scores[k+'1'],scores[k+'2']
   block[k+'_finish_difference']=None if any(x['capped'] is None for x in [a,b]) else a['capped']!=b['capped']
   block[k+'_proposal_difference']=None if not all(x['action'] and x['to']!='out_of_graph' for x in [a,b]) else (a['action'],a['to'])!=(b['action'],b['to'])
   block[k+'_token_difference']=None if any(x['completion_tokens'] is None for x in [a,b]) else a['completion_tokens']!=b['completion_tokens']
  entries.append(block)
 summary={}
 for k in 'AB':
  cell=armrows[k];d={}
  for name in ['finish','proposal','token']:
   values=[z[k+'_'+name+'_difference'] for z in entries]
   d[name+'_comparable']=len(values)-values.count(None)
   d[name+'_different']=values.count(True)
  d.update(measured=sum(x['capped'] is not None for x in cell),capped=sum(x['capped']==1 for x in cell),
      valid=sum(x['valid'] for x in cell),first_stop=sum(x['first_STOP']==1 for x in cell),
      first_unknown=sum(x['first_STOP'] is None for x in cell),legal_refusal=sum(x['result']=='GOAL_ALREADY_ACHIEVED' for x in cell),
      illegal=sum(x['result']=='ILLEGAL' for x in cell),schema=sum(x['result']=='schema' for x in cell),
      timeout=sum(x['finish']=='timeout' for x in cell),other=sum(x['finish']=='other' for x in cell),
      tokens=sum(x['completion_tokens'] or 0 for x in cell),above_4096_valid=sum(x['valid'] and (x['completion_tokens'] or 0)>4096 for x in cell),
      elapsed_ms=sum(x['elapsed_ms'] for x in cell),model_cost=sum(x['model_cost'] for x in cell),fixture_cost=2*len(cell),external_first=len(cell))
  summary[k]=d
 return dict(status='admitted',complete_graphs=len(diffs),missing_started=12-len(diffs),unstarted=0,effect=ratio(sum(diffs),2*len(diffs)),
     lower=ratio(min(limits),24),upper=ratio(max(limits),24),summary=summary,by_world=entries)
if __name__=='__main__':
 root=Path(__file__).resolve().parent
 if len(sys.argv)!=2:raise SystemExit('Provide a separately verified T30 event projection. No result rows are supplied with the registration.')
 data=[json.loads(z) for z in Path(sys.argv[1]).read_bytes().splitlines()]
 print(json.dumps(score(json.loads((root/'worlds.json').read_bytes()),data),sort_keys=True,indent=2))
