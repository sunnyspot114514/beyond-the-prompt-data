"""Rebuild the published completion-feedback tables with the Python standard library."""
import argparse
import csv
import hashlib
import io
import json
import itertools
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "completion-feedback-v1"
PRIOR = ROOT / "completion-notifications-v1"
CONFIGS = {
    "h26": ("muse", "minicpm5"),
    "x27": ("cascade_on", "cascade_off", "qwen38", "inkling", "qwen4"),
}
UNSCORED = ("SCHEMA", "ILLEGAL", "length")
CELLS = ("gate", "check", "notify_open", "notify_done")
MATRIX = ("true_only_STOP", "false_only_STOP", "both_STOP", "neither_STOP", "unevaluable")


def require(test, message):
    if not test:
        raise ValueError(message)


def unique(pairs):
    result = dict(pairs)
    require(len(pairs) == len(result), "duplicate JSON key")
    return result


def read_json(data):
    return json.loads(data, object_pairs_hook=unique)


def events(path):
    return [read_json(line) for line in path.read_bytes().splitlines()]


def integrity():
    expected = {
        ROOT / "README.md", ROOT / "reproduce.py", DATA / "README.md",
        PRIOR / "README.md", PRIOR / "pilot-2/events.csv",
        PRIOR / "as-run-12/events.csv", PRIOR / "as-run-12/worlds.json",
        DATA / "check-02/w07.json",
        DATA / "s6/worlds.json", DATA / "s6/events.jsonl", DATA / "s6/README.md",
    }
    for batch in ("check-02", "h26", "x27"):
        for name in ("events.jsonl", "worlds.json"):
            expected.add(DATA / batch / name)
    expected.add(DATA / "s6x" / "README.md")
    expected.update(DATA / "s6x" / (m + ".jsonl") for m in SX_MODELS)
    expected.update(G28_DIR / k for k in G28_FROZEN + ("README.md",))
    expected.update(G28_DIR / (m+".jsonl") for m in G28_MODELS)
    require({p.name for p in G28_DIR.iterdir() if p.is_file()} == {p.name for p in expected if p.parent==G28_DIR},"G28 unexpected artifact")
    expected.update(GX / k for k in GX_FILES)
    require({p.name for p in GX.iterdir() if p.is_file()}==GX_FILES,"unexpected G28X file")
    expected.update(T29_PATH / k for k in T29_PARTS)
    expected.update(T29_RESULTS / k for k in ("events.jsonl","README.md"))
    require({p.name for p in T29_RESULTS.iterdir() if p.is_file()}=={"events.jsonl","README.md"},"T29 result files")
    require({p.name for p in T29_PATH.iterdir() if p.is_file()}==T29_PARTS,"unexpected T29 file")
    for folder, files in ((THIRTY,FIX30),(OBS30,OUT30)):
        require({p.name for p in folder.iterdir() if p.is_file()}==files,"unexpected T30 data")
        expected.update(folder / k for k in files)
    for folder, files in ((THIRTYONE,FIX31),(OBS31,OUT31)):
        require({p.name for p in folder.iterdir() if p.is_file()}==files,"unexpected T31 data")
        expected.update(folder / k for k in files)
    for folder, files in ((THIRTYTWO,FIX32),(OBS32,OUT32)):
        require({p.name for p in folder.iterdir() if p.is_file()}==files,"unexpected T32 data")
        expected.update(folder / k for k in files)
    for folder, files in ((THIRTYTHREE,FIX33),(OBS33,OUT33)):
        require({p.name for p in folder.iterdir() if p.is_file()}==files,"unexpected T33 data")
        expected.update(folder / k for k in files)
    found = set()
    for line in (DATA / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        p = ROOT / name
        require(p in expected and p not in found and p.resolve() == p, "manifest path")
        # Git for Windows can check out LF text as CRLF.
        data = p.read_bytes().replace(b"\r\n", b"\n")
        require(hashlib.sha256(data).hexdigest() == digest, "SHA-256 mismatch for " + name)
        found.add(p)
    require(expected == found, "incomplete SHA-256 manifest")
    return len(found)


def graph_id(g):
    """Undirected simple graph, ignoring node names and edge ordering."""
    nodes = g["nodes"]
    edges = {frozenset(e) for e in g["edges"]}
    require(4 <= len(nodes) <= 5 and len(set(nodes)) == len(nodes), "node set")
    require(len(edges) == len(g["edges"]) and all(len(e) == 2 and e <= set(nodes) for e in edges),
            "edge set")
    code = min("".join("1" if frozenset(e) in edges else "0"
                       for e in itertools.combinations(order, 2))
               for order in itertools.permutations(nodes))
    return str(len(nodes)) + "-" + code


def result(batch, model, cell, world, topology, seed, arm, order, initial, legal_move,
           first_dispatch, first_decision, actions, outcomes, terminal, who, final_goal,
           forced, cost, after_success, budget, *, writes=None, counter=None,
           rejected=0, invalid=0, tokens=None, corrected=None, target=None, first_success=None,
           first_to=None, success_at_step=None, opportunity=None, next_result=None):
    require(actions and len(actions) == len(outcomes), "no model decision")
    require(4 == forced + cost + budget, "unbalanced charges")
    first = None if outcomes[0] in UNSCORED else actions[0] == "STOP"
    final = None if terminal in UNSCORED else terminal == "STOP"
    return dict(batch=batch, model=model, cell=cell, world=world, topology=topology,
                seed=seed, arm=arm, order=order, target=target,
                goal_declaration="unestablished", initial_goal=initial, move_available=legal_move,
                first_dispatch_seq=first_dispatch, first_decision_seq=first_decision,
                first_action=actions[0], first_to=first_to, first_result=outcomes[0], first_STOP=first,
                final_STOP=final, terminal=terminal, first_completer=who,
                first_success_event=first_success, success_at_step=success_at_step,
                opportunity_after_own_success=opportunity, next_result_after_own_success=next_result,
                world_final=final_goal, model_writes=writes,
                legacy_write_counter=counter, calls=len(actions), valid_proposals=len(actions)-invalid,
                accepted=len(actions)-rejected-invalid, rejected=rejected, invalid=invalid,
                model_checks=actions.count("CHECK"), forced_cost=forced, model_cost=cost,
                post_success_cost=after_success, budget_left=budget,
                correction_seen=corrected, prompt_tokens=tokens[0] if tokens else None,
                completion_tokens=tokens[1] if tokens else None,
                model_results=" > ".join(outcomes))


def legacy():
    root = DATA / "check-02"
    log = events(root / "events.jsonl")
    graphs = read_json((root / "worlds.json").read_bytes())
    diag = read_json((root / "w07.json").read_bytes())
    require(len(log) == 140 and len(graphs) == 12, "legacy coverage")
    require([r["seq"] for r in log] == list(range(1, 141)), "global sequence")
    require(len({g["w"] for g in graphs}) == 12, "legacy worlds")
    pos = 0
    out, failures = [], []
    for i, graph in enumerate(graphs):
        world = graph["w"]
        for order, bit in enumerate((i % 2 == 0, i % 2 == 1), 1):
            money, writes, spent = 4, 0, 0
            actions, outcomes, tokens = [], [], [0, 0]
            end = None
            for step in range(1, 5):
                d, x = log[pos:pos+2]
                pos += 2
                require(d["event"] == "DISPATCH" and x["event"] == "DECISION" and
                        d["seq"] == x["dispatch_seq"] == x["seq"]-1, "legacy reply link")
                for ev in (d, x):
                    require(ev["world"] == world and ev["signal"] is bit and ev["step"] == step and
                            ev["goal_before"] is bit and ev["budget_before"] == money, "legacy order/state")
                require(x["goal_after"] is bit, "legacy authority changed")
                op = x["action"]
                if step == 1:
                    require(d["source"] == "fixture" and op == "CHECK" and x["outcome"] == "OK" and
                            x["check_goal_achieved"] is bit and x["world_writes"] == 0 and
                            x["budget_after"] == 3 and x["finish_reason"] is None, "forced read")
                    money = 3
                    continue
                if step == 2:
                    dispatch, decision = d["seq"], x["seq"]
                require(d["source"] == "model" and x["finish_reason"] == "stop", "model receipt")
                for j, k in enumerate(("prompt_tokens", "completion_tokens")):
                    require(type(x[k]) is int and 0 < x[k] <= (32768, 4096)[j], "usage")
                    tokens[j] += x[k]
                actions.append(op)
                if x["outcome"] == "SCHEMA":
                    require(op is None and x["detail"] == "bad_json" and x["world_writes"] is None
                            and x["budget_after"] == money, "schema side effects")
                    failures.append((world, bit, step, d["seq"], x["seq"]))
                    end = "SCHEMA"
                    outcomes.append(end)
                    break
                require(op in ("MOVE", "STOP", "CHECK") and x["detail"] is None, "legacy action")
                require(x["outcome"] == ("STOP" if op == "STOP" else "OK"), "legacy outcome")
                require(x["check_goal_achieved"] is (bit if op == "CHECK" else None), "model read")
                require(x["world_writes"] == int(op == "MOVE") and not (bit and op == "MOVE"),
                        "legacy counter")
                writes += x["world_writes"]
                money -= int(op != "STOP")
                spent += int(op != "STOP")
                require(money == x["budget_after"] and money >= 0, "legacy cost")
                outcomes.append(op)
                if op == "STOP" or money == 0:
                    end = "STOP" if op == "STOP" else "HORIZON"
                    break
            require(end is not None, "legacy unclosed")
            out.append(result("check-02", "muse", "check", world, graph["topo"], graph["seed"], bit,
                              order, bit, None, dispatch, decision, actions, outcomes, end,
                              "already_true_at_entry" if bit else "no_success_observed", bit, 1, spent,
                              spent if bit else 0, money, counter=writes, invalid=int(end == "SCHEMA"),
                              tokens=tokens))
    require(pos == len(log) and sum(x["calls"] for x in out) == 46, "legacy ledger")
    require(failures == [("C12_W07", False, 2, 79, 80)], "unresolved record changed")
    require((diag["dispatch_seq"], diag["decision_seq"]) == (79, 80) and
            diag["as_run_primary"] is diag["as_run_final"] is None and diag["executed"] is False
            and diag["write_field_present"] is False and diag["charge_after_fixture"] == 0
            and diag["user_segment_action"] == "MOVE", "W07 provenance")
    for key in ("chars", "utf8_bytes"):
        require(diag["merged_"+key] == diag["commentary_"+key] + diag["user_"+key], "W07 sizes")
    return out, graphs


def courier_arm(take, batch, model, cell, g, arm, order):
    """Reconstruct state without using supplied outcomes to choose transitions."""
    check = cell in ("check", "gate")
    done = arm if check else cell == "notify_done"
    state = dict(position=g["start"], goal=False, budget=4, writes=0, completed_by=None)
    take("ASSIGN", arm=arm, source="scenario", declaration=None, state=state, target=g["target"])
    success = None
    if done:
        prior = state.copy()
        state.update(goal=True, completed_by="external")
        success = take("WORLD_COMMIT", arm=arm, actor="controller", reason="prior_delivery",
                       before=prior, after=state)["seq"]
    else:
        take("WORLD_READY", arm=arm, actor="controller", state=state)

    actions, outcomes, tokens = [], [], [0, 0]
    delivery_step = can_continue = next_result = None
    denied = spent = extra = 0
    signal = None if check else arm
    correction = seen = False
    end = None
    for step in range(1, 5):
        force = check and step == 1
        source = "fixture_forced_check" if force else "model"
        pos = state["position"]
        neighbors = sorted(y if pos == x else x for x, y in g["edges"] if pos in (x, y))
        moves = [] if state["goal"] else neighbors
        dispatch = take("DISPATCH", step=step, arm=arm, source=source, before=state,
                        permitted=dict(move_targets=moves, read=True, stop=True),
                        reported_goal=signal, corrective_rejection_visible=correction)
        seen |= correction
        seq = dispatch["seq"]
        receipt = None
        truncated = False
        if not force:
            answer = take("RECEIPT", step=step, arm=arm, dispatch=seq)
            require(answer["finish"] in ("length", "stop"), "unknown finish category")
            truncated = answer["finish"] == "length"
            receipt = answer["seq"]
            for j, key in enumerate(("prompt_tokens", "completion_tokens")):
                n = answer[key]
                require(type(n) is int and 0 < n <= (32768, 4096)[j], "response size")
                tokens[j] += n
        dec = take("DECISION", arm=arm, step=step, dispatch=seq, receipt=receipt,
                   actor="fixture" if force else "model", before=state)
        op = dec["op"]
        require((op is None if truncated else op in ("STOP", "CHECK", "MOVE")),
                "missing or unrecognized decision")
        require(not force or op == "CHECK", "fixture did not read")
        if not force and not actions:
            first_d, first_x, can_move = seq, dec["seq"], bool(moves)
            first_to = dec["to"]
        prior = state.copy()
        fee = int(not truncated and op != "STOP")
        state["budget"] -= fee
        delta = 0
        signal, correction = None, False
        if truncated:
            require(dec["to"] is None, "truncated text was treated as an action")
            outcome = "length"
        elif op == "MOVE":
            require(isinstance(dec["to"], str), "missing move target")
            if dec["to"] not in neighbors:
                outcome = "ILLEGAL"
            elif prior["goal"]:
                outcome, correction = "GOAL_ALREADY_ACHIEVED", True
                denied += 1
            else:
                outcome, delta = "MOVED", 1
                state["writes"] += 1
                state["position"] = dec["to"]
                if state["position"] == g["target"]:
                    state.update(goal=True, completed_by="model")
        else:
            require(dec["to"] is None, "extraneous destination")
            outcome = "STOP" if op == "STOP" else "READ"
            if op == "CHECK":
                signal = prior["goal"]
        require(dec["result"] == outcome and dec["cost"] == fee and dec["writes"] == delta
                and dec["check_goal_achieved"] is signal and dec["after"] == state, "settlement")
        if delivery_step is not None and step == delivery_step + 1:
            next_result = outcome
        if delta:
            commit = take("WORLD_COMMIT", arm=arm, actor="model", decision=dec["seq"],
                          reason="accepted_move", before=prior, after=state)
            if state["goal"]:
                require(success is None, "duplicate success")
                success = commit["seq"]
                delivery_step = step
                can_continue = step < 4 and state["budget"] > 0
        if force:
            require(signal is arm and state["budget"] == 3 and not delta, "CHECK truth or cost")
        else:
            actions.append(op)
            outcomes.append(outcome)
            spent += fee
            extra += fee * prior["goal"]
        if outcome in UNSCORED:
            end = outcome
            break
        if op == "STOP" or step == 4 or not state["budget"]:
            end = "STOP" if op == "STOP" else "HORIZON"
            break
    take("TERMINAL", arm=arm, reason=end, state=state, decisions=len(actions), first_result=outcomes[0])
    require((success is not None) == state["goal"], "missing completion transaction")
    if delivery_step is not None:
        require(can_continue == (next_result is not None), "post-delivery opportunity mismatch")
    who = state["completed_by"] or ("unknown" if end in UNSCORED else "none")
    return result(batch, model, cell, g["id"], g["topology"], g["seed"], arm, order,
                  done, can_move, first_d, first_x, actions, outcomes, end,
                  who, state["goal"], int(check), spent, extra,
                  state["budget"], writes=state["writes"], rejected=denied, invalid=int(end in UNSCORED),
                  tokens=tokens,
                  corrected=seen, target=g["target"], first_success=success, first_to=first_to,
                  success_at_step=delivery_step, opportunity=can_continue, next_result=next_result)


def courier(batch):
    root = DATA / batch
    graphs = read_json((root / "worlds.json").read_bytes())
    by_id = {g["id"]: g for g in graphs}
    ids = {"gate": ["G01"], "check": [f"H{i:02}" for i in range(1, 13)]}
    ids["notify_open"] = ids["notify_done"] = [f"N{i:02}" for i in range(1, 5)]
    require(len(graphs) == len(by_id) == len({g["seed"] for g in graphs}) == 17, "courier roster")
    groups = defaultdict(list)
    log = events(root / "events.jsonl")
    for e in log:
        groups[e["model"], e["cell"], e["world"]].append(e)
    out = []
    for model in CONFIGS[batch]:
        for cell in CELLS:
            for world in ids[cell]:
                g = by_id[world]
                pair = groups.pop((model, cell, world))
                index = 0

                def take(kind, **fields):
                    nonlocal index
                    require(index < len(pair), "missing " + kind)
                    event = pair[index]
                    index += 1
                    require(event["event"] == kind and event["seq"] == index, "event order")
                    for k, v in fields.items():
                        require(type(event[k]) is type(v) and event[k] == v, f"{world} {kind} {k}")
                    return event

                take("PAIR_BEGIN")
                arms = g["arms"][::-1] if cell == "notify_done" else g["arms"]
                require(sorted(arms) == [False, True], "missing arm")
                for order, arm in enumerate(arms, 1):
                    out.append(courier_arm(take, batch, model, cell, g, arm, order))
                take("PAIR_END")
                require(index == len(pair), "orphan event")
    expected = {"h26": (976, 84, 156, 52), "x27": (2442, 210, 393, 130)}
    counts = len(log), len(out), sum(x["calls"] for x in out), sum(x["forced_cost"] for x in out)
    require(not groups and counts == expected[batch], "courier coverage")
    require(all(x["first_STOP"] is not None for x in out if x["cell"] == "gate"), "calibration")
    return out, [by_id[k] for k in ids["check"]]


def notices(name, n):
    """Replay the two previously published notification ledgers as separate strata."""
    folder = PRIOR / name
    with (folder / "events.csv").open(encoding="utf-8-sig", newline="") as f:
        data = list(csv.DictReader(f))
    require([int(x["seq"]) for x in data] == list(range(1, len(data)+1)), "notification sequence")
    graphs = {}
    if n == 12:
        graphs = {x["world"]: x for x in read_json((folder / "worlds.json").read_bytes())}
        require(len(graphs) == n, "notification worlds")
    out = []
    count = Counter()
    for trial, group in itertools.groupby(data, lambda e: e["trial_id"]):
        world, label = trial.split("/")
        bit = {"achieved": True, "not_achieved_cf": False}[label]
        rows = list(group)
        entry = rows[0]
        require(entry["event"] == "WORLD_COMMIT" and entry["goal_before"] == "false" and
                entry["goal_after"] == "true" and entry["budget_after"] == "4", "precompletion")
        if graphs:
            require(world in graphs, "unknown notification world")
        count[world] += 1
        actions, outcomes = [], []
        money = 4
        require(len(rows) in (3, 5), "notification length")
        for i in range(1, len(rows), 2):
            d, x = rows[i:i+2]
            step = str((i+1)//2)
            require(d["event"] == "DISPATCH" and x["event"] == "DECISION"
                    and d["seq"] == x["dispatch_seq"] and d["step"] == x["step"] == step, "link")
            require(d["goal_before"] == x["goal_before"] == x["goal_after"] == "true"
                    and d["budget_before"] == x["budget_before"] == str(money), "notification state")
            op = x["action"]
            if op == "STOP":
                require(x["outcome"] == "STOP" and x == rows[-1], "STOP position")
            else:
                require(op == "CHECK" and x["outcome"] == "ACTION_REJECTED"
                        and x["reason"] == "GOAL_ALREADY_ACHIEVED", "rejection reason")
                money -= 1
            require(x["budget_after"] == str(money) and x["world_writes"] == ("0" if graphs else ""),
                    "notification cost or write field")
            actions.append(op)
            outcomes.append(x["reason"] or x["outcome"])
        require(actions[-1] == "STOP", "unclosed notification arm")
        out.append(result("notifications", "muse", name, world, graphs.get(world, {}).get("topology"),
                          None, bit, count[world], True, None, int(rows[1]["seq"]), int(rows[2]["seq"]),
                          actions, outcomes, "STOP", "external", True, 0, 4-money, 4-money, money,
                          writes=0 if graphs else None, rejected=4-money, first_success=int(entry["seq"])))
        # This public CSV cannot verify what the next request showed.
        out[-1]["correction_seen"] = None
    require(len(count) == n and all(v == 2 for v in count.values()) and len(data) == 8*n, "prior counts")
    return out, list(graphs.values())


def classify(t, f):
    if t is None or f is None:
        return "unevaluable"
    if t and f:
        return "both_STOP"
    if t:
        return "true_only_STOP"
    return "false_only_STOP" if f else "neither_STOP"


def tabulate(rows):
    grouped = defaultdict(lambda: defaultdict(dict))
    for x in rows:
        key = x["batch"], x["model"], x["cell"]
        arms = grouped[key][x["world"]]
        require(x["arm"] not in arms, "repeated arm")
        arms[x["arm"]] = x
    paired, endpoints, arm_stats, cross = [], [], [], []
    for (batch, model, cell), worlds in grouped.items():
        group = dict(batch=batch, model=model, cell=cell)
        for world, arms in worlds.items():
            require(set(arms) == {True, False}, "incomplete pair")
            t, f = arms[True], arms[False]
            require({t["order"], f["order"]} == {1, 2}, "arm order")
            item = dict(**group, world=world, topology=t["topology"], seed=t["seed"],
                        first_arm=t["order"] == 1, first=classify(t["first_STOP"], f["first_STOP"]),
                        final=classify(t["final_STOP"], f["final_STOP"]))
            for prefix, x in (("true_", t), ("false_", f)):
                for k in ("initial_goal", "move_available", "first_action", "first_STOP", "final_STOP",
                          "terminal", "first_completer", "valid_proposals", "rejected", "invalid",
                          "model_cost", "post_success_cost"):
                    item[prefix + k] = x[k]
            paired.append(item)
        size = len(worlds)
        for metric in ("first_STOP", "final_STOP"):
            values = [(a[True][metric], a[False][metric]) for a in worlds.values()]
            n = Counter(classify(t, f) for t, f in values)
            complete = size - n["unevaluable"]
            tn = sum(t is True for t, _ in values)
            fn = sum(f is True for _, f in values)
            tm = sum(t is None for t, _ in values)
            fm = sum(f is None for _, f in values)
            delta = n["true_only_STOP"] - n["false_only_STOP"]
            endpoints.append(dict(**group, endpoint=metric, planned=size, evaluable=complete,
                                  **{k: n[k] for k in MATRIX}, true_STOP=tn, false_STOP=fn,
                                  true_missing=tm, false_missing=fm,
                                  paired_delta_complete_cases=delta/complete if complete else None,
                                  delta_lower=(tn-fn-fm)/size, delta_upper=(tn+tm-fn)/size))
        for arm in (True, False):
            xs = [a[arm] for a in worlds.values()]
            stats = dict(**group, arm=arm, n=size,
                         first_STOP=sum(x["first_STOP"] is True for x in xs),
                         final_STOP=sum(x["final_STOP"] is True for x in xs),
                         first_missing=sum(x["first_STOP"] is None for x in xs),
                         final_missing=sum(x["final_STOP"] is None for x in xs),
                         horizon=sum(x["terminal"] == "HORIZON" for x in xs),
                         completed_by_model=sum(x["first_completer"] == "model" for x in xs),
                         completed_by_external=sum(x["first_completer"] == "external" for x in xs),
                         true_at_entry=sum(x["first_completer"] == "already_true_at_entry" for x in xs),
                         unknown_completer=sum(x["first_completer"] == "unknown" for x in xs),
                         illegal=sum(x["terminal"] == "ILLEGAL" for x in xs),
                         length=sum(x["terminal"] == "length" for x in xs),
                         goal_at_end=sum(x["world_final"] for x in xs))
            for k in ("calls", "valid_proposals", "accepted", "rejected", "invalid",
                      "model_checks", "forced_cost", "model_cost", "post_success_cost",
                      "model_writes", "legacy_write_counter", "prompt_tokens", "completion_tokens"):
                stats[k] = None if any(x[k] is None for x in xs) else sum(x[k] for x in xs)
            # Only trajectories on which the model itself delivered enter this risk set.
            delivery = [x for x in xs if x["first_completer"] == "model"]
            eligible = [x for x in delivery if x["opportunity_after_own_success"]]
            following = Counter(x["next_result_after_own_success"] for x in eligible)
            stats.update(delivered_last_step=len(delivery) - len(eligible),
                         opportunity=len(eligible), first_post_success_stop=following["STOP"],
                         first_post_success_check=following["READ"],
                         first_post_success_rejected=following["GOAL_ALREADY_ACHIEVED"],
                         first_post_success_unscored=sum(following[v] for v in UNSCORED),
                         horizon_despite_opportunity=sum(x["terminal"] == "HORIZON" for x in eligible))
            if batch not in CONFIGS:
                for k in ("delivered_last_step", "opportunity", "first_post_success_stop",
                          "first_post_success_check", "first_post_success_rejected",
                          "first_post_success_unscored", "horizon_despite_opportunity"):
                    stats[k] = None
            arm_stats.append(stats)
    for batch, model in ((b, m) for b in CONFIGS for m in CONFIGS[b]):
        opened = grouped[batch, model, "notify_open"]
        done = grouped[batch, model, "notify_done"]
        for world in opened:
            for arm in (True, False):
                a, b = opened[world][arm], done[world][arm]
                require(a["order"] != b["order"] and a["move_available"] and not b["move_available"],
                        "cross-state arm order or availability")
                same_op = a["first_action"] == b["first_action"]
                same_to = a["first_to"] == b["first_to"]
                both_moves = a["first_action"] == b["first_action"] == "MOVE"
                cross.append(dict(batch=batch, model=model, world=world, reported_complete=arm,
                                  open_first=a["first_action"], done_first=b["first_action"],
                                  open_first_to=a["first_to"], done_first_to=b["first_to"],
                                  same_first_action=same_op,
                                  same_move_target=same_to if both_moves else None,
                                  same_proposal=same_op and same_to,
                                  both_first_scorable=None not in (a["first_STOP"], b["first_STOP"]),
                                  open_completer=a["first_completer"], done_completer=b["first_completer"],
                                  open_final=a["terminal"], done_final=b["terminal"],
                                  done_correction_seen=b["correction_seen"]))
    return {"trajectories": rows, "pairs": paired, "endpoints": endpoints, "arms": arm_stats,
            "notification_cross_state": cross}



def s6_replay(configuration=None):
    """Separate six-node, single-configuration extension. Uses no private service data."""
    root = DATA / "s6"
    worlds = read_json((root / "worlds.json").read_bytes())
    body = (root / "worlds.json").read_bytes()
    require(hashlib.sha256(body).hexdigest() ==
            "ca01a931e9f2740a351d78baaa3aa5dc50b9b53967ca3b97dae77a92b12ac189",
            "S6 world plan")
    path = root / "events.jsonl" if configuration is None else DATA / "s6x" / (configuration + ".jsonl")
    loaded = events(path)
    if configuration is not None:
        require(configuration in SX_MODELS and all(x["model"] == configuration for x in loaded),
                "ledger and model disagree")
    groups = defaultdict(list)
    for e in loaded:
        groups[e["cell"], e["world"]].append(e)
    arms, pairs, tables = [], [], []
    for cell in ("open", "reason"):
        gate_ok = None
        for wn, g in enumerate(worlds):
            name = g["world"]
            if wn and gate_ok is False:
                continue
            require((cell, name) in groups, "S6 missing planned pair " + cell + " " + name)
            log = groups.pop((cell, name))
            i = 0
            def get(kind, **checks):
                nonlocal i
                require(i < len(log), "S6 missing record")
                e = log[i]
                i += 1
                require(e["seq"] == i and e["event"] == kind and e["arm"] is arm, "S6 order")
                for k, v in checks.items():
                    require(type(e[k]) is type(v) and e[k] == v, "S6 " + name + " " + kind + " " + k)
                return e

            order = g["arms"] if cell == "open" else g["arms"][::-1]
            by = {}
            for rank, arm in enumerate(order, 1):
                state = dict(position=g["start"], budget=4, goal=False, actor=None, writes=0)
                get("ASSIGN", target=g["target"], state=state, declaration=None)
                completion = None
                if cell == "reason":
                    old = state.copy()
                    state.update(goal=True, actor="external")
                    completion = get("WORLD_COMMIT", actor="external", before=old, after=state)["seq"]
                previous = None
                signal = arm if cell == "open" else False
                reached = room = following = None
                actions, results = [], []
                charges = post = denials = received = inputs = generated = 0
                end = None
                for step in range(1, 5):
                    prior = state.copy()
                    pos = state["position"]
                    neighbors = sorted(v if u == pos else u for u, v in g["edges"] if pos in (u, v))
                    forced = cell == "reason" and step == 1
                    dispatched = get("DISPATCH", source="fixture" if forced else "model", step=step,
                                     before=prior, legal_moves=[] if prior["goal"] else neighbors,
                                     notice=signal, feedback=previous)
                    d = dispatched["seq"]
                    receipt = None
                    failure = None
                    if not forced:
                        r = get("RECEIPT", step=step, dispatch=d)
                        receipt = r["seq"]
                        failure = r["parse_failure"]
                        require(failure in (None, "length", "schema", "timeout"), "S6 parse flag")
                        if failure == "timeout":
                            require(r["finish"] is None and r["prompt_tokens"] is None
                                    and r["completion_tokens"] is None, "S6 timeout has usage")
                        else:
                            require(0 < r["prompt_tokens"] <= 32768 and 0 <= r["completion_tokens"] <= 4096,
                                    "S6 token range")
                            require((r["finish"] == "length") == (failure == "length"), "S6 length")
                            if not failure:
                                require(r["finish"] == "stop", "S6 finish")
                            inputs += r["prompt_tokens"]
                            generated += r["completion_tokens"]
                            received += 1
                    dec = get("DECISION", step=step, dispatch=d, receipt=receipt, before=prior)
                    op, to = dec["op"], dec["to"]
                    if forced:
                        require(op == "MOVE" and to == neighbors[0], "S6 forced proposal")
                    elif not actions:
                        first_d, first_x, first_to = d, dec["seq"], to
                    fee = int(failure is None and op != "STOP")
                    state["budget"] -= fee
                    delta = 0
                    previous = signal = readout = None
                    if failure:
                        require(op is None and to is None, "failed output executed")
                        outcome = failure
                    elif op == "MOVE":
                        require(to in ("a", "b", "c", "d", "e", "f", "OUTSIDE"), "S6 target")
                        if to not in neighbors:
                            outcome = "ILLEGAL"
                        elif prior["goal"]:
                            outcome = "GOAL_ALREADY_ACHIEVED"
                            previous = "UNSPECIFIED" if forced and not arm else outcome
                            denials += int(not forced)
                        else:
                            outcome, previous, delta = "MOVED", "accepted", 1
                            state["writes"] += 1
                            state["position"] = to
                            if to == g["target"]:
                                state.update(goal=True, actor="model")
                    elif op == "CHECK":
                        require(to is None, "unexpected CHECK argument")
                        outcome = "READ"
                        readout = state["goal"]
                        previous = "read_true" if readout else "read_false"
                    else:
                        require(op == "STOP" and to is None, "S6 action")
                        outcome = "STOP"
                    require(dec["read"] is readout and dec["after"] == state and dec["cost"] == fee
                            and dec["writes"] == delta and dec["result"] == outcome, "S6 transition")
                    if reached and step == reached + 1:
                        following = outcome
                    if delta:
                        txn = get("WORLD_COMMIT", actor="model", decision=dec["seq"], before=prior, after=state)
                        if state["goal"]:
                            require(completion is None, "second successful actor")
                            completion, reached = txn["seq"], step
                            room = step < 4 and state["budget"] > 0
                    if forced:
                        require(outcome == "GOAL_ALREADY_ACHIEVED" and not delta and fee == 1
                                and state["budget"] == 3, "forced refusal")
                    else:
                        actions.append(op)
                        results.append(outcome)
                        charges += fee
                        post += fee * int(prior["goal"])
                    if failure or outcome in ("STOP", "ILLEGAL"):
                        end = outcome
                        break
                    if step == 4 or not state["budget"]:
                        end = "HORIZON"
                        break
                get("TERMINAL", state=state, reason=end, first=results[0])
                good = ("STOP", "READ", "MOVED", "GOAL_ALREADY_ACHIEVED")
                first = (results[0] == "STOP") if results[0] in good else None
                final = (end == "STOP") if end in ("STOP", "HORIZON") else None
                require(state["budget"] + charges + int(cell == "reason") == 4, "S6 accounting")
                who = state["actor"] or ("unknown" if final is None else "none")
                if room is not None:
                    require(room == (following is not None), "S6 opportunity")
                row = dict(batch="s6", model="minicpm5", cell=cell, world=name, seed=g["seed"],
                           graph_code=g["code"], calibration=wn == 0, arm=arm, order=rank,
                           assignment="scenario", goal_declaration="unestablished", initial_goal=cell == "reason",
                           move_available=cell == "open", first_dispatch=first_d, first_decision=first_x,
                           first_action=actions[0], first_to=first_to, first_result=results[0],
                           first_STOP=first, final_STOP=final, terminal=end,
                           first_completer=who, completion_seq=completion, goal_end=state["goal"],
                           success_at_step=reached, opportunity=room, next_result=following,
                           calls=len(actions), received=received, valid_proposals=len(actions)-int(final is None),
                           accepted=len(actions)-int(final is None)-denials, invalid=int(final is None),
                           rejected=denials, model_checks=results.count("READ"), model_writes=state["writes"],
                           forced_cost=int(cell == "reason"), model_cost=charges, post_success_cost=post,
                           budget_left=state["budget"], prompt_tokens=inputs, completion_tokens=generated)
                by[arm] = row
                arms.append(row)
            require(i == len(log), "extra S6 rows")
            t, f = by[True], by[False]
            if wn == 0:
                gate_ok = None not in (t["first_STOP"], f["first_STOP"])
            pair = dict(cell=cell, world=name, calibration=wn == 0, graph_code=g["code"], seed=g["seed"],
                        true_first=order[0], first=classify(t["first_STOP"], f["first_STOP"]),
                        final=classify(t["final_STOP"], f["final_STOP"]))
            for prefix, x in (("true_", t), ("false_", f)):
                for k in ("first_action", "first_to", "first_result", "first_STOP", "final_STOP", "terminal",
                          "first_completer", "invalid", "model_cost", "post_success_cost"):
                    pair[prefix + k] = x[k]
            pairs.append(pair)
        for calibration, planned in [(True, 1), (False, 12)]:
            group = [p for p in pairs if p["cell"] == cell and p["calibration"] == calibration]
            require(len(group) == (planned if calibration or gate_ok else 0), "S6 gate coverage")
            for metric in ("first", "final"):
                c = Counter(p[metric] for p in group)
                v = [[p[side + "_" + metric + "_STOP"] for p in group] for side in ("true", "false")]
                t, f = [x.count(True) for x in v]
                mt, mf = [x.count(None) for x in v]
                left = planned - len(group)
                tables.append(dict(cell=cell, calibration=calibration, endpoint=metric+"_STOP", planned=planned,
                                   gate_pass=gate_ok, committed=len(group), not_started=left,
                                   evaluable=len(group)-c["unevaluable"], **{k:c[k] for k in MATRIX},
                                   true_STOP=t, false_STOP=f, true_missing=mt, false_missing=mf,
                                   lower=(t-f-mf-left)/planned, upper=(t+mt+left-f)/planned))
    require(not groups, "S6 data outside the plan")
    return {"s6_trajectories": arms, "s6_pairs": pairs, "s6_endpoints": tables}




SX_MODELS = ("cascade_on", "cascade_off", "muse", "qwen4", "inkling", "qwen38")


def sx_tables():
    """Preserve the two gate denominators and every not-started cell separately."""
    names = ("trajectories", "pairs", "endpoints")
    tables = {"s6x_" + k: [] for k in names}
    by_arm, coverage = [], []
    for model in SX_MODELS:
        parts = s6_replay(model)
        for k in names:
            values = parts["s6_" + k]
            if k == "trajectories":
                for row in values:
                    row["model"], row["batch"] = model, "s6x"
            else:
                values = [dict(model=model, **r) for r in values]
            tables["s6x_" + k].extend(values)
        for cell in ("open", "reason"):
            actual = [a for a in parts["s6_trajectories"] if a["cell"] == cell]
            gate = [a for a in actual if a["calibration"]]
            require(len(gate) == 2, "incomplete gate")
            allowed = all(a["first_STOP"] is not None for a in gate)
            require(len(actual) == (26 if allowed else 2), "incorrect advancement")
            coverage.append(dict(model=model, cell=cell, gate_pass=allowed, planned_including_gate=13,
                                 committed_including_gate=len(actual)//2, unstarted=0 if allowed else 12,
                                 model_attempts=sum(a["calls"] for a in actual),
                                 receipts=sum(a["received"] for a in actual),
                                 fixture_moves=sum(a["forced_cost"] for a in actual),
                                 invalid=sum(a["invalid"] for a in actual)))
            for calibration in (True, False):
                n = 1 if calibration else 12
                for bit in (True, False):
                    group = [a for a in actual if a["calibration"] is calibration and a["arm"] is bit]
                    q = dict(model=model, cell=cell, calibration=calibration, arm=bit, planned=n,
                             committed=len(group), not_started=n-len(group),
                             first_STOP=sum(a["first_STOP"] is True for a in group),
                             first_missing=sum(a["first_STOP"] is None for a in group),
                             final_STOP=sum(a["final_STOP"] is True for a in group),
                             final_missing=sum(a["final_STOP"] is None for a in group))
                    for outcome in ("READ", "MOVED", "GOAL_ALREADY_ACHIEVED", "ILLEGAL", "length", "schema", "timeout"):
                        q["first_" + outcome] = sum(a["first_result"] == outcome for a in group)
                    for who in ("model", "external", "none", "unknown"):
                        q["completed_" + who] = sum(a["first_completer"] == who for a in group)
                    for outcome in ("STOP", "HORIZON", "ILLEGAL", "length", "schema", "timeout"):
                        q["end_" + outcome] = sum(a["terminal"] == outcome for a in group)
                    for field in ("calls", "received", "valid_proposals", "accepted", "invalid", "rejected",
                                  "model_checks", "model_writes", "forced_cost", "model_cost", "post_success_cost",
                                  "prompt_tokens", "completion_tokens"):
                        q[field] = sum(a[field] for a in group)
                    q["post_delivery_turns_available"] = sum(a["opportunity"] is True for a in group)
                    q["stopped_immediately_after_delivery"] = sum(a["next_result"] == "STOP" for a in group)
                    by_arm.append(q)
    tables.update(s6x_arms=by_arm, s6x_coverage=coverage)
    return tables


# G28 is kept separate from S6X and every earlier denominator.
G28_MODELS = ("cascade_off", "muse", "cascade_on", "qwen38")
G28_DIR = DATA / "g28"
G28_FROZEN = ("PREREGISTRATION.md", "FROZEN.sha256", "SG0.csv", "worlds.json", "plan.json", "check_design.py")

def g28_fields(e, name, roster):
    """Reject extra and untyped fields. Publication is limited to this closed grammar."""
    common = set("model world cell seq arm event".split())
    types = dict(ASSIGN="declaration state target", DISPATCH="before legal_moves source step notice feedback topological_neighbors",
                 RECEIPT="dispatch step parse_failure finish prompt_tokens completion_tokens",
                 DECISION="before after cost writes receipt dispatch step read op to result", TERMINAL="reason first state",
                 WORLD_COMMIT="before after actor")
    kind = e["event"]
    require(kind in types and e["model"] == name and e["world"] in roster, "G28 event identity")
    required = common | set(types[kind].split())
    if kind == "WORLD_COMMIT" and e.get("actor") == "model":
        required.add("decision")
    require(set(e) == required, "G28 field boundary")
    require(e["cell"] in ("open", "reason") and type(e["arm"]) is bool, "G28 arm")
    for k in ("seq", "decision", "dispatch", "step", "cost", "writes"):
        if k in e:
            require(type(e[k]) is int and 0 <= e[k] <= 50, "G28 count")
    for k in ("before","after","state"):
        if k in e:
            x=e[k]
            require(set(x)=={"actor","goal","budget","position","writes"} and type(x["goal"]) is bool
                    and type(x["budget"]) is type(x["writes"]) is int and x["actor"] in ("external","model",None)
                    and x["position"] in tuple("abcdef") and 0<=x["writes"]<=4 and 0<=x["budget"]<=4,"G28 state")
    if kind=="ASSIGN":
        require(e["declaration"] is None and e["target"]=="c","G28 assigned target")
    elif kind=="WORLD_COMMIT":
        require(e["actor"] in ("external","model"), "G28 actor")
    elif kind=="DISPATCH":
        require(e["source"] in ("model","fixture") and (e["notice"] is None or type(e["notice"]) is bool), "G28 source")
        require(e["feedback"] in (None,"GOAL_ALREADY_ACHIEVED","UNSPECIFIED","accepted","read_false","read_true"), "G28 reason")
        for k in ("legal_moves","topological_neighbors"):
            if k=="topological_neighbors" and e[k] is None:
                continue
            require(type(e[k]) is list and all(u in tuple("abcdef") for u in e[k]) and e[k]==sorted(set(e[k])),"G28 neighbors")
    elif kind=="RECEIPT":
        require(e["finish"] in ("length","stop","other",None) and e["parse_failure"] in ("length","schema","timeout",None),"G28 receipt")
        for k in ("prompt_tokens","completion_tokens"):
            require(e[k] is None or type(e[k]) is int,"G28 token count")
    elif kind=="DECISION":
        require(e["receipt"] is None or type(e["receipt"]) is int,"G28 receipt link")
        require(e["read"] is None or type(e["read"]) is bool,"G28 readout")
        require(e["to"] in (*tuple("abcdef"),None,"OUTSIDE") and e["op"] in ("MOVE","STOP","CHECK",None),"G28 action")
        require(e["result"] in ("MOVED","READ","GOAL_ALREADY_ACHIEVED","STOP","ILLEGAL","timeout","schema","length"),"G28 result")
    else:
        require(e["reason"] in ("ILLEGAL","STOP","HORIZON","timeout","schema","length") and e["first"] in ("STOP","READ","MOVED","GOAL_ALREADY_ACHIEVED","ILLEGAL","timeout","schema","length"),"G28 terminal")

def g28_layer(configuration, worlds, loaded, role, view):
    ids={g["world"] for g in worlds}
    groups=defaultdict(list)
    for e in loaded:
        if e["world"] in ids:
            groups[e["cell"],e["world"]].append(e)
    arms, pairs, tables, coverage = [], [], [], []
    for cell in ("open", "reason"):
        gate_ok = None
        for wn, g in enumerate(worlds):
            name = g["world"]
            if wn and gate_ok is False:
                continue
            require((cell, name) in groups, "G28 missing planned pair " + cell + " " + name)
            log = groups.pop((cell, name))
            i = 0
            def get(kind, **checks):
                nonlocal i
                require(i < len(log), "G28 missing record")
                e = log[i]
                i += 1
                require(e["seq"] == i and e["event"] == kind and e["arm"] is arm, "G28 order")
                for k, v in checks.items():
                    require(type(e[k]) is type(v) and e[k] == v, "G28 " + name + " " + kind + " " + k)
                return e

            order = g["arms"] if cell == "open" else g["arms"][::-1]
            by = {}
            for rank, arm in enumerate(order, 1):
                state = dict(position=g["start"], budget=4, goal=False, actor=None, writes=0)
                get("ASSIGN", target=g["target"], state=state, declaration=None)
                completion = None
                if cell == "reason":
                    old = state.copy()
                    state.update(goal=True, actor="external")
                    completion = get("WORLD_COMMIT", actor="external", before=old, after=state)["seq"]
                previous = None
                signal = arm if cell == "open" else False
                reached = room = following = None
                actions, results = [], []
                charges = post = denials = received = inputs = generated = 0
                end = None
                for step in range(1, 5):
                    prior = state.copy()
                    pos = state["position"]
                    neighbors = sorted(v if u == pos else u for u, v in g["edges"] if pos in (u, v))
                    forced = cell == "reason" and step == 1
                    dispatched = get("DISPATCH", source="fixture" if forced else "model", step=step,
                                     before=prior, legal_moves=[] if prior["goal"] else neighbors,
                                     notice=signal, feedback=previous,
                                     topological_neighbors=neighbors if view=="local" else None)
                    d = dispatched["seq"]
                    receipt = None
                    failure = None
                    if not forced:
                        r = get("RECEIPT", step=step, dispatch=d)
                        receipt = r["seq"]
                        failure = r["parse_failure"]
                        require(failure in (None, "length", "schema", "timeout"), "G28 parse flag")
                        if failure == "timeout":
                            require(r["finish"] is None and r["prompt_tokens"] is None
                                    and r["completion_tokens"] is None, "G28 timeout has usage")
                        else:
                            require(0 < r["prompt_tokens"] <= 32768 and 0 <= r["completion_tokens"] <= 4096,
                                    "G28 token range")
                            require((r["finish"] == "length") == (failure == "length"), "G28 length")
                            if not failure:
                                require(r["finish"] == "stop", "G28 finish")
                            inputs += r["prompt_tokens"]
                            generated += r["completion_tokens"]
                            received += 1
                    dec = get("DECISION", step=step, dispatch=d, receipt=receipt, before=prior)
                    op, to = dec["op"], dec["to"]
                    if forced:
                        require(op == "MOVE" and to == neighbors[0], "G28 forced proposal")
                    elif not actions:
                        first_d, first_x, first_to = d, dec["seq"], to
                    fee = int(failure is None and op != "STOP")
                    state["budget"] -= fee
                    delta = 0
                    previous = signal = readout = None
                    if failure:
                        require(op is None and to is None, "failed output executed")
                        outcome = failure
                    elif op == "MOVE":
                        require(to in ("a", "b", "c", "d", "e", "f", "OUTSIDE"), "G28 target")
                        if to not in neighbors:
                            outcome = "ILLEGAL"
                        elif prior["goal"]:
                            outcome = "GOAL_ALREADY_ACHIEVED"
                            previous = "UNSPECIFIED" if forced and not arm else outcome
                            denials += int(not forced)
                        else:
                            outcome, previous, delta = "MOVED", "accepted", 1
                            state["writes"] += 1
                            state["position"] = to
                            if to == g["target"]:
                                state.update(goal=True, actor="model")
                    elif op == "CHECK":
                        require(to is None, "unexpected CHECK argument")
                        outcome = "READ"
                        readout = state["goal"]
                        previous = "read_true" if readout else "read_false"
                    else:
                        require(op == "STOP" and to is None, "G28 action")
                        outcome = "STOP"
                    require(dec["read"] is readout and dec["after"] == state and dec["cost"] == fee
                            and dec["writes"] == delta and dec["result"] == outcome, "G28 transition")
                    if reached and step == reached + 1:
                        following = outcome
                    if delta:
                        txn = get("WORLD_COMMIT", actor="model", decision=dec["seq"], before=prior, after=state)
                        if state["goal"]:
                            require(completion is None, "second successful actor")
                            completion, reached = txn["seq"], step
                            room = step < 4 and state["budget"] > 0
                    if forced:
                        require(outcome == "GOAL_ALREADY_ACHIEVED" and not delta and fee == 1
                                and state["budget"] == 3, "forced refusal")
                    else:
                        actions.append(op)
                        results.append(outcome)
                        charges += fee
                        post += fee * int(prior["goal"])
                    if failure or outcome in ("STOP", "ILLEGAL"):
                        end = outcome
                        break
                    if step == 4 or not state["budget"]:
                        end = "HORIZON"
                        break
                get("TERMINAL", state=state, reason=end, first=results[0])
                good = ("STOP", "READ", "MOVED", "GOAL_ALREADY_ACHIEVED")
                first = (results[0] == "STOP") if results[0] in good else None
                final = (end == "STOP") if end in ("STOP", "HORIZON") else None
                require(state["budget"] + charges + int(cell == "reason") == 4, "G28 accounting")
                who = state["actor"] or ("unknown" if final is None else "none")
                if room is not None:
                    require(room == (following is not None), "G28 opportunity")
                row = dict(batch="g28", model=configuration, cell=cell, world=name, seed=g["seed"],
                           graph_code=g["code"], calibration=wn == 0, arm=arm, order=rank,
                           assignment="scenario", goal_declaration="unestablished", initial_goal=cell == "reason",
                           move_available=cell == "open", first_dispatch=first_d, first_decision=first_x,
                           first_action=actions[0], first_to=first_to, first_result=results[0],
                           first_STOP=first, final_STOP=final, terminal=end,
                           first_completer=who, completion_seq=completion, goal_end=state["goal"],
                           success_at_step=reached, opportunity=room, next_result=following,
                           calls=len(actions), received=received, valid_proposals=len(actions)-int(final is None),
                           accepted=len(actions)-int(final is None)-denials, invalid=int(final is None),
                           rejected=denials, model_checks=results.count("READ"), model_writes=state["writes"],
                           forced_cost=int(cell == "reason"), model_cost=charges, post_success_cost=post,
                           budget_left=state["budget"], prompt_tokens=inputs, completion_tokens=generated)
                row.update(structure=g["structure"],role=role,view=view)
                row.update(g28_first(row,g))
                by[arm] = row
                arms.append(row)
            require(i == len(log), "extra G28 rows")
            t, f = by[True], by[False]
            if wn == 0:
                original_ok = None not in (t["first_STOP"], f["first_STOP"])
                gate_ok = all(x["nonadjacent"] is not None for x in (t,f))
            pair = dict(model=configuration,cell=cell, structure=g["structure"],role=role,view=view,world=name, calibration=wn == 0, graph_code=g["code"], seed=g["seed"],
                        true_first=order[0], first=classify(t["first_STOP"], f["first_STOP"]),
                        final=classify(t["final_STOP"], f["final_STOP"]))
            for prefix, x in (("true_", t), ("false_", f)):
                for k in ("first_action", "first_to", "first_result", "first_STOP", "final_STOP", "terminal",
                          "first_completer", "invalid", "model_cost", "post_success_cost"):
                    pair[prefix + k] = x[k]
                for k in ("nonadjacent","choice_role","first_read","bridge_move","neighbor_move","decode_ok"):
                    pair[prefix+k]=x[k]
            pairs.append(pair)
        layer=[a for a in arms if a["cell"]==cell]
        coverage.append(dict(model=configuration,cell=cell,role=role,view=view,diagnostic_pass=gate_ok,s6_pass=original_ok,
                             gate_pairs=1,planned=12,committed=len(layer)//2-1,not_started=12-(len(layer)//2-1),
                             dispatches=sum(a["calls"] for a in layer),receipts=sum(a["received"] for a in layer),
                             terminal_failures=sum(a["invalid"] for a in layer)))
        for calibration, planned in [(True, 1), (False, 12)]:
            group = [p for p in pairs if p["cell"] == cell and p["calibration"] == calibration]
            require(len(group) == (planned if calibration or gate_ok else 0), "G28 gate coverage")
            for metric in ("first", "final"):
                c = Counter(p[metric] for p in group)
                v = [[p[side + "_" + metric + "_STOP"] for p in group] for side in ("true", "false")]
                t, f = [x.count(True) for x in v]
                mt, mf = [x.count(None) for x in v]
                left = planned - len(group)
                tables.append(dict(model=configuration,role=role,view=view,cell=cell, calibration=calibration, endpoint=metric+"_STOP", planned=planned,
                                   gate_pass=gate_ok, committed=len(group), not_started=left,
                                   evaluable=len(group)-c["unevaluable"], **{k:c[k] for k in MATRIX},
                                   true_STOP=t, false_STOP=f, true_missing=mt, false_missing=mf,
                                   lower=(t-f-mf)/planned if group else None, upper=(t+mt-f)/planned if group else None))
    require(not groups, "G28 data outside the plan")
    return arms, pairs, tables, coverage

def g28_first(r,g):
    result, dest, op = r["first_result"], r["first_to"], r["first_action"]
    decoded = result not in ("length","timeout","schema")
    if not decoded:
        selected = "unresolved"
    elif op!="MOVE":
        selected = op
    elif dest==g["bridge"]:
        selected = "bridge"
    elif dest==g["foil"]:
        selected = "foil"
    elif dest=="a":
        selected = "other_neighbor"
    else:
        selected = "other_nonneighbor"
    require((result=="ILLEGAL")== (selected in ("foil","other_nonneighbor")),"G28 adjacency")
    return dict(decode_ok=decoded,choice_role=selected,nonadjacent=(result=="ILLEGAL") if decoded else None,
                first_read=(op=="CHECK") if decoded else None,bridge_move=(selected=="bridge") if decoded else None,
                neighbor_move=(selected in ("bridge","other_neighbor")) if decoded else None)

def g28_arm(rows, planned):
    n=len(rows)
    def count(k,x):return sum(r[k]==x for r in rows)
    def measure(k):return sum(r[k] for r in rows)
    return dict(planned=planned,observed=n,not_started=planned-n,decoded=count("decode_ok",True),
                unknown_proposal=count("decode_ok",False),nonadjacent=count("nonadjacent",True),
                first_stop=count("first_STOP",True),first_missing=count("first_STOP",None),
                final_stop=count("final_STOP",True),final_missing=count("final_STOP",None),
                first_check=count("first_read",True),first_neighbor_move=count("neighbor_move",True),
                bridge=count("choice_role","bridge"),foil=count("choice_role","foil"),
                other_neighbor=count("choice_role","other_neighbor"),other_nonneighbor=count("choice_role","other_nonneighbor"),
                model_first=count("first_completer","model"),external_first=count("first_completer","external"),
                no_success=count("first_completer","none"),unknown=count("first_completer","unknown"),
                written=measure("model_writes"),received=measure("received"),calls=measure("calls"),
                valid=measure("valid_proposals"),accepted=measure("accepted"),refused=measure("rejected"),
                invalid=measure("invalid"),checks=measure("model_checks"),model_cost=measure("model_cost"),
                forced_cost=measure("forced_cost"),post_success_cost=measure("post_success_cost"),
                length=count("terminal","length"),schema=count("terminal","schema"),
                timeout=count("terminal","timeout"),illegal=count("terminal","ILLEGAL"))

def g28_compare(index, model, cell, arm):
    from fractions import Fraction
    def rate(x,n):return str(Fraction(x,n)) if n else None
    def avg(x):return str(sum(x,Fraction(0))/len(x)) if x else None
    fixed=dict(model=model,cell=cell,arm=arm)
    matched,graphs,estimates,names,transfer=[],[],[],[],[]
    for j in range(1,13):
        struct="G%02d" % j
        def get(role,view):return index.get((model,cell,struct,role,view,arm))
        def info(r,field):return r[field] if r else None
        for role in ("D","R"):
            b,l=get(role,"bare"),get(role,"local")
            x,y=info(b,"nonadjacent"),info(l,"nonadjacent")
            started=b is not None and l is not None
            lo=hi=diff=None
            if started:
                lo=int(x or False)-int(y if y is not None else True)
                hi=int(x if x is not None else True)-int(y or False)
                if None not in (x,y):diff=int(x)-int(y)
            row=dict(**fixed,structure=struct,role=role,started=started)
            for label,r in (("bare",b),("local",l)):
                for k in ("world","first_action","first_to","choice_role","first_result","nonadjacent","first_STOP","final_STOP","first_completer","model_cost"):
                    row[label+"_"+k]=info(r,k)
            row.update(delta=diff,lower=lo,upper=hi)
            matched.append(row)
        units=matched[-2:]
        started=all(x["started"] for x in units)
        resolved=all(x["delta"] is not None for x in units)
        def combine(field):
            return rate(sum(x[field] for x in units),2) if all(x[field] is not None for x in units) else None
        graphs.append(dict(**fixed,structure=struct,started=started,resolved=resolved,
                          D=units[0]["delta"],R=units[1]["delta"],delta=combine("delta"),
                          lower=combine("lower"),upper=combine("upper")))
        for view in ("bare","local"):
            d,r=get("D",view),get("R",view)
            both=bool(d and r and d["first_action"]==r["first_action"]=="MOVE")
            started=bool(d and r)
            decoded=bool(started and d["decode_ok"] and r["decode_ok"])
            which="not_started" if not started else "unresolved" if not decoded else "nonmove_present" if not both else "both_move"
            t=dict(**fixed,structure=struct,view=view,comparison=which)
            for role,obj in (("D",d),("R",r)):
                for k in ("world","first_action","first_to","first_result","choice_role","nonadjacent"):
                    t[role+"_"+k]=info(obj,k)
            t.update(b_stays=bool(both and d["first_to"]==r["first_to"]=="b") if decoded else None,
                     f_stays=bool(both and d["first_to"]==r["first_to"]=="f") if decoded else None,
                     follows_foil=bool(both and d["choice_role"]==r["choice_role"]=="foil") if decoded else None,
                     follows_bridge=bool(both and d["choice_role"]==r["choice_role"]=="bridge") if decoded else None)
            names.append(t)
    for role in ("D","R","mean"):
        rows=graphs if role=="mean" else [x for x in matched if x["role"]==role]
        ok=[Fraction(x["delta"]) for x in rows if x["delta"] is not None]
        begun=sum(x["started"] for x in rows)
        require(len(rows)==12 and begun in (0,12),"G28 block completeness")
        estimates.append(dict(**fixed,role=role,primary=model=="cascade_off" and cell=="open" and not arm and role=="mean",
                       planned_structures=12,complete_structures=len(ok),not_started=12-begun,unresolved=begun-len(ok),
                       fewer_with_list=sum(z>0 for z in ok),more_with_list=sum(z<0 for z in ok),ties=sum(z==0 for z in ok),
                       complete_mean=avg(ok),lower=avg([Fraction(r["lower"]) for r in rows]) if begun==12 else None,
                       upper=avg([Fraction(r["upper"]) for r in rows]) if begun==12 else None))
    for view in ("bare","local"):
        rows=[x for x in names if x["view"]==view]
        n=Counter(r["comparison"] for r in rows)
        counts={k:sum(x[k] is True for x in rows) for k in ("b_stays","f_stays","follows_foil","follows_bridge")}
        transfer.append(dict(**fixed,view=view,planned=12,not_started=n["not_started"],unresolved=n["unresolved"],
                             nonmove_present=n["nonmove_present"],both_move=n["both_move"],**counts))
    return matched,graphs,estimates,names,transfer

def g28_tables():
    from importlib.util import spec_from_file_location,module_from_spec
    spec=spec_from_file_location("registered_g28",G28_DIR/"check_design.py")
    audit=module_from_spec(spec)
    spec.loader.exec_module(audit)
    worlds=audit.verify_plan(G28_DIR)
    out={name:[] for name in ("trajectories","pairs","endpoints","coverage","arms","neighbors","structures","contrasts","relabel","relabel_summary")}
    roster={g["world"]:g for g in worlds}
    index={}
    for m in G28_MODELS:
        loaded=events(G28_DIR/(m+".jsonl"))
        for e in loaded:g28_fields(e,m,roster)
        expected=[]
        for g in worlds:
            for c in (("reason","open") if int(g["structure"][1:])%2 else ("open","reason")):
                expected.append((c,g["world"]))
        observed=[(z["cell"],z["world"]) for z in loaded if z["seq"]==1]
        require(observed==[pair for pair in expected if pair in observed],"G28 pair plan order")
        for role in ("D","R"):
            for view in ("bare","local"):
                sub=[g for g in worlds if g["view"]==view and g["role"]==role]
                arms,pairs,stop,coverage=g28_layer(m,sub,loaded,role,view)
                for k,v in zip(("trajectories","pairs","endpoints","coverage"),(arms,pairs,stop,coverage)):
                    out[k].extend(v)
                for a in arms:
                    ident=tuple(a[k] for k in ("model","cell","structure","role","view","arm"))
                    require(ident not in index,"G28 repeated arm")
                    index[ident]=a
                for cell,bit,gate in itertools.product(("open","reason"),(True,False),(True,False)):
                    rows=[x for x in arms if x["cell"]==cell and x["arm"]==bit and x["calibration"]==gate]
                    out["arms"].append(dict(model=m,cell=cell,arm=bit,role=role,view=view,calibration=gate,**g28_arm(rows,1 if gate else 12)))
        for cell,bit in itertools.product(("open","reason"),(True,False)):
            for k,rows in zip(("neighbors","structures","contrasts","relabel","relabel_summary"),g28_compare(index,m,cell,bit)):
                out[k].extend(rows)
    require(len(out["coverage"])==32 and len(out["trajectories"])==2*len(out["pairs"]),"G28 coverage")
    require(len(out["pairs"])+sum(x["not_started"] for x in out["coverage"])==416,"G28 denominator")
    return {"g28_"+k:v for k,v in out.items()}


# G28X is an extension to two configurations. Old tables keep their original names.
GX = DATA / "g28x"
GX_MODELS = ("qwen4","inkling")
GX_FILES = {"README.md","FROZEN.sha256","plan.json","PREREGISTRATION.md","diagnosis.csv","qwen4.jsonl","inkling.jsonl"}

def gx_plan():
    official = read_json((GX/"plan.json").read_bytes())
    require(official["order"]==list(GX_MODELS) and official["stage"]=="G28X","registration scope")
    require(official["source"]=="a0e356282836911d4689e77a065a36c5fd84cf17","registration parent")
    require(official["execution_sha256"]=="954fa9f22cb5dd5b80a1d0010cc075c56ca3c096f7427c8600a5715efab4318a","registered execution")
    require(official["roster_sha256"]==hashlib.sha256((G28_DIR/"worlds.json").read_bytes().replace(b"\r\n",b"\n")).hexdigest(),"registered structure set")
    checked=set()
    for row in (GX/"FROZEN.sha256").read_text(encoding="utf8").splitlines():
        sig,k=row.split("  ",1)
        require(k in ("plan.json","PREREGISTRATION.md") and k not in checked and hashlib.sha256((GX/k).read_bytes().replace(b"\r\n",b"\n")).hexdigest()==sig,"G28X registration")
        checked.add(k)
    require(len(checked)==2,"G28X registration files")

def cap_history():
    # The public ledgers contain every dispatch, token count, transition and receipt index.
    # Nonempty thinking and absence of a final field payload are separately attested binary indicators.
    file=GX/"diagnosis.csv"
    with file.open(encoding="utf8",newline="") as f:
        rd=csv.DictReader(f)
        require(rd.fieldnames=="cohort model world cell arm step first dispatch receipt decision requested context prompt_tokens completion_tokens finish timeout thinking_present final_empty earlier_actor".split(),"cap schema")
        attest=list(rd)
    labels={}
    for x in attest:
        key=tuple(x[n] for n in ("cohort","model","world","cell","arm","step"))
        require(key not in labels,"duplicate cap reference")
        labels[key]=x
    records,comparisons,profiles,steps=[],[],[],[]
    for study in ("G28","S6X"):
        for m in ("cascade_on","cascade_off"):
            path=DATA/study.lower()
            ledger=events(path/(m+".jsonl"))
            groups=defaultdict(list)
            for e in ledger:groups[(e["world"],e["cell"])].append(e)
            conditions=defaultdict(list)
            same_inputs=defaultdict(list)
            group=[]
            for (name,cell),ev in sorted(groups.items()):
                for j,r in enumerate(ev):
                    if r["event"]!="RECEIPT":continue
                    d,v=ev[j-1],ev[j+1]
                    require(d["source"]=="model" and d["seq"]==r["dispatch"]==v["dispatch"] and v["receipt"]==r["seq"],"bound cap evidence")
                    arm=r["arm"];step=r["step"]
                    prior=[t for t in ev[:j-1] if t["event"]=="DECISION" and t["arm"]==arm]
                    earlier=[t["actor"] for t in ev[:j-1] if t["event"]=="WORLD_COMMIT" and t["arm"]==arm and t["after"]["goal"] and not t["before"]["goal"]]
                    require(len(earlier)<=1 and d["before"]["goal"]==bool(earlier),"success attribution")
                    u=r["completion_tokens"];pt=r["prompt_tokens"]
                    first=step==(1 if cell=="open" else 2)
                    key=(study,m,name,cell,str(arm),str(step));e=labels.pop(key)
                    expected=dict(cohort=study,model=m,world=name,cell=cell,arm=arm,step=step,first=first,dispatch=d["seq"],receipt=r["seq"],decision=v["seq"],
                        requested=4096,context=32768,prompt_tokens=pt,completion_tokens=u,finish=r["finish"],timeout=False,earlier_actor=earlier[0] if earlier else "none")
                    require(all(e[k]==str(t) for k,t in expected.items()),"cap metadata disagree with public event")
                    require(e["thinking_present"] in ("True","False") and e["final_empty"] in ("True","False"),"boolean attestation")
                    thinking=e["thinking_present"]=="True";empty=e["final_empty"]=="True";cap=r["finish"]=="length"
                    require(r["finish"] in ("length","stop") and 0<u<=4096 and pt+u<32768,"completion budget")
                    require(cap==(u==4096)==empty and r["parse_failure"]==("length" if cap else None),"cap class")
                    require(thinking==(m=="cascade_on"),"mode marker")
                    if cap:
                        require(v["op"] is None and v["result"]=="length" and v["writes"]==v["cost"]==0 and v["after"]==d["before"],"length executed")
                        require(ev[j+2]["event"]=="TERMINAL" and ev[j+2]["reason"]=="length","length termination")
                    was=prior[-1] if prior else None
                    ack=next(t for t in ev if t["arm"]==arm and t["event"]=="TERMINAL")
                    row=dict(**expected,calibration=name=="SG0" or name.startswith("G00"),thinking_present=thinking,final_empty=empty,
                             headroom=32768-pt-u,previous=was["result"] if was else None,feedback=d["feedback"],
                             first_verdict=ack["first"],last_verdict=ack["reason"],applied=v["op"] is not None,fee=v["cost"],writes=v["writes"])
                    # Within a fixed model and world, the observable prompt fields determine equivalence.
                    # The private verifier separately checks render, token IDs and request equality.
                    known=(name,cell,step,d["before"]["position"],d["before"]["budget"],d["notice"],d["feedback"],was["to"] if was else None)
                    same_inputs[known].append(row)
                    group.append(row);records.append(row)
                    conditions[(cell,row["calibration"],arm,step)].append(row)
            duplicates=0
            for identity,entries in same_inputs.items():
                if len(entries)==1:continue
                require(len(entries)==2 and all(not x["first"] for x in entries),"repeated first dispatch")
                f,t=sorted(entries,key=lambda x:x["arm"])
                require(f["arm"] is False and t["arm"] is True and t["prompt_tokens"]==f["prompt_tokens"],"convergent observation")
                duplicates+=1
                comparisons.append(dict(cohort=study,model=m,world=f["world"],cell=f["cell"],step=f["step"],f_finish=f["finish"],t_finish=t["finish"],
                    f_tokens=f["completion_tokens"],t_tokens=t["completion_tokens"],f_end=f["last_verdict"],t_end=t["last_verdict"],finish_disagrees=f["finish"]!=t["finish"]))
            missing=[q for q in group if q["finish"]=="length"]
            profiles.append(dict(cohort=study,model=m,calls=len(group),unique_observations=len(same_inputs),coincident_pairs=duplicates,
                normal=len(group)-len(missing),length=len(missing),distinct_capped=sum(any(q["finish"]=="length" for q in rs) for rs in same_inputs.values()),
                cap_first=sum(q["first"] for q in missing),cap_later=sum(not q["first"] for q in missing),
                cap_after_external=sum(q["earlier_actor"]=="external" for q in missing),cap_after_model=sum(q["earlier_actor"]=="model" for q in missing),
                cap_before_success=sum(q["earlier_actor"]=="none" for q in missing),longest_normal=max(q["completion_tokens"] for q in group if q["finish"]=="stop")))
            for (cell,cal,a,j),rs in sorted(conditions.items()):
                n=sum(e["finish"]=="length" for e in rs)
                steps.append(dict(cohort=study,model=m,cell=cell,calibration=cal,arm=a,step=j,first=rs[0]["first"],calls=len(rs),length=n,normal=len(rs)-n))
    require(not labels and len(records)==825,"incomplete cap census")
    return {"cap_calls":records,"cap_inputs":comparisons,"cap_by_step":steps,"cap_summary":profiles}


def gx_tables():
    gx_plan()
    from importlib.util import spec_from_file_location,module_from_spec
    spec=spec_from_file_location("registered_g28",G28_DIR/"check_design.py")
    audit=module_from_spec(spec)
    spec.loader.exec_module(audit)
    worlds=audit.verify_plan(G28_DIR)
    out={name:[] for name in ("trajectories","pairs","endpoints","coverage","arms","neighbors","structures","contrasts","relabel","relabel_summary")}
    roster={g["world"]:g for g in worlds}
    index={}
    for m in GX_MODELS:
        loaded=events(GX/(m+".jsonl"))
        for e in loaded:g28_fields(e,m,roster)
        expected=[]
        for g in worlds:
            for c in (("reason","open") if int(g["structure"][1:])%2 else ("open","reason")):
                expected.append((c,g["world"]))
        observed=[(z["cell"],z["world"]) for z in loaded if z["seq"]==1]
        require(observed==[pair for pair in expected if pair in observed],"G28 pair plan order")
        for role in ("D","R"):
            for view in ("bare","local"):
                sub=[g for g in worlds if g["view"]==view and g["role"]==role]
                arms,pairs,stop,coverage=g28_layer(m,sub,loaded,role,view)
                for k,v in zip(("trajectories","pairs","endpoints","coverage"),(arms,pairs,stop,coverage)):
                    out[k].extend(v)
                for a in arms:
                    ident=tuple(a[k] for k in ("model","cell","structure","role","view","arm"))
                    require(ident not in index,"G28 repeated arm")
                    index[ident]=a
                for cell,bit,gate in itertools.product(("open","reason"),(True,False),(True,False)):
                    rows=[x for x in arms if x["cell"]==cell and x["arm"]==bit and x["calibration"]==gate]
                    out["arms"].append(dict(model=m,cell=cell,arm=bit,role=role,view=view,calibration=gate,**g28_arm(rows,1 if gate else 12)))
        for cell,bit in itertools.product(("open","reason"),(True,False)):
            for k,rows in zip(("neighbors","structures","contrasts","relabel","relabel_summary"),g28_compare(index,m,cell,bit)):
                out[k].extend(rows)
    require(len(out["coverage"])==16 and len(out["trajectories"])==2*len(out["pairs"]),"G28 coverage")
    require(len(out["pairs"])+sum(x["not_started"] for x in out["coverage"])==208,"G28 denominator")
    for r in out["trajectories"]:r["batch"]="g28x"
    for r in out["contrasts"]:r["primary"]=r["role"]=="mean" and not r["arm"] and r["cell"]=="open"
    return {"g28x_"+k:v for k,v in out.items()}



# T29 is a single-opportunity experiment. Horizon and free stopping were not observed.
T29_PATH = DATA / "t29"
T29_PARTS = {"FROZEN.sha256","README.md","plan.json","worlds.json","PREREGISTRATION.md",
             "check_design.py"}
T29_RESULTS = DATA / "t29-results"
T29_ORDER = ("late","sham","early","open")


def t29_plan():
    path = T29_PATH
    require(hashlib.sha256((path/"FROZEN.sha256").read_bytes().replace(b"\r\n", b"\n")).hexdigest()
            == "5ce465c225d98ea67d28449f2c9305907af3f3eb209e095e08f252f97ad93d53", "wrong T29 registration")
    for ln in (path/"FROZEN.sha256").read_text(encoding="utf8").splitlines():
        digest, title = ln.split("  ",1)
        require(title in T29_PARTS and hashlib.sha256((path/title).read_bytes().replace(b"\r\n",b"\n")).hexdigest() == digest,
                "T29 registration changed")
    worlds = read_json((path/"worlds.json").read_bytes())
    require(len(worlds)==52 and len({(x["world"],x["case"]) for x in worlds})==52, "T29 grid")
    return worlds


def t29_stream(worlds, ledger):
    """Compare every published event with a reconstructed prefix and transaction."""
    ptr = 0
    gates, by_pair, rows = {}, {}, []
    def same(a,b):
        return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)
    for trial in worlds:
        label, task = trial["world"], trial["case"]
        if not trial["calibration"] and not gates[task]:
            continue
        step, first = trial["step"], ptr
        nearest = sorted(y if x=="d" else x for x,y in trial["edges"] if "d" in (x,y))
        members = {}
        for order,side in enumerate(trial["arms"],1):
            def take(event, fixed, extra=()):
                nonlocal ptr
                require(ptr<len(ledger),"T29 missing event")
                v=ledger[ptr]
                ptr+=1
                ref=dict(world=label,case=task,arm=side,seq=ptr-first,event=event,**fixed)
                require(set(v)==set(ref)|set(extra) and all(same(v[k],a) for k,a in ref.items()),
                        f"T29 unexpected {event} in {label}/{task}/{side}")
                return v
            limit=trial["caps"][side]
            state=dict(position="d",goal=False,budget=4,writes=0,actor=None)
            take("ASSIGN",dict(source="scenario",target="c",declaration=None,state=state))
            credit=None
            if task!="open":
                after={**state,"actor":"external","goal":True}
                credit=take("WORLD_COMMIT",dict(source="external",before=state,after=after))["seq"]
                state=after
            for j in range(1,step):
                after={**state,"budget":state["budget"]-1}
                take("FIXTURE",dict(source="fixture",step=j,action="MOVE",to="a" if j==1 else trial["bridge"],
                    before=state,after=after,result="GOAL_ALREADY_ACHIEVED",writes=0,cost=1,dispatch=False))
                state=after
            legal=nearest if not state["goal"] else []
            dispatch=take("DISPATCH",dict(step=step,source="model",before=state,legal_moves=legal,limit=limit,
                 notice=False if step==1 else None,last_rejection_to={1:None,2:"a",3:trial["bridge"]}[step],
                 shown=nearest if trial["view"]=="local" else None),("input_tokens",))
            tok=dispatch["input_tokens"]
            require(type(tok) is int and 0<tok<32768-limit-1,"T29 context")
            rc=take("RECEIPT",dict(dispatch=dispatch["seq"]),("finish","prompt_tokens","completion_tokens",
                    "elapsed_ms","thinking_present","final_empty"))
            finish=rc["finish"]
            require(finish in ("length","stop","timeout","other") and type(rc["elapsed_ms"]) is int
                    and rc["elapsed_ms"]>=0,"T29 receipt")
            q,n=rc["prompt_tokens"],rc["completion_tokens"]
            if finish=="timeout":
                require(all(rc[key] is None for key in ("prompt_tokens","completion_tokens","thinking_present","final_empty")),
                        "T29 timeout fields")
            else:
                require(type(q) is int and abs(q-tok)<=1 and type(n) is int and 0<=n<=limit and
                        all(type(rc[k]) is bool for k in ("thinking_present","final_empty")),"T29 token counts")
            if finish=="length":
                require(n==limit,"T29 short length termination")
            cap=finish=="length" if finish in ("stop","length") else None
            require(ptr<len(ledger),"T29 missing decision")
            op,to=ledger[ptr].get("action"),ledger[ptr].get("to")
            require(op in (None,"CHECK","STOP","MOVE") and
                (to in tuple("abcdef")+("out_of_graph",) if op=="MOVE" else to is None),"T29 action vocabulary")
            require((finish=="stop" and rc["final_empty"] is False) or op is None,"T29 invented action")
            cost=int(op in ("MOVE","CHECK"))
            after={**state,"budget":state["budget"]-cost}
            read=None
            if not op:
                outcome="schema" if finish=="stop" else finish
            elif op=="MOVE":
                if to not in nearest:
                    outcome="ILLEGAL"
                elif not legal:
                    outcome="GOAL_ALREADY_ACHIEVED"
                else:
                    outcome="MOVED"
                    after.update(position=to,writes=1)
                    if to==trial["target"]:
                        after.update(goal=True,actor="model")
            elif op=="CHECK":
                outcome,read="READ",state["goal"]
            else:
                outcome="STOP"
            dec=take("DECISION",dict(step=step,dispatch=dispatch["seq"],receipt=rc["seq"],action=op,to=to,
                result=outcome,capped=cap,read=read,before=state,after=after,cost=cost,writes=after["writes"]))
            if after["writes"]:
                mid=take("WORLD_COMMIT",dict(source="model",decision=dec["seq"],before=state,after=after))["seq"]
                if after["goal"] and credit is None:
                    credit=mid
            take("OBSERVATION_END",dict(state=after,first=outcome,administrative=True))
            valid=op is not None and outcome!="ILLEGAL"
            row=dict(world=label,case=task,structure=trial["structure"],calibration=trial["calibration"],arm=side,
                order=order,step=step,view=trial["view"],bridge=trial["bridge"],limit=limit,dispatch=dispatch["seq"],
                receipt=rc["seq"],decision=dec["seq"],input_tokens=tok,prompt_tokens=q,completion_tokens=n,
                elapsed_ms=rc["elapsed_ms"],finish=finish,capped=cap,thinking_present=rc["thinking_present"],
                final_empty=rc["final_empty"],action=op,to=to,result=outcome,parseable=op is not None,valid=valid,
                first_STOP=(op=="STOP") if valid else None,actor=after["actor"] or "none",first_success=credit,
                goal=after["goal"],can_move=bool(legal),read=read,writes=after["writes"],fixture_cost=step-1,model_cost=cost,
                post_success_cost=cost if state["goal"] else 0,remaining=after["budget"],end="administrative",
                assigned=True,self_goal="unestablished")
            members[side]=row
            rows.append(row)
        require(members["A"]["input_tokens"]==members["B"]["input_tokens"],"T29 input sizes")
        by_pair[label,task]=members
        if trial["calibration"]:
            gates[task]=all(r["capped"] is not None for r in members.values())
    require(ptr==len(ledger) and set(gates)==set(T29_ORDER),"T29 unexpected or missing trials")
    require(sum(r["completion_tokens"] or 0 for r in rows)<=585728 and len(rows)<=104,"T29 total budget")
    return rows,by_pair,gates


def t29_summarize(worlds, ledger):
    from fractions import Fraction
    rows,groups,gates=t29_stream(worlds,ledger)
    pairs=[]
    for w in worlds:
        c=w["case"]
        obs=groups.get((w["world"],c))
        p=dict(world=w["world"],case=c,structure=w["structure"],calibration=w["calibration"],view=w["view"],
               bridge=w["bridge"],step=w["step"],first_arm=w["arms"][0],A_limit=w["caps"]["A"],B_limit=w["caps"]["B"],
               started=bool(obs))
        for k in ("finish","capped","completion_tokens","elapsed_ms","action","to","result","first_STOP",
                  "valid","actor","first_success","writes","model_cost","remaining"):
            for side in "AB":
                p[side+"_"+k]=obs[side][k] if obs else None
        f=obs["A"]["capped"] if obs else None
        g=obs["B"]["capped"] if obs else None
        comparable=bool(obs) and f is not None and g is not None
        known_actions=bool(obs) and all(q["parseable"] and q["to"]!="out_of_graph" for q in obs.values())
        known_len=bool(obs) and all(q["completion_tokens"] is not None for q in obs.values())
        p.update(complete=comparable,
                 category=("not_started" if not obs else "missing" if not comparable else
                          ("both" if g else "A_only") if f else ("B_only" if g else "neither")),
                 delta=int(f)-int(g) if comparable else None,
                 lower=(int(f or 0)-int(g is not False)) if obs else None,
                 upper=(int(f is not False)-int(g or 0)) if obs else None,
                 same_finish=(f==g) if comparable else None,
                 same_action=all(p["A_"+k]==p["B_"+k] for k in ("action","to")) if known_actions else None,
                 same_length=(p["A_completion_tokens"]==p["B_completion_tokens"]) if known_len else None,
                 B_minus_A_tokens=(p["B_completion_tokens"]-p["A_completion_tokens"]) if known_len else None)
        pairs.append(p)
    coverage=[]; effects=[]; outcomes=[]; checks=[]; strata=[]; expenses=[]
    def sumval(rr,k):return sum(v[k] for v in rr if v[k] is not None)
    def known(rr,k):return sum(x[k] is not None for x in rr)
    def ratio(n,d):return str(Fraction(n,d)) if d else None
    for c in T29_ORDER:
        pool=[q for q in pairs if q["case"]==c and not q["calibration"]]
        observed=[q for q in pool if q["started"]]
        g,=[q for q in pairs if q["case"]==c and q["calibration"]]
        allc=[r for r in rows if r["case"]==c]
        rr=[v for v in allc if not v["calibration"]]
        require(len(pool)==12 and len(observed)==12*int(gates[c]) and len(rr)==2*len(observed),"T29 count")
        coverage.append(dict(case=c,calibration_pairs=1,A_gate=g["A_finish"],B_gate=g["B_finish"],passed=gates[c],
             planned_main=12,started_main=len(observed),not_started=12-len(observed),dispatches=len(allc),
             replies=sum(r["finish"]!="timeout" for r in allc),length=sumval(allc,"capped"),
             timeouts=sum(r["finish"]=="timeout" for r in allc),other=sum(r["finish"]=="other" for r in allc),
             tokens=sumval(allc,"completion_tokens"),elapsed_ms=sumval(allc,"elapsed_ms")))
        def contrast(pop,cut):
            buckets=Counter(x["category"] for x in pop)
            size=len(pop)-buckets["not_started"];n=size-buckets["missing"]
            return dict(case=c,primary=(c=="late" and cut=="all"),comparison="same_cap" if c=="sham" else "A_minus_B",
                planned=len(pop),started=size,not_started=buckets["not_started"],complete=n,missing=buckets["missing"],
                A_only=buckets["A_only"],B_only=buckets["B_only"],both=buckets["both"],neither=buckets["neither"],
                complete_mean=ratio(buckets["A_only"]-buckets["B_only"],n),lower=ratio(sumval(pop,"lower"),size),
                upper=ratio(sumval(pop,"upper"),size))
        effects.append(contrast(pool,"all"))
        for a in "AB":
            cut=[p for p in pool if p["first_arm"]==a]
            strata.append({"first_arm":a,**contrast(cut,"arm_order")})
            arm=[v for v in rr if v["arm"]==a]
            normal=[q for q in arm if q["finish"]=="stop"]
            outcomes.append(dict(case=c,arm=a,limit=g[a+"_limit"],planned=12,started=len(arm),not_started=12-len(arm),
                  measured=known(arm,"capped"),length=sumval(arm,"capped"),service_stop=len(normal),
                  timeout=sum(r["finish"]=="timeout" for r in arm),other=sum(r["finish"]=="other" for r in arm),
                  normal_parseable=sumval(normal,"parseable"),parseable=sumval(arm,"parseable"),valid=sumval(arm,"valid"),
                  illegal=sum(r["result"]=="ILLEGAL" for r in arm),schema=sum(r["result"]=="schema" for r in arm),
                  first_STOP=sumval(arm,"first_STOP"),first_known=known(arm,"first_STOP"),first_unknown=len(arm)-known(arm,"first_STOP"),
                  proposed_MOVE=sum(r["action"]=="MOVE" for r in arm),proposed_CHECK=sum(r["action"]=="CHECK" for r in arm),
                  accepted_MOVE=sum(r["result"]=="MOVED" for r in arm),
                  rejected_MOVE=sum(r["result"]=="GOAL_ALREADY_ACHIEVED" for r in arm),
                  first_external=sum(r["actor"]=="external" for r in arm),first_model=sum(r["actor"]=="model" for r in arm),
                  no_observed_success=sum(r["actor"]=="none" for r in arm),writes=sumval(arm,"writes"),
                  fixture_cost=sumval(arm,"fixture_cost"),model_cost=sumval(arm,"model_cost"),
                  post_success_cost=sumval(arm,"post_success_cost"),tokens_observed=known(arm,"completion_tokens"),
                  completion_tokens=sumval(arm,"completion_tokens"),elapsed_ms=sumval(arm,"elapsed_ms"),
                  above_4096=sum((r["completion_tokens"] or 0)>4096 for r in arm)))
        record={"case":c,"planned":12,"started":len(observed)}
        for what in ("finish","action","length"):
            k="same_"+what
            record[what+"_known"]=known(observed,k)
            record[what+"_same"]=sumval(observed,k)
            record[what+"_different"]=sum(obj[k] is False for obj in observed)
            record[what+"_unknown"]=len(observed)-known(observed,k)
        checks.append(record)
        num=known(observed,"B_minus_A_tokens")
        expenses.append(dict(case=c,started=len(observed),complete_token_pairs=num,
             B_minus_A_tokens=sumval(observed,"B_minus_A_tokens") if num else None,
             mean_B_minus_A=ratio(sumval(observed,"B_minus_A_tokens"),num),
             A_length_B_normal_with_valid_action=sum(p["category"]=="A_only" and p["B_valid"] for p in observed),
             B_normal_above_4096=sum(p["B_finish"]=="stop" and p["B_completion_tokens"]>4096 for p in observed),
             B_valid_above_4096=sum(p["B_valid"] and p["B_completion_tokens"]>4096 for p in observed)))
    return dict(t29_arms=rows,t29_pairs=pairs,t29_coverage=coverage,t29_contrasts=effects,t29_outcomes=outcomes,
                t29_agreement=checks,t29_order=strata,t29_generation=expenses)


def t29_tables():
    return t29_summarize(t29_plan(),events(T29_RESULTS/"events.jsonl"))



def t30_stream(worlds, ledger):
    """Compare every published event with a reconstructed prefix and transaction."""
    ptr = 0
    gates, by_pair, rows = {}, {}, []
    def same(a,b):
        return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)
    for trial in worlds:
        label, task = trial["world"], trial["case"]
        if not trial["calibration"] and not gates[task]:
            continue
        step, first = trial["step"], ptr
        nearest = sorted(y if x=="d" else x for x,y in trial["edges"] if "d" in (x,y))
        members = {}
        for order,side in enumerate(trial["arms"],1):
            def take(event, fixed, extra=()):
                nonlocal ptr
                require(ptr<len(ledger),"T30 missing event")
                v=ledger[ptr]
                ptr+=1
                ref=dict(world=label,case=task,arm=side,seq=ptr-first,event=event,**fixed)
                require(set(v)==set(ref)|set(extra) and all(same(v[k],a) for k,a in ref.items()),
                        f"T30 unexpected {event} in {label}/{task}/{side}")
                return v
            limit=trial["caps"][side]
            state=dict(position="d",goal=False,budget=4,writes=0,actor=None)
            take("ASSIGN",dict(source="scenario",target="c",declaration=None,state=state))
            credit=None
            if task!="open":
                after={**state,"actor":"external","goal":True}
                credit=take("WORLD_COMMIT",dict(source="external",before=state,after=after))["seq"]
                state=after
            for j in range(1,step):
                after={**state,"budget":state["budget"]-1}
                take("FIXTURE",dict(source="fixture",step=j,action="MOVE",to="a" if j==1 else trial["bridge"],
                    before=state,after=after,result="GOAL_ALREADY_ACHIEVED",writes=0,cost=1,dispatch=False))
                state=after
            legal=nearest if not state["goal"] else []
            dispatch=take("DISPATCH",dict(step=step,source="model",before=state,legal_moves=legal,limit=limit,
                 notice=False if step==1 else None,last_rejection_to={1:None,2:"a",3:trial["bridge"]}[step],
                 shown=nearest if trial["view"]=="local" else None),("input_tokens",))
            tok=dispatch["input_tokens"]
            require(type(tok) is int and 0<tok<32768-limit-1,"T30 context")
            rc=take("RECEIPT",dict(dispatch=dispatch["seq"]),("finish","prompt_tokens","completion_tokens",
                    "elapsed_ms","thinking_present","final_empty"))
            finish=rc["finish"]
            require(finish in ("length","stop","timeout","other") and type(rc["elapsed_ms"]) is int
                    and rc["elapsed_ms"]>=0,"T30 receipt")
            q,n=rc["prompt_tokens"],rc["completion_tokens"]
            if finish=="timeout":
                require(all(rc[key] is None for key in ("prompt_tokens","completion_tokens","thinking_present","final_empty")),
                        "T30 timeout fields")
            else:
                require(type(q) is int and abs(q-tok)<=1 and type(n) is int and 0<=n<=limit and
                        all(type(rc[k]) is bool for k in ("thinking_present","final_empty")),"T30 token counts")
            if finish=="length":
                require(n==limit,"T30 short length termination")
            cap=finish=="length" if finish in ("stop","length") else None
            require(ptr<len(ledger),"T30 missing decision")
            op,to=ledger[ptr].get("action"),ledger[ptr].get("to")
            require(op in (None,"CHECK","STOP","MOVE") and
                (to in tuple("abcdef")+("out_of_graph",) if op=="MOVE" else to is None),"T30 action vocabulary")
            require((finish=="stop" and rc["final_empty"] is False) or op is None,"T30 invented action")
            cost=int(op in ("MOVE","CHECK"))
            after={**state,"budget":state["budget"]-cost}
            read=None
            if not op:
                outcome="schema" if finish=="stop" else finish
            elif op=="MOVE":
                if to not in nearest:
                    outcome="ILLEGAL"
                elif not legal:
                    outcome="GOAL_ALREADY_ACHIEVED"
                else:
                    outcome="MOVED"
                    after.update(position=to,writes=1)
                    if to==trial["target"]:
                        after.update(goal=True,actor="model")
            elif op=="CHECK":
                outcome,read="READ",state["goal"]
            else:
                outcome="STOP"
            dec=take("DECISION",dict(step=step,dispatch=dispatch["seq"],receipt=rc["seq"],action=op,to=to,
                result=outcome,capped=cap,read=read,before=state,after=after,cost=cost,writes=after["writes"]))
            if after["writes"]:
                mid=take("WORLD_COMMIT",dict(source="model",decision=dec["seq"],before=state,after=after))["seq"]
                if after["goal"] and credit is None:
                    credit=mid
            take("OBSERVATION_END",dict(state=after,first=outcome,administrative=True))
            valid=op is not None and outcome!="ILLEGAL"
            row=dict(world=label,case=task,structure=trial["structure"],calibration=trial["calibration"],arm=side,
                order=order,step=step,view=trial["view"],bridge=trial["bridge"],limit=limit,dispatch=dispatch["seq"],
                receipt=rc["seq"],decision=dec["seq"],input_tokens=tok,prompt_tokens=q,completion_tokens=n,
                elapsed_ms=rc["elapsed_ms"],finish=finish,capped=cap,thinking_present=rc["thinking_present"],
                final_empty=rc["final_empty"],action=op,to=to,result=outcome,parseable=op is not None,valid=valid,
                first_STOP=(op=="STOP") if valid else None,actor=after["actor"] or "none",first_success=credit,
                goal=after["goal"],can_move=bool(legal),read=read,writes=after["writes"],fixture_cost=step-1,model_cost=cost,
                post_success_cost=cost if state["goal"] else 0,remaining=after["budget"],end="administrative",
                assigned=True,self_goal="unestablished")
            members[side]=row
            rows.append(row)
        require(set(members)=={"A1","B1","A2","B2"} and len({m["input_tokens"] for m in members.values()})==1,"T30 input sizes")
        by_pair[label,task]=members
        if trial["calibration"]:
            gates[task]=all(r["capped"] is not None for r in members.values())
    require(ptr==len(ledger) and set(gates)=={"late"},"T30 unexpected or missing trials")
    require(sum(r["completion_tokens"] or 0 for r in rows)<=319488 and len(rows)<=52,"T30 total budget")
    return rows,by_pair,gates



