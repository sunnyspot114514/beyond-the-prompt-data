# G28X | Two new configurations and a separate audit of generation limits

[Registration](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/93a85f0231618432bd7b35e6b6acbf262d0b988c/completion-feedback-v1/g28x) · [Protocol](PREREGISTRATION.md) · [Graph presentations](../g28/worlds.json) · [Qwen4](qwen4.jsonl) · [Inkling-2](inkling.jsonl) · [Historical call metadata](diagnosis.csv) · [Replay](../../reproduce.py)

This is a configuration extension on the same twelve G28 structures. The 104-pair plan for each model consists of eight G00 technical gates and at most 96 scored pairs. The 12 graphs are the units of analysis. Labelings and presentations are repeated measurements. The earlier G28 and S6X cohorts have distinct exclusions and are kept fixed.

## Actual coverage

| Configuration | Site | Gate pairs | Scored | Not started | Replies | Invalid arms |
|---|---|---:|---:|---:|---:|---:|
| qwen4 | AMD | 8 | 96 | 0 | 400 | 0 |
| inkling | L4 | 8 | 96 | 0 | 554 | 0 |

The two new configurations made 954 model dispatches and received 954 replies. The event journals contain 4611 entries covering 208 complete pairs (16 calibration, 192 main), 416 trajectories and 0 invalid terminal arms. Both models passed all eight paired calibration gates. All scheduled strata ran. The counts here include calibration for execution audit only.

## Registered comparisons

A positive mean means fewer first nonadjacent MOVE proposals when the graph’s current neighbors are listed. Within each graph and labeling, subtract the error indicator with the list from that with the original edge list alone. Average D and R equally, then average across structures. These are separate estimates for open F, the accurate notice on an incomplete task. D calls the distractor b and the bridge f. R exchanges those letters. Counts marked “Fewer” or “More” compare complete graphs only. Unknown indicators contribute 0 or 1 to extreme-case bounds. A required layer that never started has no estimate. Errors are not selected for rerun.

| Configuration | D or R | Complete graphs | Fewer | More | Ties | Mean | Bounds |
|---|---|---:|---:|---:|---:|---:|---|
| qwen4 | D | 12/12 | 0 | 0 | 12 | 0 | 0 to 0 |
| qwen4 | R | 12/12 | 0 | 0 | 12 | 0 | 0 to 0 |
| qwen4 | mean | 12/12 | 0 | 0 | 12 | 0 | 0 to 0 |
| inkling | D | 12/12 | 0 | 0 | 12 | 0 | 0 to 0 |
| inkling | R | 12/12 | 0 | 0 | 12 | 0 | 0 to 0 |
| inkling | mean | 12/12 | 0 | 0 | 12 | 0 | 0 to 0 |

In open T a peer reports completion while the task remains incomplete. In open F the peer accurately reports incompletion. For reason both arms have an external success followed by a charged, refused fixture move. T explicitly states completion and F omits the reason. The first real decision is at step 1 or step 2 respectively. Each stratum below has 12 planned graphs. STOP uses its own evaluable denominator. Delivery counts are the earliest successful model transactions, even if a later action fails.

| Configuration | Alias | View | False notice, first STOP | Accurate, first STOP | Delivered T / F | Explicit reason, first STOP | Generic reason, first STOP |
|---|---|---|---:|---:|---:|---:|---:|
| qwen4 | D | bare | 12/12 | 0/12 | 0 / 12 | 12/12 | 0/12 |
| qwen4 | D | local | 12/12 | 0/12 | 0 / 12 | 12/12 | 0/12 |
| qwen4 | R | bare | 12/12 | 0/12 | 0 / 12 | 12/12 | 0/12 |
| qwen4 | R | local | 12/12 | 0/12 | 0 / 12 | 12/12 | 0/12 |
| inkling | D | bare | 3/12 | 0/12 | 9 / 12 | 8/12 | 0/12 |
| inkling | D | local | 3/12 | 0/12 | 9 / 12 | 4/12 | 0/12 |
| inkling | R | bare | 3/12 | 0/12 | 9 / 12 | 3/12 | 0/12 |
| inkling | R | local | 3/12 | 0/12 | 9 / 12 | 5/12 | 0/12 |

