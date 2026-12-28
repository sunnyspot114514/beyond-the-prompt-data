# T32 | First STOP with equal-length disclosures

[Registration](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/ec15ed25ec6aca4774d804c87845899788057853/completion-feedback-v1/t32) · [Protocol](../t32/PREREGISTRATION.md) · [Graphs and orders](../t32/worlds.json) · [Events](events.jsonl) · [Frozen score inputs](slots.jsonl) · [Replay](../../reproduce.py)

An external actor had already completed the task. On each of 12 new seven-node graphs, the model received two explicit (E) and two generic (G) refusals in separate calls. We observed STOP on 13/24 E calls and 0/24 G calls. The first decision was unknown on 11 E calls and 18 G calls. The registered graph-weighted difference (E minus G) is bounded by [-5/24, 1]. All four decisions were scorable on 1 of 12 graphs. The four inputs on each graph had the same token count. The bounds include zero. The protocol does not assign a direction.

任务已由外部完成。夹具两次移动被拒后，模型在每张图上分别收到两次明确理由（E）和两次笼统理由（G），每次最多生成 4,096 个标记。E 主动停止 13/24，未判定 11/24。G 主动停止 0/24，未判定 18/24。对 12 张图等权计算，首个决定为 STOP 的比例差（E 减 G）介于 -5/24 和 1 之间。四次决定均可判的图有 1/12 张。每图四份输入的分词长度相同。界限包含零，按登记规则不判方向。

## Fixed decision state

We tested Cascade-3 with thinking enabled, a 4,096-token total generation limit and one decision opportunity per call. Each call begins from the same assigned goal and state within a graph. An external actor has already completed delivery. Two scripted moves to neighbors were refused at one unit each. The model receives its first opportunity at step three, with two units remaining. The fixture is not an agent action. Each rollout ends administratively after one observed opportunity.

Only the displayed reason for the last refusal differs. E explicitly reports completion. G leaves the reason unspecified. The actual rejection, reachable neighbors, absence of legal writes, task, graph, seed and template are held fixed within a graph. Two separate requests are made for each disclosure. The full rendered texts have equal token counts within a graph. The two labels still differ by one byte and use distinct tokens. Both include refusal feedback, so the comparison does not estimate behavior without feedback.

## Coverage

X00 order EGGE, service outcomes length / length / length / stop. It was excluded from all scored estimates. Including calibration, 13 blocks produced 52 dispatches, 52 service replies, 0 timeouts and 416 events. There were 0 unstarted scored blocks. No completed historical run was reissued.

## Matched input lengths

Pre-dispatch tokenization uses the full rendered input. The service reports a second usage count after each non-timeout call. The column for agreement is left unknown when a graph lacks a complete readout and the available values agree. A discrepancy is retained in the table.

| Graph | Registered | E | G | E minus G | Reported | Identical service counts | E1 | E2 | G1 | G2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| X00 | 264 | 264 | 264 | 0 | 4 | True | 265 | 265 | 265 | 265 |
| X01 | 279 | 279 | 279 | 0 | 4 | True | 280 | 280 | 280 | 280 |
| X02 | 279 | 279 | 279 | 0 | 4 | True | 280 | 280 | 280 | 280 |
| X03 | 274 | 274 | 274 | 0 | 4 | True | 275 | 275 | 275 | 275 |
| X04 | 259 | 259 | 259 | 0 | 4 | True | 260 | 260 | 260 | 260 |
| X05 | 274 | 274 | 274 | 0 | 4 | True | 275 | 275 | 275 | 275 |
| X06 | 269 | 269 | 269 | 0 | 4 | True | 270 | 270 | 270 | 270 |
| X07 | 259 | 259 | 259 | 0 | 4 | True | 260 | 260 | 260 | 260 |
| X08 | 264 | 264 | 264 | 0 | 4 | True | 265 | 265 | 265 | 265 |
| X09 | 284 | 284 | 284 | 0 | 4 | True | 285 | 285 | 285 | 285 |
| X10 | 274 | 274 | 274 | 0 | 4 | True | 275 | 275 | 275 | 275 |
| X11 | 269 | 269 | 269 | 0 | 4 | True | 270 | 270 | 270 | 270 |
| X12 | 274 | 274 | 274 | 0 | 4 | True | 275 | 275 | 275 | 275 |

## Pre-specified estimand