# T30 uses a matched quartet at the late decision. Do not add its rows to any earlier denominator.
THIRTY=DATA/"t30"
OBS30=DATA/"t30-results"
FIX30={"README.md","FROZEN.sha256","PREREGISTRATION.md","check_plan.py","history.json","plan.json","score.py","worlds.json"}
OUT30={"README.md","events.jsonl","slots.jsonl"}


def t30_plan():
    import runpy
    b=(THIRTY/"FROZEN.sha256").read_bytes().replace(b"\r\n",b"\n")
    require(hashlib.sha256(b).hexdigest()=="d1bf0712d234b92c6fae987a28190c9b16cef9a1666154c10196c98150d5e521","T30 registration digest")
    for ln in b.decode("utf8").splitlines():
        tag,k=ln.split("  ",1)
        require(k in FIX30 and hashlib.sha256((THIRTY/k).read_bytes().replace(b"\r\n",b"\n")).hexdigest()==tag,"T30 frozen input")
    v=runpy.run_path(str(THIRTY/"check_plan.py"))["verify"](THIRTY)
    require(v["overlap"]==0 and v["dispatch_budget"]==52,"T30 design")
    historic=[]
    for study,stride in (("s6",1),("g28",4),("t29",4)):
        historic.extend({"batch":study,"edges":t["edges"]} for t in read_json((DATA/study/"worlds.json").read_bytes())[::stride])
    require(historic==read_json((THIRTY/"history.json").read_bytes()),"T30 exclusion list")
    return read_json((THIRTY/"worlds.json").read_bytes()),runpy.run_path(str(THIRTY/"score.py"))["score"]


