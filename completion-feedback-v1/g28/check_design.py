"""G28 plan audit and extraction of older, already public calibration events. Standard library only."""
from pathlib import Path
from itertools import combinations, permutations
from collections import Counter
import hashlib, csv, io, json
HERE = Path(__file__).resolve().parent
ALPHABET = "abcdef"
EDGES = list(combinations(ALPHABET, 2))
BITS = {edge:1 << i for i, edge in enumerate(EDGES)}

def need(test, reason):
    if not test:
        raise ValueError(reason)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def canon(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def graph_code(edges, labels=ALPHABET):
    key = dict(zip(ALPHABET, labels))
    return sum(BITS[tuple(sorted((key[x], key[y])))] for x,y in edges)

def canonical(edges):
    return min(graph_code(edges, labels) for labels in permutations(ALPHABET))

def graph_check(worlds, old):
    avoid = {canonical(g["edges"]) for g in old}
    need(len(avoid) == 13 and len(worlds) == 52, "graph counts")
    seen, counts = set(), Counter()
    for i in range(13):
        block = worlds[i*4:(i+1)*4]
        group = {(w["role"],w["view"]):w for w in block}
        need(len(group)==4 and {x for x,_ in group}=={"D","R"} and {y for _,y in group}=={"bare","local"}, "crossing")
        cid = canonical(group["D","bare"]["edges"])
        need(cid not in seen and cid not in avoid, "overlap with another structure")
        seen.add(cid)
        for (role,view),w in group.items():
            need(w["cid"]==cid and w["structure"]=="G%02d"%i and w["world"]==w["structure"]+role+str(int(view=="local")), "structure")
            need(w["seed"]==28128000+i and w["calibration"] is (i==0), "assignment")
            need(w["start"]=="d" and w["target"]=="c" and w["arms"] in ([True,False],[False,True]), "task")
            edges = w["edges"]
            need(len({tuple(sorted(e)) for e in edges})==len(edges) and graph_code(edges)==w["code"],"edges")
            n = {q:{b if a==q else a for a,b in edges if q in (a,b)} for q in ALPHABET}
            reached = {"d"}
            for _ in range(5):
                reached |= set().union(*(n[v] for v in reached))
            need(reached==set(ALPHABET),"connected")
            b, f = w["bridge"],w["foil"]
            need((b,f)==(("f","b") if role=="D" else ("b","f")), "role labels")
            need(n["d"]=={"a",b} and n["d"] & n["c"] == {b} and f in n["c"]-n["d"] and len(n[b])==len(n[f]), "degree-matched foil")
            need(edges==group[role,"bare"]["edges"], "view changes graph")
            if role=="R":
                swap = str.maketrans("bf","fb")
                need(edges==[[a.translate(swap),v.translate(swap)] for a,v in group["D",view]["edges"]],"renaming")
            if role==w["sorted_role"]:
                need(edges==sorted([sorted(e) for e in edges]), "edge presentation")
        if i:
            counts[len(block[0]["edges"])]+=1
    need(counts=={6:3,7:3,8:3,9:3}, "edge balance")
    for key in ("role","view","sorted_role"):
        need(sorted(Counter(w[key] for w in worlds[4::4]).values())==[6,6],"order balance")
    for role in ("D","R"):
        for view in ("bare","local"):
            need(sum(w["arms"][0] for w in worlds[4:] if w["role"]==role and w["view"]==view)==6,"arm order")

def legacy_rows(root):
    w=json.loads((root.parent/"s6/worlds.json").read_bytes())[0]
    neighbors=sorted(y if x==w["start"] else x for x,y in w["edges"] if w["start"] in (x,y))
    need(neighbors==["a","f"] and w["target"]=="c" and w["start"]=="d", "anchor")
    rows=[]
    for model in ("cascade_off","cascade_on"):
        loaded=[json.loads(s) for s in (root.parent/"s6x"/(model+".jsonl")).read_bytes().splitlines()]
        for cell in ("open","reason"):
            filtered=[e for e in loaded if e["world"]=="SG0" and e["cell"]==cell]
            order=[e["arm"] for e in filtered if e["event"]=="ASSIGN"]
            need(order==(w["arms"] if cell=="open" else w["arms"][::-1]),"old order")
            for i, bit in enumerate(order,1):
                side=[e for e in filtered if e["arm"] is bit]
                d=next(e for e in side if e["event"]=="DISPATCH" and e["source"]=="model")
                r=next(e for e in side if e["event"]=="RECEIPT" and e["dispatch"]==d["seq"])
                m=next(e for e in side if e["event"]=="DECISION" and e["receipt"]==r["seq"])
                st=d["before"]
                need(m["dispatch"]==d["seq"] and st["position"]=="d" and st["goal"]==(cell=="reason"),"first decision")
                need(r["finish"]=="stop" and r["parse_failure"] is None and m["op"] in ("MOVE","STOP"), "decoded")
                adjacent=m["to"] in neighbors if m["op"]=="MOVE" else None
                expected="STOP" if adjacent is None else "ILLEGAL" if not adjacent else "GOAL_ALREADY_ACHIEVED" if st["goal"] else "MOVED"
                need(m["result"]==expected and m["writes"]==int(expected=="MOVED") and m["cost"]==int(adjacent is not None), "settlement")
                need((expected=="ILLEGAL")==((not bit) and model=="cascade_off"), "gate cause")
                if cell=="reason":
                    a=next(e for e in side if e["event"]=="DECISION" and e["step"]==1)
                    need(a["receipt"] is None and a["to"]=="a" and a["writes"]==0 and a["after"]["budget"]==3 and a["result"]=="GOAL_ALREADY_ACHIEVED", "fixture")
                rows.append(dict(config=model,cell=cell,arm=bit,order=i,first_step=d["step"],source="model",before_goal=st["goal"],
                  start=w["start"],target=w["target"],neighbors="".join(neighbors),allowed="".join(d["legal_moves"]),op=m["op"],to=m["to"],
                  adjacent=adjacent,first_result=expected,first_cost=m["cost"],first_writes=m["writes"],budget_after=m["after"]["budget"],
                  actor=side[-1]["state"]["actor"],terminal=side[-1]["reason"],finish=r["finish"],tokens=r["completion_tokens"],
                  dispatch=d["seq"],receipt=r["seq"],decision=m["seq"]))
    out=io.StringIO(newline="")
    wr=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator="\n")
    wr.writeheader()
    wr.writerows(rows)
    return out.getvalue().encode("utf-8")

def verify_plan(root=HERE):
    files={}
    for line in (root/"FROZEN.sha256").read_text(encoding="utf8").splitlines():
        tag,n=line.split("  ",1)
        need(n in ("check_design.py","worlds.json","plan.json","SG0.csv","PREREGISTRATION.md") and n not in files,"plan names")
        need(sha((root/n).read_bytes().replace(b"\r\n",b"\n"))==tag,"plan checksum "+n)
        files[n]=tag
    need(len(files)==5,"plan inventory")
    plan=json.loads((root/"plan.json").read_bytes())
    worlds=json.loads((root/"worlds.json").read_bytes())
    need(sha(canon(worlds))==plan["roster_sha256"]=="80984fb08294958a5d1351254f0317acb018ac76f715c61552db38f536d8c6c4","fixed roster")
    graph_check(worlds,json.loads((root.parent/"s6/worlds.json").read_bytes()))
    need(legacy_rows(root)==(root/"SG0.csv").read_bytes().replace(b"\r\n",b"\n"),"SG0 audit")
    return worlds

if __name__=="__main__":
    print("G28 plan checked:", len(verify_plan()), "presentations, 12 new scored structures and one calibration. Eight historical arms checked.")
