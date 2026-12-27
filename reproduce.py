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
    }
    for batch in ("check-02", "h26", "x27"):
        for name in ("events.jsonl", "worlds.json"):
            expected.add(DATA / batch / name)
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
    print("batch          model         condition     endpoint      pairs   STOP T     STOP F     missing T/F")
    for x in tables["endpoints"]:
        def fraction(side):
            return str(x[side + "_STOP"]) + "/" + str(x["planned"] - x[side + "_missing"])
        print(("{batch:15}{model:14}{cell:14}{endpoint:14}{planned:>4}    "
               "{t:<11}{f:<11}{true_missing}/{false_missing}").format(
                   t=fraction("true"), f=fraction("false"), **x))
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