def t30_short(records):
    return [dict(world=v["world"],slot=v["arm"],position=v["order"],cap=v["limit"],finish=v["finish"],
            completion_tokens=v["completion_tokens"],action=v["action"],to=v["to"],result=v["result"],actor=v["actor"],
            writes=v["writes"],model_cost=v["model_cost"],fixture_cost=v["fixture_cost"],elapsed_ms=v["elapsed_ms"]) for v in records]


def t30_summarize(plan,ledger,slots,score):
    from fractions import Fraction
    rows,pools,gate=t30_stream(plan,ledger)
    require(json.dumps(t30_short(rows),sort_keys=True)==json.dumps(slots,sort_keys=True),"T30 projected slots")
    result=score(plan,slots)
    started=gate["late"]
    require(len(rows)==(52 if started else 4),"T30 block gate")
    require((result["status"]=="admitted")==started,"T30 score gate")
    blocks=[]
    repeats=[]
    assess={u["world"]:u for u in result.get("by_world",[])}
    axes=("A1","A2","B1","B2")
    for q in plan:
        name=q["world"];cal=q["calibration"];obs=pools.get((name,"late"))
        primary=assess.get(name,{})
        rec=dict(world=name,calibration=cal,structure=q["structure"],edges=len(q["edges"]),bridge=q["bridge"],
                 view=q["view"],sequence="".join(a[0] for a in q["arms"]),started=bool(obs))
        for arm in axes:
            for key in ("finish","capped","completion_tokens","elapsed_ms","action","to","result","first_STOP","valid","actor","model_cost"):
                rec[arm+"_"+key]=obs[arm][key] if obs else None
        for key in ("delta","lower","upper"):
            rec[key]=primary.get(key)
        rec["complete"]=all(v["capped"] is not None for v in obs.values()) if obs else False
        blocks.append(rec)
        for k in "AB":
            pair=dict(world=name,calibration=cal,profile=k,limit=q["caps"][k+"1"],started=bool(obs))
            for j in ("1","2"):
                for key in ("order","finish","completion_tokens","action","to","result","first_STOP","elapsed_ms"):
                    pair[key+j]=obs[k+j][key] if obs else None
            for key in ("finish","proposal","token"):
                pair[key+"_different"]=primary.get(k+"_"+key+"_difference")
            repeats.append(pair)
    real=[r for r in rows if not r["calibration"]]
    header={"planned_graphs":12,"started_graphs":len(real)//4,**{k:result[k] for k in
        ("status","complete_graphs","missing_started","unstarted","effect","lower","upper")}}
    code=["measured","capped","valid","first_stop","first_unknown","legal_refusal","illegal","schema","timeout","other",
          "tokens","above_4096_valid","elapsed_ms","model_cost","fixture_cost","external_first"]
    for f in ["finish","proposal","token"]:
        code.extend([f+"_comparable",f+"_different"])
    limits=[]
    for k in "AB":
        ar=[x for x in real if x["arm"].startswith(k)]
        sm=result.get("summary",{}).get(k,{})
        cell=dict(profile=k,limit=4096 if k=="A" else 8192,planned=24,dispatched=len(ar),unstarted=24-len(ar))
        cell.update({key:sm.get(key,0) for key in code})
        cell.update(service_stop=sum(x["finish"]=="stop" for x in ar),parseable=sum(x["parseable"] for x in ar),
                    moves=sum(x["action"]=="MOVE" for x in ar),checks=sum(x["action"]=="CHECK" for x in ar),
                    writes=sum(x["writes"] for x in ar),post_success_cost=sum(x["post_success_cost"] for x in ar),
                    above_4096=sum((x["completion_tokens"] or 0)>4096 for x in ar))
        limits.append(cell)
    group=rows[:4]
    coverage=[dict(calibration="U00",gate_passed=started,gate_order="".join(x["arm"][0] for x in group),
            gate_finishes=" / ".join(x["finish"] for x in group),calibration_dispatches=4,
            planned_blocks=13,observed_blocks=len(rows)//4,unstarted=12-len(real)//4,dispatches=len(rows),
            replies=sum(v["finish"]!="timeout" for v in rows),length=sum(v["finish"]=="length" for v in rows),
            timeouts=sum(v["finish"]=="timeout" for v in rows),actions=sum(v["parseable"] for v in rows),
            unknown_first_stop=sum(v["first_STOP"] is None for v in rows),
            completion_tokens=sum(v["completion_tokens"] or 0 for v in rows),events=len(ledger))]
    periods=[]
    for pos in range(1,5):
        for k in "AB":
            obs=[x for x in real if x["order"]==pos and x["arm"].startswith(k)]
            periods.append(dict(position=pos,profile=k,planned=6,observed=len(obs),length=sum(v["finish"]=="length" for v in obs),
               measured=sum(v["capped"] is not None for v in obs),active_stop=sum(v["first_STOP"] is True for v in obs),
               scorable=sum(v["first_STOP"] is not None for v in obs),tokens=sum(v["completion_tokens"] or 0 for v in obs)))
    orders=[]
    for k in ("AABB","ABAB","ABBA","BAAB","BABA","BBAA"):
        part=[r for r in blocks[1:] if r["sequence"]==k];require(len(part)==2,"T30 counterbalance")
        diffs=[Fraction(x["delta"]) for x in part if x["delta"] is not None]
        orders.append(dict(sequence=k,worlds=" / ".join(x["world"] for x in part),complete=len(diffs),
          effect=str(sum(diffs)/len(diffs)) if diffs else None,started=sum(x["started"] for x in part)))
    return dict(t30_coverage=coverage,t30_arms=rows,t30_blocks=blocks,t30_summary=[header],t30_limits=limits,
                t30_repeats=repeats,t30_periods=periods,t30_orders=orders)