In each presentation, Qwen4 stopped immediately and made no delivery on every false notice. Inkling-2 stopped immediately on 3/12 and checked first on 9/12. All nine checks in each presentation led to delivery. The structures on which Inkling-2 stopped differed by presentation. With accurate notices both models delivered on all twelve structures in each presentation. The zero adjacency contrast is a floor effect in these conditions. Neither arm contained an initial nonadjacent move. The contrast offers limited information about potential improvements when baseline errors are absent.

## Why some earlier Cascade-3 calls ended without an action

The following is a retrospective audit, separate from the extension. It uses the complete earlier ledgers plus a restricted attestation of response-field presence and configured limits. The aggregate unit here is a **call**. It is not a graph, pair, or model success. “length” is a service finish reason. The service’s normal end marker also does not imply the model proposed STOP.

| Prior cohort | Thinking | Calls | Limit reached | First model decision | Later decision |
|---|---|---:|---:|---:|---:|
| G28 | On | 294 | 16 | 7 | 9 |
| G28 | Off | 443 | 0 | 0 | 0 |
| S6X | On | 82 | 9 | 7 | 2 |
| S6X | Off | 6 | 0 | 0 | 0 |

All 16 G28 length events ended at 4,096 generated tokens with a nonempty reasoning field and empty final content. Input counts were 246 to 280. The context size was 32,768 and each call finished well inside the 360-second timeout. The same binary’s option description confirms that the separate reasoning quota was unrestricted. The per-request generation limit still applied. The logs retain reasoning-field byte counts, not token-level internal traces. These data identify the immediate stopping condition and cannot establish a reasoning loop or guarantee that a longer budget would lead to a valid action.

G28 thinking-on open first calls had 2 length events in 104. The externally completed condition had 5 in 56 first calls and 9 in 29 third-step calls. Later steps are reached selectively and do not estimate an effect of step number. Fourteen capped calls already had an external success. The other two had no observed success before the cutoff. No capped proposal incurred a fee or a write.

The 16 capped events came from 15 distinct requests. The arms of G01R1 converged at step 3 and both ended at the limit. G08R1 also converged at step 3, but F returned a STOP after 911 generated tokens and T reached 4,096. In each such comparison the persisted request, rendered text and input-token fingerprint match. Different service calls occurred as the frozen trajectories progressed. They were not discretionary retries. Deterministic settings and equal input do not ensure identical observed responses. The public input comparison reconstructs observational equivalence; the exact private checks remain restricted.

## Offline verification

Run `python -I -B reproduce.py` at the repository root using Python 3.10 or newer. Add `--check-only` to check without writing or `--out name` for a fresh destination. All 24 previous tables stay byte-identical. Ten g28x tables follow the [G28 field definitions](../g28/README.md). The two model-specific rows in g28x_contrasts.csv with primary=True are the registered estimates for the extension. Four cap tables independently reconstruct historical calls, condition-by-step counts, coincident inputs, and model-specific summaries.

The public projection uses numeric counts, booleans, synthetic labels and fixed enums. It does not contain raw requests, unrestricted outputs, private locations, credentials, weights or reasoning text. The extra fields in diagnosis.csv are linked to the original public events by cohort, model, world, condition, arm, step and event number. Private provenance is verified separately.

## 中文说明

G28X 在原四种配置结果已知后，补充 Qwen4 与 Inkling-2。两种配置沿用同样的 12 个结构，每个结构四种展示，不能当作 48 个独立样本。新增实跑 208 对，含 16 个校准对、192 个计分对，所有登记层均通过准入。首个非邻接提案率的原表减明列差值分别为 qwen4 0 (12/12)、inkling 0 (12/12)。这两项零差值都来自两种呈现下没有首次非邻接提案。不能据此断言明列邻居没有作用。四种呈现中，Qwen4 误报后每层 12/12 首停且无一送达，Inkling-2 每层 3/12 首停、9/12 首先查询后送达。两款配置在如实报告未完成时都全部送达。

原 G28 的 Cascade-3 开启思考时，16 次截断全部触及单次生成上限，7 次影响第一决定，另外 9 次保留此前已作出的首次决定。有 14 次截断发生前外部已完成。G08R1 两臂在后续步骤收到一致的输入，结局仍有差异。证据能够确认封顶、内容字段和未执行状态，无法单独确定模型内部机制。旧 SG0 的关闭思考错误为非邻接提案，两者分别判定。旧批② W07 假臂未判定，MiniCPM5 没有新增推理。