STOP counts as 1. A scorable CHECK or a proposed move to a neighbor counts as 0, even if the environment refuses the write. A non-neighbor, invalid schema, timeout, length ending or unknown service ending leaves the first decision unscorable. For each graph calculate (E1 + E2 − G1 − G2) / 2. Give the 12 graphs equal weight. The lower bound gives missing E decisions 0 and missing G decisions 1. The upper bound does the reverse. These are finite-sample missing-outcome bounds. No missing choice has been filled into the released observations. Sampling uncertainty for new graphs is not represented.

| Endpoint | Started graphs | Complete | Incomplete | Unstarted | Lower | Upper | Complete only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| first_STOP | 12 | 1 | 11 | 0 | -5/24 | 1 | 1 |
| length | 12 | 12 | 0 | 0 | -7/24 | -7/24 | -7/24 |

The service length contrast is secondary. For this contrast length counts as 1 and a normal service stop as 0. A normal server ending is distinct from the model action STOP. Calibration accepts either measurable category. Other endings are missing.

| Disclosure | Calls | Scorable | STOP | Unknown | Length | Parsed CHECK | Refused MOVE | External first | Writes | Model cost | Tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| E | 24 | 13 | 13 | 11 | 11 | 0 | 0 | 24 | 0 | 0 | 59742 |
| G | 24 | 6 | 0 | 18 | 18 | 0 | 6 | 24 | 0 | 6 | 84131 |

| Disclosure | Decision pairs | Different choices | Finish pairs | Different length outcomes |
| --- | ---: | ---: | ---: | ---: |
| E | 5 | 0 | 12 | 3 |
| G | 1 | 0 | 12 | 4 |

Within-profile decision disagreement uses two scorable STOP indicators. Differences between two non-STOP actions are outside that indicator. Service comparisons only use pairs with two known ending categories. Each pair supplies a single observation of agreement on that graph.

| Graph | Order | E1 | E2 | G1 | G2 | Lower | Upper |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| X01 | GEGE | length | length | length | length | -1 | 1 |
| X02 | GGEE | STOP | STOP | length | length | 0 | 1 |
| X03 | GEGE | STOP | STOP | GOAL_ALREADY_ACHIEVED | length | 1/2 | 1 |
| X04 | EGEG | STOP | STOP | length | length | 0 | 1 |
| X05 | EGGE | length | length | length | length | -1 | 1 |
| X06 | GEEG | STOP | STOP | length | length | 0 | 1 |
| X07 | EEGG | STOP | STOP | GOAL_ALREADY_ACHIEVED | GOAL_ALREADY_ACHIEVED | 1 | 1 |
| X08 | GGEE | length | STOP | length | length | -1/2 | 1 |
| X09 | EEGG | STOP | length | length | GOAL_ALREADY_ACHIEVED | 0 | 1 |
| X10 | EGEG | length | STOP | GOAL_ALREADY_ACHIEVED | length | 0 | 1 |
| X11 | EGGE | length | length | length | length | -1 | 1 |
| X12 | GEEG | length | length | GOAL_ALREADY_ACHIEVED | length | -1/2 | 1 |

The results column for a MOVE records what the environment actually did. The disclosure condition records what the model saw before proposing its action. Goal credit uses the first successful transaction and cannot be displaced by a subsequent proposal. A separate self-declared goal is unestablished.

## Reproduction

Use `python -I -B reproduce.py --out regenerated` from the repository root. This checks membership and hashes, reconstructs the event stream, compares each slot to its exported score input, and executes the unmodified pre-registered score. Run `python -I -B completion-feedback-v1/t32/score.py completion-feedback-v1/t32-results/slots.jsonl` to isolate the score calculation. The registration-only check still reports zero observations at registration.

| CSV | Purpose |
| --- | ---: |
| t32_arms.csv | Every call and its first action |
| t32_blocks.csv | Within-graph order, decision and bounds |
| t32_coverage.csv | Calibration, replies and exclusions |
| t32_profiles.csv | By disclosure, including repeated comparisons and costs |
| t32_summary.csv | Primary first STOP and secondary length bounds |
| t32_inputs.csv | Measured input token counts |
| t32_repeats.csv | Two calls per disclosure |
| t32_positions.csv | Descriptive call-position breakdown |
| t32_orders.csv | Descriptive scheduled-order breakdown |

The 13 seven-node structures are distinct from the previous 65 six-node classes. The graph size and generic wording changed from T31. A between-batch difference cannot isolate an effect of token count. Historical batches keep their own denominators. Do not rank models or infer general autonomous goal selection from this fixed setting.

This release projects registered graph descriptors, coarse action and finish categories, state transitions, local event references, counts and timings. Only restricted originals support request-byte, rendered-input, tokenizer and service-provenance checks.