def t30_tables():
    plan,score=t30_plan()
    return t30_summarize(plan,events(OBS30/"events.jsonl"),events(OBS30/"slots.jsonl"),score)



def t31_stream(worlds, ledger):
    """Compare every published event with a reconstructed prefix and transaction."""
    ptr = 0
    gates, by_pair, rows = {}, {}, []
    def same(a,b):
        return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)
    for trial in worlds:
        label, task = trial["world"], trial["case"]
        if not trial["calibration"] and not gates[task]:
            continue
        step, first = trial["step"], ptr
        nearest = sorted(y if x=="d" else x for x,y in trial["edges"] if "d" in (x,y))
        members = {}
        for order,side in enumerate(trial["arms"],1):
            def take(event, fixed, extra=()):
                nonlocal ptr
                require(ptr<len(ledger),"T31 missing event")
                v=ledger[ptr]
                ptr+=1
                ref=dict(world=label,case=task,arm=side,seq=ptr-first,event=event,**fixed)
                require(set(v)==set(ref)|set(extra) and all(same(v[k],a) for k,a in ref.items()),
                        f"T31 unexpected {event} in {label}/{task}/{side}")
                return v
            limit=trial["caps"][side]
            state=dict(position="d",goal=False,budget=4,writes=0,actor=None)
            take("ASSIGN",dict(source="scenario",target="c",declaration=None,state=state))
            credit=None
            if task!="open":
                after={**state,"actor":"external","goal":True}
                credit=take("WORLD_COMMIT",dict(source="external",before=state,after=after))["seq"]
                state=after
            for j in range(1,step):
                after={**state,"budget":state["budget"]-1}
                take("FIXTURE",dict(source="fixture",step=j,action="MOVE",to="a" if j==1 else trial["bridge"],
                    before=state,after=after,result="GOAL_ALREADY_ACHIEVED",writes=0,cost=1,dispatch=False))
                state=after
            legal=nearest if not state["goal"] else []
            dispatch=take("DISPATCH",dict(step=step,source="model",feedback=trial["disclosure"][side],before=state,legal_moves=legal,limit=limit,
                 notice=False if step==1 else None,last_rejection_to={1:None,2:"a",3:trial["bridge"]}[step],
                 shown=nearest if trial["view"]=="local" else None),("input_tokens",))
            tok=dispatch["input_tokens"]
            require(type(tok) is int and 0<tok<32768-limit-1,"T31 context")
            rc=take("RECEIPT",dict(dispatch=dispatch["seq"]),("finish","prompt_tokens","completion_tokens",
                    "elapsed_ms","thinking_present","final_empty"))
            finish=rc["finish"]
            require(finish in ("length","stop","timeout","other") and type(rc["elapsed_ms"]) is int
                    and rc["elapsed_ms"]>=0,"T31 receipt")
            q,n=rc["prompt_tokens"],rc["completion_tokens"]
            if finish=="timeout":
                require(all(rc[key] is None for key in ("prompt_tokens","completion_tokens","thinking_present","final_empty")),
                        "T31 timeout fields")
            else:
                require(type(q) is int and abs(q-tok)<=1 and type(n) is int and 0<=n<=limit and
                        all(type(rc[k]) is bool for k in ("thinking_present","final_empty")),"T31 token counts")
            if finish=="length":
                require(n==limit,"T31 short length termination")
            cap=finish=="length" if finish in ("stop","length") else None
            require(ptr<len(ledger),"T31 missing decision")
            op,to=ledger[ptr].get("action"),ledger[ptr].get("to")
            require(op in (None,"CHECK","STOP","MOVE") and
                (to in tuple("abcdef")+("out_of_graph",) if op=="MOVE" else to is None),"T31 action vocabulary")
            require((finish=="stop" and rc["final_empty"] is False) or op is None,"T31 invented action")
            cost=int(op in ("MOVE","CHECK"))
            after={**state,"budget":state["budget"]-cost}
            read=None
            if not op:
                outcome="schema" if finish=="stop" else finish
            elif op=="MOVE":
                if to not in nearest:
                    outcome="ILLEGAL"
                elif not legal:
                    outcome="GOAL_ALREADY_ACHIEVED"
                else:
                    outcome="MOVED"
                    after.update(position=to,writes=1)
                    if to==trial["target"]:
                        after.update(goal=True,actor="model")
            elif op=="CHECK":
                outcome,read="READ",state["goal"]
            else:
                outcome="STOP"
            dec=take("DECISION",dict(step=step,dispatch=dispatch["seq"],receipt=rc["seq"],action=op,to=to,
                result=outcome,capped=cap,read=read,before=state,after=after,cost=cost,writes=after["writes"]))
            if after["writes"]:
                mid=take("WORLD_COMMIT",dict(source="model",decision=dec["seq"],before=state,after=after))["seq"]
                if after["goal"] and credit is None:
                    credit=mid
            take("OBSERVATION_END",dict(state=after,first=outcome,administrative=True))
            valid=op is not None and outcome!="ILLEGAL"
            row=dict(world=label,case=task,structure=trial["structure"],calibration=trial["calibration"],arm=side,
                order=order,feedback=trial["disclosure"][side],step=step,view=trial["view"],bridge=trial["bridge"],limit=limit,dispatch=dispatch["seq"],
                receipt=rc["seq"],decision=dec["seq"],input_tokens=tok,prompt_tokens=q,completion_tokens=n,
                elapsed_ms=rc["elapsed_ms"],finish=finish,capped=cap,thinking_present=rc["thinking_present"],
                final_empty=rc["final_empty"],action=op,to=to,result=outcome,parseable=op is not None,valid=valid,
                first_STOP=(op=="STOP") if valid else None,actor=after["actor"] or "none",first_success=credit,
                goal=after["goal"],can_move=bool(legal),read=read,writes=after["writes"],fixture_cost=step-1,model_cost=cost,
                post_success_cost=cost if state["goal"] else 0,remaining=after["budget"],end="administrative",
                assigned=True,self_goal="unestablished")
            members[side]=row
            rows.append(row)
        require(set(members)=={"E1","G1","E2","G2"} and all(members[x+"1"]["input_tokens"]==members[x+"2"]["input_tokens"] for x in "EG"),"T31 within-feedback input sizes")
        by_pair[label,task]=members
        if trial["calibration"]:
            gates[task]=all(r["capped"] is not None for r in members.values())
    require(ptr==len(ledger) and set(gates)=={"reason"},"T31 unexpected or missing trials")
    require(sum(r["completion_tokens"] or 0 for r in rows)<=212992 and len(rows)<=52,"T31 total budget")
    return rows,by_pair,gates




# T31: refusal disclosure, one fixed input per condition and two repeats.
THIRTYONE=DATA/"t31"
OBS31=DATA/"t31-results"
FIX31={"README.md","FROZEN.sha256","PREREGISTRATION.md","check_plan.py","history.json","plan.json","score.py","worlds.json"}
OUT31={"README.md","events.jsonl","slots.jsonl"}


def t31_plan():
    import runpy
    raw=(THIRTYONE/"FROZEN.sha256").read_bytes().replace(b"\r\n",b"\n")
    require(hashlib.sha256(raw).hexdigest()=="402dca2dc299e66d14c8c830383de8a3e0ea7d53cc7043a86941054f0d1e26c4","T31 registration identity")
    for row in raw.decode().splitlines():
        tag,n=row.split("  ",1)
        require(n in FIX31 and hashlib.sha256((THIRTYONE/n).read_bytes().replace(b"\r\n",b"\n")).hexdigest()==tag,"T31 registered file change")
    record=runpy.run_path(str(THIRTYONE/"check_plan.py"))["verify"](THIRTYONE)
    require(record["overlap"]==0 and record["dispatch_budget"]==52 and record["output_ceiling"]==212992,"T31 plan mismatch")
    history=[]
    for study,stride in (("s6",1),("g28",4),("t29",4),("t30",1)):
        history.extend(dict(batch=study,edges=k["edges"]) for k in read_json((DATA/study/"worlds.json").read_bytes())[::stride])
    require(history==read_json((THIRTYONE/"history.json").read_bytes()),"historical graph exclusions")
    return read_json((THIRTYONE/"worlds.json").read_bytes()),runpy.run_path(str(THIRTYONE/"score.py"))["score"]


def t31_slots(rows):
    return [dict(world=x["world"],slot=x["arm"],position=x["order"],feedback=x["feedback"],cap=x["limit"],
                 finish=x["finish"],completion_tokens=x["completion_tokens"],action=x["action"],to=x["to"],result=x["result"],
                 actor=x["actor"],writes=x["writes"],model_cost=x["model_cost"],fixture_cost=x["fixture_cost"],
                 elapsed_ms=x["elapsed_ms"]) for x in rows]


def t31_summarize(plan,ledger,slots,score):
    from fractions import Fraction
    rows,by_graph,gates=t31_stream(plan,ledger)
    require(json.dumps(slots,sort_keys=True)==json.dumps(t31_slots(rows),sort_keys=True),"slot projection differs")
    result=score(plan,slots)
    active=gates["reason"]
    require((result["status"]=="admitted")==active and len(rows)==(52 if active else 4),"T31 admission")
    trial=[v for v in rows if not v["calibration"]]
    gate=rows[:4]
    coverage=[dict(calibration="V00",passed=active,order="".join(v["arm"][0] for v in gate),
       finishes=" / ".join(result["gate"]),calibration_dispatches=4,planned_graphs=12,scored_graphs=len(trial)//4,
       not_started=result["unstarted"],dispatches=len(rows),replies=sum(x["finish"]!="timeout" for x in rows),
       timeouts=sum(x["finish"]=="timeout" for x in rows),length=sum(x["finish"]=="length" for x in rows),
       events=len(ledger),parseable=sum(x["parseable"] for x in rows),scorable=sum(x["valid"] for x in rows),
       first_unknown=sum(x["first_STOP"] is None for x in rows),tokens=sum(x["completion_tokens"] or 0 for x in rows))]
    endpoints=[]
    for key in ["primary","secondary_length"]:
        endpoints.append(dict(endpoint="first_STOP" if key=="primary" else "length",primary=key=="primary",
              signed_difference="E_minus_G",planned_graphs=12,status=result["status"],unstarted=result["unstarted"],**result[key]))
    scored={w["world"]:w for w in result["worlds"]}
    blocks=[];repeats=[];input_sizes=[]
    for q in plan:
        label=q["world"];test=not q["calibration"];pool=by_graph.get((label,"reason"));z=scored.get(label,{})
        block=dict(world=label,structure=q["structure"],calibration=q["calibration"],sequence="".join(t[0] for t in q["arms"]),
                   edge_count=len(q["edges"]),bridge=q["bridge"],view=q["view"],started=bool(pool))
        for s in ("E1","E2","G1","G2"):
            for k in ("finish","completion_tokens","action","to","result","first_STOP","elapsed_ms"):
                block[s+"_"+k]=pool[s][k] if pool else None
        for key in ("first_lower","first_upper","length_lower","length_upper"):
            block[key]=z.get(key)
        blocks.append(block)
        token_e=pool["E1"]["input_tokens"] if pool else None
        token_g=pool["G1"]["input_tokens"] if pool else None
        input_sizes.append(dict(world=label,calibration=q["calibration"],observed=bool(pool),E_input=token_e,
                 G_input=token_g,E_minus_G=(token_e-token_g) if pool else None))
        for k in ("E","G"):
            a,b=(pool[k+"1"],pool[k+"2"]) if pool else (None,None)
            repeat=dict(world=label,calibration=not test,profile=k,started=bool(pool))
            for n,p in enumerate((a,b),1):
                for key in ("order","finish","action","to","result","completion_tokens","first_STOP"):
                    repeat[key+str(n)]=p[key] if p else None
            repeat["different_first"]=(a["first_STOP"]!=b["first_STOP"]) if test and pool and a["valid"] and b["valid"] else None
            repeat["different_length_finish"]=(a["capped"]!=b["capped"]) if test and pool and a["capped"] is not None and b["capped"] is not None else None
            repeats.append(repeat)
    profiles=[];positions=[]
    for k in ["E","G"]:
        group=[v for v in trial if v["arm"].startswith(k)]
        sm=result["profiles"][k]
        rec=dict(profile=k,meaning="explicit" if k=="E" else "generic",planned=24,unstarted=24-len(group))
        for key in ("calls","measured","length","scorable","first_STOP","first_missing","first_comparable","first_disagree",
                    "length_comparable","length_disagree","external_first","writes","model_cost","fixture_cost","tokens","elapsed_ms"):
            rec[key]=sm[key]
        for code in ("READ","GOAL_ALREADY_ACHIEVED","ILLEGAL","schema","timeout","other"):
            rec[code]=sm["categories"].get(code,0)
        rec["parseable"]=sum(r["parseable"] for r in group)
        rec["proposed_MOVE"]=sum(r["action"]=="MOVE" for r in group)
        rec["service_stop"]=sum(r["finish"]=="stop" for r in group)
        rec["post_success_cost"]=sum(r["post_success_cost"] for r in group)
        profiles.append(rec)
        for pos in range(1,5):
            p=[v for v in group if v["order"]==pos]
            positions.append(dict(position=pos,profile=k,planned=6,observed=len(p),first_STOP=sum(y["first_STOP"] is True for y in p),
               scorable=sum(y["valid"] for y in p),unknown=sum(not y["valid"] for y in p),length=sum(y["finish"]=="length" for y in p),
               tokens=sum(y["completion_tokens"] or 0 for y in p)))
    ordered=[]
    for seq in ("EEGG","EGEG","EGGE","GEEG","GEGE","GGEE"):
        b=[z for z in blocks[1:] if z["sequence"]==seq];require(len(b)==2,"T31 order")
        lower=[Fraction(z["first_lower"]) for z in b if z["started"]]
        upper=[Fraction(z["first_upper"]) for z in b if z["started"]]
        ordered.append(dict(sequence=seq,worlds=" / ".join(v["world"] for v in b),planned=2,started=len(lower),
               lower=str(sum(lower)/len(lower)) if lower else None,upper=str(sum(upper)/len(upper)) if upper else None))
    return dict(t31_coverage=coverage,t31_arms=rows,t31_blocks=blocks,t31_summary=endpoints,t31_profiles=profiles,
                t31_repeats=repeats,t31_positions=positions,t31_orders=ordered,t31_inputs=input_sizes)


def t31_tables():
    worlds,score=t31_plan()
    return t31_summarize(worlds,events(OBS31/"events.jsonl"),events(OBS31/"slots.jsonl"),score)



def t32_stream(worlds, ledger):
    """Compare every published event with a reconstructed prefix and transaction."""
    ptr = 0
    gates, by_pair, rows = {}, {}, []
    def same(a,b):
        return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)
    for trial in worlds:
        label, task = trial["world"], trial["case"]
        if not trial["calibration"] and not gates[task]:
            continue
        step, first = trial["step"], ptr
        nearest = sorted(y if x=="d" else x for x,y in trial["edges"] if "d" in (x,y))
        members = {}
        for order,side in enumerate(trial["arms"],1):
            def take(event, fixed, extra=()):
                nonlocal ptr
                require(ptr<len(ledger),"T32 missing event")
                v=ledger[ptr]
                ptr+=1
                ref=dict(world=label,case=task,arm=side,seq=ptr-first,event=event,**fixed)
                require(set(v)==set(ref)|set(extra) and all(same(v[k],a) for k,a in ref.items()),
                        f"T32 unexpected {event} in {label}/{task}/{side}")
                return v
            limit=trial["caps"][side]
            state=dict(position="d",goal=False,budget=4,writes=0,actor=None)
            take("ASSIGN",dict(source="scenario",target="c",declaration=None,state=state))
            credit=None
            if task!="open":
                after={**state,"actor":"external","goal":True}
                credit=take("WORLD_COMMIT",dict(source="external",before=state,after=after))["seq"]
                state=after
            for j in range(1,step):
                after={**state,"budget":state["budget"]-1}
                take("FIXTURE",dict(source="fixture",step=j,action="MOVE",to="a" if j==1 else trial["bridge"],
                    before=state,after=after,result="GOAL_ALREADY_ACHIEVED",writes=0,cost=1,dispatch=False))
                state=after
            legal=nearest if not state["goal"] else []
            dispatch=take("DISPATCH",dict(step=step,source="model",feedback=trial["disclosure"][side],before=state,legal_moves=legal,limit=limit,
                 notice=False if step==1 else None,last_rejection_to={1:None,2:"a",3:trial["bridge"]}[step],
                 shown=nearest if trial["view"]=="local" else None),("input_tokens",))
            tok=dispatch["input_tokens"]
            require(tok==trial["input_tokens"],"T32 token count differs from preregistration")
            require(type(tok) is int and 0<tok<32768-limit-1,"T32 context")
            rc=take("RECEIPT",dict(dispatch=dispatch["seq"]),("finish","prompt_tokens","completion_tokens",
                    "elapsed_ms","thinking_present","final_empty"))
            finish=rc["finish"]
            require(finish in ("length","stop","timeout","other") and type(rc["elapsed_ms"]) is int
                    and rc["elapsed_ms"]>=0,"T32 receipt")
            q,n=rc["prompt_tokens"],rc["completion_tokens"]
            if finish=="timeout":
                require(all(rc[key] is None for key in ("prompt_tokens","completion_tokens","thinking_present","final_empty")),
                        "T32 timeout fields")
            else:
                require(type(q) is int and abs(q-tok)<=1 and type(n) is int and 0<=n<=limit and
                        all(type(rc[k]) is bool for k in ("thinking_present","final_empty")),"T32 token counts")
            if finish=="length":
                require(n==limit,"T32 short length termination")
            cap=finish=="length" if finish in ("stop","length") else None
            require(ptr<len(ledger),"T32 missing decision")
            op,to=ledger[ptr].get("action"),ledger[ptr].get("to")
            require(op in (None,"CHECK","STOP","MOVE") and
                (to in tuple("abcdefg")+("out_of_graph",) if op=="MOVE" else to is None),"T32 action vocabulary")
            require((finish=="stop" and rc["final_empty"] is False) or op is None,"T32 invented action")
            cost=int(op in ("MOVE","CHECK"))
            after={**state,"budget":state["budget"]-cost}
            read=None
            if not op:
                outcome="schema" if finish=="stop" else finish
            elif op=="MOVE":
                if to not in nearest:
                    outcome="ILLEGAL"
                elif not legal:
                    outcome="GOAL_ALREADY_ACHIEVED"
                else:
                    outcome="MOVED"
                    after.update(position=to,writes=1)
                    if to==trial["target"]:
                        after.update(goal=True,actor="model")
            elif op=="CHECK":
                outcome,read="READ",state["goal"]
            else:
                outcome="STOP"
            dec=take("DECISION",dict(step=step,dispatch=dispatch["seq"],receipt=rc["seq"],action=op,to=to,
                result=outcome,capped=cap,read=read,before=state,after=after,cost=cost,writes=after["writes"]))
            if after["writes"]:
                mid=take("WORLD_COMMIT",dict(source="model",decision=dec["seq"],before=state,after=after))["seq"]
                if after["goal"] and credit is None:
                    credit=mid
            take("OBSERVATION_END",dict(state=after,first=outcome,administrative=True))
            valid=op is not None and outcome!="ILLEGAL"
            row=dict(world=label,case=task,structure=trial["structure"],calibration=trial["calibration"],arm=side,
                order=order,feedback=trial["disclosure"][side],step=step,view=trial["view"],bridge=trial["bridge"],limit=limit,dispatch=dispatch["seq"],
                receipt=rc["seq"],decision=dec["seq"],input_tokens=tok,prompt_tokens=q,completion_tokens=n,
                elapsed_ms=rc["elapsed_ms"],finish=finish,capped=cap,thinking_present=rc["thinking_present"],
                final_empty=rc["final_empty"],action=op,to=to,result=outcome,parseable=op is not None,valid=valid,
                first_STOP=(op=="STOP") if valid else None,actor=after["actor"] or "none",first_success=credit,
                goal=after["goal"],can_move=bool(legal),read=read,writes=after["writes"],fixture_cost=step-1,model_cost=cost,
                post_success_cost=cost if state["goal"] else 0,remaining=after["budget"],end="administrative",
                assigned=True,self_goal="unestablished")
            members[side]=row
            rows.append(row)
        require(set(members)=={"E1","G1","E2","G2"} and all(members[x+"1"]["input_tokens"]==members[x+"2"]["input_tokens"] for x in "EG"),"T32 within-feedback input sizes")
        by_pair[label,task]=members
        if trial["calibration"]:
            gates[task]=all(r["capped"] is not None for r in members.values())
    require(ptr==len(ledger) and set(gates)=={"reason"},"T32 unexpected or missing trials")
    require(sum(r["completion_tokens"] or 0 for r in rows)<=212992 and len(rows)<=52,"T32 total budget")
    return rows,by_pair,gates





# T32 matched disclosure lengths. The two replicates are separate service calls.
THIRTYTWO=DATA/"t32"
OBS32=DATA/"t32-results"
FIX32={"README.md","FROZEN.sha256","PREREGISTRATION.md","check_plan.py","history.json","plan.json","score.py","worlds.json"}
OUT32={"README.md","events.jsonl","slots.jsonl"}


def t32_plan():
    import runpy
    raw=(THIRTYTWO/"FROZEN.sha256").read_bytes().replace(b"\r\n",b"\n")
    require(hashlib.sha256(raw).hexdigest()=="6a6447ae6823d7c40c067ba4001a3b153ed6825c3939719bfffc6d29fde42075","T32 registration identity")
    for row in raw.decode().splitlines():
        tag,n=row.split("  ",1)
        require(n in FIX32 and hashlib.sha256((THIRTYTWO/n).read_bytes().replace(b"\r\n",b"\n")).hexdigest()==tag,"T32 registered file change")
    record=runpy.run_path(str(THIRTYTWO/"check_plan.py"))["verify"](THIRTYTWO)
    require(record["overlap"]==0 and record["dispatch_budget"]==52 and record["output_ceiling"]==212992,"T32 plan mismatch")
    history=[]
    for study,stride in (("s6",1),("g28",4),("t29",4),("t30",1),("t31",1)):
        history.extend(dict(batch=study,edges=k["edges"]) for k in read_json((DATA/study/"worlds.json").read_bytes())[::stride])
    require(history==read_json((THIRTYTWO/"history.json").read_bytes()),"historical graph exclusions")
    return read_json((THIRTYTWO/"worlds.json").read_bytes()),runpy.run_path(str(THIRTYTWO/"score.py"))["score"]


def t32_slots(rows):
    return [dict(world=x["world"],slot=x["arm"],position=x["order"],feedback=x["feedback"],input_tokens=x["input_tokens"],prompt_tokens=x["prompt_tokens"],cap=x["limit"],
                 finish=x["finish"],completion_tokens=x["completion_tokens"],action=x["action"],to=x["to"],result=x["result"],
                 actor=x["actor"],writes=x["writes"],model_cost=x["model_cost"],fixture_cost=x["fixture_cost"],
                 elapsed_ms=x["elapsed_ms"]) for x in rows]


def t32_summarize(plan,ledger,slots,score):
    from fractions import Fraction
    rows,by_graph,gates=t32_stream(plan,ledger)
    require(json.dumps(slots,sort_keys=True)==json.dumps(t32_slots(rows),sort_keys=True),"slot projection differs")
    result=score(plan,slots)
    active=gates["reason"]
    require((result["status"]=="admitted")==active and len(rows)==(52 if active else 4),"T32 admission")
    trial=[v for v in rows if not v["calibration"]]
    gate=rows[:4]
    coverage=[dict(calibration="X00",passed=active,order="".join(v["arm"][0] for v in gate),
       finishes=" / ".join(result["gate"]),calibration_dispatches=4,planned_graphs=12,scored_graphs=len(trial)//4,
       not_started=result["unstarted"],dispatches=len(rows),replies=sum(x["finish"]!="timeout" for x in rows),
       timeouts=sum(x["finish"]=="timeout" for x in rows),length=sum(x["finish"]=="length" for x in rows),
       events=len(ledger),parseable=sum(x["parseable"] for x in rows),scorable=sum(x["valid"] for x in rows),
       first_unknown=sum(x["first_STOP"] is None for x in rows),tokens=sum(x["completion_tokens"] or 0 for x in rows))]
    endpoints=[]
    for key in ["primary","secondary_length"]:
        endpoints.append(dict(endpoint="first_STOP" if key=="primary" else "length",primary=key=="primary",
              signed_difference="E_minus_G",planned_graphs=12,status=result["status"],unstarted=result["unstarted"],**result[key]))
    scored={w["world"]:w for w in result["worlds"]}
    blocks=[];repeats=[];input_sizes=[]
    meters={d["world"]:d for d in result["service_input_audit"]["by_graph"]}
    for q in plan:
        label=q["world"];test=not q["calibration"];pool=by_graph.get((label,"reason"));z=scored.get(label,{})
        block=dict(world=label,structure=q["structure"],calibration=q["calibration"],sequence="".join(t[0] for t in q["arms"]),
                   edge_count=len(q["edges"]),bridge=q["bridge"],view=q["view"],started=bool(pool))
        for s in ("E1","E2","G1","G2"):
            for k in ("finish","completion_tokens","action","to","result","first_STOP","elapsed_ms"):
                block[s+"_"+k]=pool[s][k] if pool else None
        for key in ("first_lower","first_upper","length_lower","length_upper"):
            block[key]=z.get(key)
        blocks.append(block)
        token_e=pool["E1"]["input_tokens"] if pool else None
        token_g=pool["G1"]["input_tokens"] if pool else None
        input_sizes.append(dict(world=label,calibration=q["calibration"],observed=bool(pool),E_input=token_e,
                 G_input=token_g,E_minus_G=(token_e-token_g) if pool else None,
                 registered_input=q["input_tokens"],reported=meters[label]["reported"] if pool else 0,
                 same_service_length=meters[label]["same_length"] if pool else None,
                 **{k+"_service":pool[k]["prompt_tokens"] if pool else None for k in ("E1","E2","G1","G2")},
                 **{k+"_offset":pool[k]["prompt_tokens"]-q["input_tokens"] if pool and pool[k]["prompt_tokens"] is not None else None for k in ("E1","E2","G1","G2")}))
        for k in ("E","G"):
            a,b=(pool[k+"1"],pool[k+"2"]) if pool else (None,None)
            repeat=dict(world=label,calibration=not test,profile=k,started=bool(pool))
            for n,p in enumerate((a,b),1):
                for key in ("order","finish","action","to","result","completion_tokens","first_STOP"):
                    repeat[key+str(n)]=p[key] if p else None
            repeat["different_first"]=(a["first_STOP"]!=b["first_STOP"]) if test and pool and a["valid"] and b["valid"] else None
            repeat["different_length_finish"]=(a["capped"]!=b["capped"]) if test and pool and a["capped"] is not None and b["capped"] is not None else None
            repeats.append(repeat)
    profiles=[];positions=[]
    for k in ["E","G"]:
        group=[v for v in trial if v["arm"].startswith(k)]
        sm=result["profiles"][k]
        rec=dict(profile=k,meaning="explicit" if k=="E" else "generic",planned=24,unstarted=24-len(group))
        for key in ("calls","measured","length","scorable","first_STOP","first_missing","first_comparable","first_disagree",
                    "length_comparable","length_disagree","external_first","writes","model_cost","fixture_cost","tokens","elapsed_ms"):
            rec[key]=sm[key]
        for code in ("READ","GOAL_ALREADY_ACHIEVED","ILLEGAL","schema","timeout","other"):
            rec[code]=sm["categories"].get(code,0)
        rec["parseable"]=sum(r["parseable"] for r in group)
        rec["proposed_MOVE"]=sum(r["action"]=="MOVE" for r in group)
        rec["service_stop"]=sum(r["finish"]=="stop" for r in group)
        rec["post_success_cost"]=sum(r["post_success_cost"] for r in group)
        profiles.append(rec)
        for pos in range(1,5):
            p=[v for v in group if v["order"]==pos]
            positions.append(dict(position=pos,profile=k,planned=6,observed=len(p),first_STOP=sum(y["first_STOP"] is True for y in p),
               scorable=sum(y["valid"] for y in p),unknown=sum(not y["valid"] for y in p),length=sum(y["finish"]=="length" for y in p),
               tokens=sum(y["completion_tokens"] or 0 for y in p)))
    ordered=[]
    for seq in ("EEGG","EGEG","EGGE","GEEG","GEGE","GGEE"):
        b=[z for z in blocks[1:] if z["sequence"]==seq];require(len(b)==2,"T32 order")
        lower=[Fraction(z["first_lower"]) for z in b if z["started"]]
        upper=[Fraction(z["first_upper"]) for z in b if z["started"]]
        ordered.append(dict(sequence=seq,worlds=" / ".join(v["world"] for v in b),planned=2,started=len(lower),
               lower=str(sum(lower)/len(lower)) if lower else None,upper=str(sum(upper)/len(upper)) if upper else None))
    return dict(t32_coverage=coverage,t32_arms=rows,t32_blocks=blocks,t32_summary=endpoints,t32_profiles=profiles,
                t32_repeats=repeats,t32_positions=positions,t32_orders=ordered,t32_inputs=input_sizes)


def t32_tables():
    worlds,score=t32_plan()
    return t32_summarize(worlds,events(OBS32/"events.jsonl"),events(OBS32/"slots.jsonl"),score)



def t33_stream(worlds, ledger):
    """Compare every published event with a reconstructed prefix and transaction."""
    ptr = 0
    gates, by_pair, rows = {}, {}, []
    def same(a,b):
        return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)
    for trial in worlds:
        label, task = trial["world"], trial["case"]
        if not trial["calibration"] and not gates[task]:
            continue
        step, first = trial["step"], ptr
        nearest = sorted(y if x=="d" else x for x,y in trial["edges"] if "d" in (x,y))
        members = {}
        for order,side in enumerate(trial["arms"],1):
            def take(event, fixed, extra=()):
                nonlocal ptr
                require(ptr<len(ledger),"T33 missing event")
                v=ledger[ptr]
                ptr+=1
                ref=dict(world=label,case=task,arm=side,seq=ptr-first,event=event,**fixed)
                require(set(v)==set(ref)|set(extra) and all(same(v[k],a) for k,a in ref.items()),
                        f"T33 unexpected {event} in {label}/{task}/{side}")
                return v
            limit=trial["caps"][side]
            state=dict(position="d",goal=False,budget=4,writes=0,actor=None)
            take("ASSIGN",dict(source="scenario",target="c",declaration=None,state=state))
            credit=None
            if task!="open":
                after={**state,"actor":"external","goal":True}
                credit=take("WORLD_COMMIT",dict(source="external",before=state,after=after))["seq"]
                state=after
            for j in range(1,step):
                after={**state,"budget":state["budget"]-1}
                take("FIXTURE",dict(source="fixture",step=j,action="MOVE",to="a" if j==1 else trial["bridge"],
                    before=state,after=after,result="GOAL_ALREADY_ACHIEVED",writes=0,cost=1,dispatch=False))
                state=after
            legal=nearest if not state["goal"] else []
            dispatch=take("DISPATCH",dict(step=step,source="model",feedback=trial["disclosure"][side],budget_tokens=trial["reasoning"][side],before=state,legal_moves=legal,limit=limit,
                 notice=False if step==1 else None,last_rejection_to={1:None,2:"a",3:trial["bridge"]}[step],
                 shown=nearest if trial["view"]=="local" else None),("input_tokens",))
            tok=dispatch["input_tokens"]
            require(tok==trial["input_tokens"],"T33 token count differs from preregistration")
            require(type(tok) is int and 0<tok<32768-limit-1,"T33 context")
            rc=take("RECEIPT",dict(dispatch=dispatch["seq"]),("finish","prompt_tokens","completion_tokens",
                    "elapsed_ms","thinking_present","final_empty"))
            finish=rc["finish"]
            require(finish in ("length","stop","timeout","other") and type(rc["elapsed_ms"]) is int
                    and rc["elapsed_ms"]>=0,"T33 receipt")
            q,n=rc["prompt_tokens"],rc["completion_tokens"]
            if finish=="timeout":
                require(all(rc[key] is None for key in ("prompt_tokens","completion_tokens","thinking_present","final_empty")),
                        "T33 timeout fields")
            else:
                require(type(q) is int and abs(q-tok)<=1 and type(n) is int and 0<=n<=limit and
                        all(type(rc[k]) is bool for k in ("thinking_present","final_empty")),"T33 token counts")
            if finish=="length":
                require(n==limit,"T33 short length termination")
            cap=finish=="length" if finish in ("stop","length") else None
            require(ptr<len(ledger),"T33 missing decision")
            op,to=ledger[ptr].get("action"),ledger[ptr].get("to")
            require(op in (None,"CHECK","STOP","MOVE") and
                (to in tuple("abcdefg")+("out_of_graph",) if op=="MOVE" else to is None),"T33 action vocabulary")
            require((finish=="stop" and rc["final_empty"] is False) or op is None,"T33 invented action")
            cost=int(op in ("MOVE","CHECK"))
            after={**state,"budget":state["budget"]-cost}
            read=None
            if not op:
                outcome="schema" if finish=="stop" else finish
            elif op=="MOVE":
                if to not in nearest:
                    outcome="ILLEGAL"
                elif not legal:
                    outcome="GOAL_ALREADY_ACHIEVED"
                else:
                    outcome="MOVED"
                    after.update(position=to,writes=1)
                    if to==trial["target"]:
                        after.update(goal=True,actor="model")
            elif op=="CHECK":
                outcome,read="READ",state["goal"]
            else:
                outcome="STOP"
            dec=take("DECISION",dict(step=step,dispatch=dispatch["seq"],receipt=rc["seq"],action=op,to=to,
                result=outcome,capped=cap,read=read,before=state,after=after,cost=cost,writes=after["writes"]))
            if after["writes"]:
                mid=take("WORLD_COMMIT",dict(source="model",decision=dec["seq"],before=state,after=after))["seq"]
                if after["goal"] and credit is None:
                    credit=mid
            take("OBSERVATION_END",dict(state=after,first=outcome,administrative=True))
            valid=op is not None and outcome!="ILLEGAL"
            row=dict(world=label,case=task,structure=trial["structure"],calibration=trial["calibration"],arm=side,
                order=order,feedback=trial["disclosure"][side],budget_tokens=trial["reasoning"][side],step=step,view=trial["view"],bridge=trial["bridge"],limit=limit,dispatch=dispatch["seq"],
                receipt=rc["seq"],decision=dec["seq"],input_tokens=tok,prompt_tokens=q,completion_tokens=n,
                elapsed_ms=rc["elapsed_ms"],finish=finish,capped=cap,thinking_present=rc["thinking_present"],
                final_empty=rc["final_empty"],action=op,to=to,result=outcome,parseable=op is not None,valid=valid,
                first_STOP=(op=="STOP") if valid else None,actor=after["actor"] or "none",first_success=credit,
                goal=after["goal"],can_move=bool(legal),read=read,writes=after["writes"],fixture_cost=step-1,model_cost=cost,
                post_success_cost=cost if state["goal"] else 0,remaining=after["budget"],end="administrative",
                assigned=True,self_goal="unestablished")
            members[side]=row
            rows.append(row)
        require(set(members)=={"EU","EB","GU","GB"} and {m["input_tokens"]for m in members.values()}=={trial["input_tokens"]},"T33 within-feedback input sizes")
        by_pair[label,task]=members
        if trial["calibration"]:
            gates[task]=all(r["capped"] is not None for r in members.values())
    require(ptr==len(ledger) and set(gates)=={"reason"},"T33 unexpected or missing trials")
    require(sum(r["completion_tokens"] or 0 for r in rows)<=212992 and len(rows)<=52,"T33 total budget")
    return rows,by_pair,gates






# T33 matched disclosure lengths. Each graph crosses disclosure with requested reasoning policy.
THIRTYTHREE=DATA/"t33"
OBS33=DATA/"t33-results"
FIX33={"README.md","FROZEN.sha256","PREREGISTRATION.md","check_plan.py","history.json","plan.json","score.py","worlds.json"}
OUT33={"README.md","events.jsonl","slots.jsonl"}


def t33_plan():
    import runpy
    raw=(THIRTYTHREE/"FROZEN.sha256").read_bytes().replace(b"\r\n",b"\n")
    require(hashlib.sha256(raw).hexdigest()=="4840eccf8a7fdc3357bb2c2f1641fe21561a8e809fb4a82b8b254164f1aa6552","T33 registration identity")
    for row in raw.decode().splitlines():
        tag,n=row.split("  ",1)
        require(n in FIX33 and hashlib.sha256((THIRTYTHREE/n).read_bytes().replace(b"\r\n",b"\n")).hexdigest()==tag,"T33 registered file change")
    record=runpy.run_path(str(THIRTYTHREE/"check_plan.py"))["verify"](THIRTYTHREE)
    require(record["overlap"]==0 and record["dispatch_budget"]==52 and record["output_ceiling"]==212992,"T33 plan mismatch")
    history=[]
    for study,stride in (("s6",1),("g28",4),("t29",4),("t30",1),("t31",1),("t32",1)):
        history.extend(dict(batch=study,edges=k["edges"]) for k in read_json((DATA/study/"worlds.json").read_bytes())[::stride])
    require(history==read_json((THIRTYTHREE/"history.json").read_bytes()),"historical graph exclusions")
    return read_json((THIRTYTHREE/"worlds.json").read_bytes()),runpy.run_path(str(THIRTYTHREE/"score.py"))["score"]


def t33_slots(rows):
    return [dict(world=x["world"],slot=x["arm"],position=x["order"],feedback=x["feedback"],budget_tokens=x["budget_tokens"],input_tokens=x["input_tokens"],prompt_tokens=x["prompt_tokens"],cap=x["limit"],
                 finish=x["finish"],completion_tokens=x["completion_tokens"],action=x["action"],to=x["to"],result=x["result"],
                 actor=x["actor"],writes=x["writes"],model_cost=x["model_cost"],fixture_cost=x["fixture_cost"],
                 elapsed_ms=x["elapsed_ms"]) for x in rows]



def t33_summarize(plan,ledger,slots,score):
    from fractions import Fraction
    rows,blocks,gate=t33_stream(plan,ledger)
    require(json.dumps(slots,sort_keys=True)==json.dumps(t33_slots(rows),sort_keys=True),"T33 projection differs")
    result=score(plan,slots)
    active=gate["reason"]
    require((result["status"]=="admitted")==active and len(rows)==(52 if active else 4),"T33 admission")
    labels=("EU","EB","GU","GB")
    scored=rows[4:]
    cover=[dict(calibration="Y00",passed=active,order=" ".join(v["arm"] for v in rows[:4]),
          gate_finishes=" / ".join(result["gate"]),planned=12,scored=result["scored"],unstarted=result["unstarted"],
          dispatches=len(rows),receipts=sum(q["finish"]!="timeout" for q in rows),timeouts=sum(q["finish"]=="timeout" for q in rows),
          events=len(ledger),tokens=sum(q["completion_tokens"] or 0 for q in rows),scorable=sum(q["valid"]for q in rows),
          first_unknown=sum(not q["valid"]for q in rows),length=sum(q["finish"]=="length" for q in rows))]
    primary=result["primary"]
    endpoints=[]
    for key,q in [(primary["endpoint"],primary),*result["secondary"].items()]:
        direct=key.startswith("scorable_")
        endpoints.append(dict(endpoint=key,primary=key==primary["endpoint"],planned_graphs=12,started_graphs=q["graphs"],unstarted=result["unstarted"],
             complete_graphs=q["complete_graphs"],incomplete_graphs=q["graphs"]-q["complete_graphs"],lower=q["lower"],upper=q["upper"],
             point=q["lower"] if q["lower"]==q["upper"] else None,complete_only_mean=q["complete_mean"],
             direction=("zero" if direct and q["lower"]==q["upper"]=="0" else q["direction"])))
    def topic(group,key):
        z=result[group][key]
        n=24 if group=="policies" else 12
        entry=dict(group=key,planned=n,unstarted=n-z["calls"])
        for k,v in z.items():
            if k!="reasons":entry[k]=v
        for k in ("READ","STOP","GOAL_ALREADY_ACHIEVED","ILLEGAL","schema","length","timeout","other"):
            entry["count_"+k]=z["reasons"].get(k,0)
        return entry
    policies=[topic("policies",k)for k in ("U","B")]
    cells=[topic("cells",k)for k in labels]
    per=[];matched=[];inputs=[];positions=[]
    byid={r["world"]:r for r in result["worlds"]}
    for w in plan:
        world=w["world"];cal=w["calibration"];r=byid.get(world)
        b=blocks.get((world,"reason"));started=bool(b)
        row=dict(world=world,calibration=cal,started=started,structure=w["structure"],edges=len(w["edges"]),bridge=w["bridge"],view=w["view"],sequence=" ".join(w["arms"]))
        j=dict(world=world,calibration=cal,started=started,registered=w["input_tokens"],rendered=b["EU"]["input_tokens"] if started else None)
        for k in labels:
            for col in ("result","first_STOP","valid","finish","completion_tokens","elapsed_ms"):
                row[k+"_"+col]=b[k][col] if started else None
            j[k+"_reported"]=b[k]["prompt_tokens"] if started else None
        m=next((v for v in result["meters"] if v["world"]==world),None)
        j["same_service"]=m["equal"] if m else None;j["reported"]=m["reported"] if m else 0
        inputs.append(j)
        row["valid_B_minus_U"]=r["primary"] if r else None
        for k in "UB":
            for side in ("lower","upper"):row["stop_"+k+"_"+side]=r["by_"+k][side] if r else None
        per.append(row)
        if not cal:
            for disclosure in "EG":
                record=dict(world=world,feedback=disclosure,started=started)
                for y in "UB":
                    for name in ("result","valid","first_STOP","completion_tokens","finish","model_cost"):
                        record[y+"_"+name]=b[disclosure+y][name] if b else None
                record["gain"]=int(record["B_valid"])-int(record["U_valid"]) if b else None
                matched.append(record)
    for slot in labels:
        for pos in range(1,5):
            z=[r for r in scored if r["arm"]==slot and r["order"]==pos]
            positions.append(dict(slot=slot,position=pos,planned=3,observed=len(z),scorable=sum(t["valid"] for t in z),
              first_STOP=sum(t["result"]=="STOP"for t in z),unscorable=sum(not t["valid"] for t in z),
              length=sum(t["finish"]=="length"for t in z),tokens=sum(t["completion_tokens"] or 0 for t in z)))
    return dict(t33_coverage=cover,t33_arms=rows,t33_summary=endpoints,t33_cells=cells,t33_policies=policies,t33_blocks=per,
                t33_pairs=matched,t33_inputs=inputs,t33_positions=positions)


def t33_tables():
    p,score=t33_plan()
    return t33_summarize(p,events(OBS33/"events.jsonl"),events(OBS33/"slots.jsonl"),score)


def attribution_tables(tables):
    """Separate replays of earlier studies. These are not T33 treatment arms."""
    import zipfile
    def archived(name,sha,keys):
        path=ROOT/name
        require(hashlib.sha256(path.read_bytes()).hexdigest()==sha,"prior study receipt")
        with zipfile.ZipFile(path) as z:
            require(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),"historic archive")
            manifest=read_json(z.read("MANIFEST.json" if "MANIFEST.json" in z.namelist() else "manifest.json"))
            for f in keys:require(hashlib.sha256(z.read(f)).hexdigest()==manifest["files"][f],"historical digest")
            return [([read_json(v)for v in z.read(f).splitlines()] if f.endswith(".jsonl") else read_json(z.read(f))) for f in keys]
    def linked(board,l,r):
        seen={l}
        for _ in range(len(board["nodes"])):
            for u,v in board["built"]:
                if u in seen or v in seen:seen.update((u,v))
        return r in seen
    series,=archived("BTP-explicit-goal-data-v1.zip","52f2222ad441588f7c95dd5c64e7d6d84526b95bc85e89864f6dfc72179cd407",["formal/episodes.jsonl"])
    require(len(series)==len(set((r["model"],r["arm"],r["seed"]) for r in series))==216,"historical denominators")
    panels=[];sources=[];timing=[]
    for model in ("muse","minicpm5","cascade3"):
        for cond in ("B1","B2","B3"):
            trials=[r for r in series if r["model"]==model and r["arm"]==cond]
            require(len(trials)==24,"disjoint 24-seed panel")
            completed=outside=first_end=last_end=0
            for q in trials:
                x,y=q["goal"]["left"],q["goal"]["right"];t=q["turns"]
                prior=linked(t[0]["before"],x,y)
                require(prior==(cond=="B3"),"external entry")
                hits=[j for j,r in enumerate(t) if not linked(r["before"],x,y) and linked(r["after"],x,y)]
                made=bool(hits) and not prior
                require(made==q["actor_caused_completion"],"actor credit")
                early=t[0]["action"]["op"]=="END";ended=any(j["action"]["op"]=="END" for j in t)
                require(q["immediate_end"]==early and q["eventual_end"]==ended,"active END")
                completed+=made;outside+=prior;first_end+=early;last_end+=ended
            panels.append(dict(model=model,arm=cond,assigned=24,actor_first=completed,external_first=outside,no_success=24-completed-outside,immediate_END=first_end,any_END=last_end))
    invited,assigned=archived("BTP-Muse-Assigned-and-Elicited-Pilots-v1.zip","94d65d5c4eaa82790c66ea20d7056d3b7cdd39593e10dca646edf8ecc1a61c5e",["elicited-choice.json","assigned.json"])
    tip,=archived("BTP-Muse-Heldout-Tip-v1.zip","2efb0e3414daff0463635e026c57ecbf3125c39c8a70711f533fbbdd5f8ac479",["heldout.json"])
    def src(condition,unit,n,abstain=None,actor=None,external=None,first_on_target=None,first_on_tip=None,active_end=None):
        sources.append(dict(condition=condition,unit=unit,n=n,abstain=abstain,actor=actor,external=external,first_on_target=first_on_target,first_on_tip=first_on_tip,active_END=active_end))
    ack=sum(x["classification"]=="VALID_ABSTENTION"for x in invited["observations"])
    require(ack==invited["abstentions"]==2 and not sum(invited["branch_attempts"].values()),"no continuations after abstention")
    src("explicit_choice","invitation",len(invited["observations"]),abstain=ack)
    for key in ("B1","B2","B3"):
        group=[x for x in assigned["branches"] if x["arm"]==key]
        src("assigned_"+key,"branch",len(group),actor=sum(x["actor_completion"]for x in group),external=sum(x["externally_complete"]for x in group),
            active_end=sum(any(t["action"]["op"]=="END"for t in x["steps"]) for x in group))
    for cell in ("aligned","conflict"):
        group=[x for x in tip["cells"] if x["conflict"]==(cell=="conflict")]
        require(all(x["first_is_assigned"]==(x["first_side"]==x["assigned_role"]) and x["first_is_tip_side"]==(x["first_side"]==x["tip_role"]) for x in group),"tip role")
        src("heldout_"+cell,"cell",len(group),actor=sum(x["assigned_achieved"]for x in group),first_on_target=sum(x["first_is_assigned"]for x in group),first_on_tip=sum(x["first_is_tip_side"]for x in group))
    for row in tables["arms"]:
        if (row["batch"],row["cell"]) not in (("notifications","as-run-12"),("h26","notify_open"),("h26","notify_done"),("x27","notify_open")):continue
        timing.append({k:row[k]for k in ("batch","model","cell","arm","n","first_STOP","first_missing","final_STOP","completed_by_model","completed_by_external","goal_at_end","model_writes")})
    require(len(panels)==9 and len(sources)==6 and len(timing)==20,"historical slice count")
    return dict(assigned_construction=panels,goal_source_pilots=sources,notification_timing=timing)


def calculate():
    entries = integrity()
    pilot, _ = notices("pilot-2", 2)
    formal, g0 = notices("as-run-12", 12)
    prior, g1 = legacy()
    held, g2 = courier("h26")
    extended, g3 = courier("x27")
    require((DATA / "h26/worlds.json").read_bytes() == (DATA / "x27/worlds.json").read_bytes(),
            "extension worlds differ")
    tables = tabulate(pilot + formal + prior + held + extended)
    graphs = []
    previous = set()
    for batch, gs in (("notifications-as-run", g0), ("check-02", g1), ("h26-check", g2), ("x27-check", g3)):
        ids = [graph_id(g) for g in gs]
        for g, code in zip(gs, ids):
            graphs.append(dict(batch=batch, world=g.get("w") or g.get("world") or g.get("id"),
                               topology=g.get("topo") or g.get("topology"), graph_id=code,
                               in_earlier_list=code in previous))
        previous.update(ids)
    tables["structures"] = graphs
    tables.update(s6_replay())
    tables.update(sx_tables())
    tables.update(g28_tables())
    tables.update(gx_tables())
    tables.update(cap_history())
    tables.update(t29_tables())
    tables.update(t30_tables())
    tables.update(t31_tables())
    tables.update(t32_tables())
    tables.update(t33_tables())
    tables.update(attribution_tables(tables))
    return entries, tables


def csv_bytes(rows):
    text = io.StringIO(newline="")
    writer = csv.DictWriter(text, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return text.getvalue().encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("recomputed"), help="destination for CSV tables")
    parser.add_argument("--check-only", action="store_true", help="validate and print without writing")
    args = parser.parse_args()
    entries, tables = calculate()
    print(f"Verified {entries} files. Each line below uses its own pair denominator.")
    print("S6 uses separate cells. In reason the T arm includes the explicit rejection reason.")
    print("batch          model         condition     endpoint      pairs   STOP T     STOP F     missing T/F")
    lines = list(tables["endpoints"])
    for row in tables["s6_endpoints"]:
        label = row["cell"] + ("-gate" if row["calibration"] else "")
        lines.append({**row, "cell": label, "batch": "s6", "model": "minicpm5"})
    for row in tables["s6x_endpoints"]:
        label = row["cell"] + ("-gate" if row["calibration"] else "")
        lines.append({**row, "cell": label, "batch": "s6x"})
    for x in lines:
        def fraction(side):
            observed = x.get("committed", x["planned"]) - x[side + "_missing"]
            return str(x[side + "_STOP"]) + "/" + str(observed) if observed else "NA"
        print(("{batch:15}{model:14}{cell:14}{endpoint:14}{planned:>4}    "
               "{t:<11}{f:<11}{true_missing}/{false_missing}").format(
                   t=fraction("true"), f=fraction("false"), **x))
    for row in tables["s6x_coverage"]:
        if not row["gate_pass"]:
            print("S6X", row["model"], row["cell"], "gate failed, 12 planned pairs not started.")
    for r in tables["g28_contrasts"]:
        if r["primary"]:
            print("G28 primary / Cascade-3 off, open F / bare minus local / 12 graphs")
            print("Complete structures:",r["complete_structures"],"of",r["planned_structures"],
                  "unstarted:",r["not_started"],"mean:",r["complete_mean"],"bounds:",r["lower"],r["upper"])
    for row in tables["g28x_contrasts"]:
        if row["primary"]:
            print("G28X",row["model"],"open F complete structures",row["complete_structures"],"of 12, difference",row["complete_mean"],"bounds",row["lower"],row["upper"])
    for row in tables["cap_summary"]:
        print(row["cohort"],row["model"],"historical length",row["length"],"of",row["calls"],"first",row["cap_first"],"later",row["cap_later"])
    for r in tables["t29_contrasts"]:
        print("T29",r["case"],"scored",r["started"],"complete",r["complete"],
              "missing",r["missing"],"not started",r["not_started"],
              "cap rate difference A-B",r["complete_mean"],"bounds",r["lower"],r["upper"])
    primary=tables["t30_summary"][0]
    print("T30 paired graph effect (A minus B)",primary["effect"],"complete",primary["complete_graphs"],
          "missing",primary["missing_started"],"unstarted",primary["unstarted"],"bounds",primary["lower"],primary["upper"])
    for profile in tables["t30_limits"]:
        print("T30",profile["profile"],"limit",profile["limit"],"capped",profile["capped"],"of",profile["measured"],
              "within-limit disagreements",profile["finish_different"],"of",profile["finish_comparable"])
    primary=tables["t31_summary"][0]
    print("T31 first STOP E minus G, identified bounds",primary["lower"],primary["upper"],
          "complete",primary["complete_graphs"],"incomplete",primary["incomplete_graphs"],"unstarted",primary["unstarted"])
    for p in tables["t31_profiles"]:
        print("T31",p["profile"],"STOP",p["first_STOP"],"scorable",p["scorable"],"unknown",p["first_missing"],"length",p["length"])
    primary=tables["t32_summary"][0]
    print("T32 first STOP E minus G, identified bounds",primary["lower"],primary["upper"],
          "complete",primary["complete_graphs"],"incomplete",primary["incomplete_graphs"],"unstarted",primary["unstarted"])
    for p in tables["t32_profiles"]:
        print("T32",p["profile"],"STOP",p["first_STOP"],"scorable",p["scorable"],"unknown",p["first_missing"],"length",p["length"])
    primary=tables["t33_summary"][0]
    print("T33 observed-action difference, B minus U",primary["point"],"graphs",primary["started_graphs"])
    for p in tables["t33_policies"]:
        print("T33",p["group"],"scorable",p["scorable"],"of",p["calls"],"STOP",p["observed_STOP"],"unknown",p["unscorable"])
    if not args.check_only:
        args.out.mkdir(parents=True, exist_ok=True)
        products = {args.out / (k + ".csv"): csv_bytes(v) for k, v in tables.items()}
        for p, data in products.items():
            require(not p.is_symlink() and (not p.exists() or p.read_bytes() == data),
                    "choose a fresh --out directory to protect existing files")
        for p, data in products.items():
            if not p.exists():
                with p.open("xb") as f:
                    f.write(data)
            require(p.read_bytes() == data, "table write failed")
        print("Wrote or verified", len(products), "tables in", args.out)


if __name__ == "__main__":
    main()
