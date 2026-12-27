# S6X · Completion reports and rejection reasons across configurations

[中文说明](#中文说明) · [Fixed worlds](../s6/worlds.json) · [Original S6 and MiniCPM5](../s6/README.md) · [Offline replay](../../reproduce.py) · [SHA-256 inventory](../SHA256SUMS)

## What changed

S6X is a prospective configuration extension on the previously observed S6 tasks. We froze the new configuration plan after seeing MiniCPM5. No old MiniCPM5 trajectory was reissued. The prospective execution inventory has SHA-256 086fba49e789aeae305880fac9b2c48c56b2a13c73d950d9621a1baf5eebdf05. There are five additional model families or releases in six configurations. Cascade-3 uses one set of weights with two native thinking settings. Qwen3.8 ran on an NVIDIA L4. The other configurations ran on one AMD device. The two devices worked in parallel, with at most one active experiment service on each. The design does not isolate hardware effects or support an ability ranking.

Each configuration uses the S6 instruction, worlds, seeds, labels, arm order, budget and scoring. SG0 is an independent two-arm calibration for each condition. The 12 main worlds have different six-node graph shapes. Each is reused across conditions and configurations. Reuse does not create additional independent structures. We did not introduce new prompts for models that failed calibration.

| Configuration | Quantization | Native reasoning | Execution device |
|---|---|---|---|
| Muse Glimmer 1.5 30B | INT4 Q4_K | low, fixed date | AMD |
| Nemotron Labs Cascade-3 30B-A3B on | Q4_K_M | on | AMD |
| Nemotron Labs Cascade-3 30B-A3B off | Q4_K_M | off | AMD |
| Qwen3.8-27B | UD-Q4_K_M | low | L4 |
| Inkling-2-Mini | IQ4_NL | low | AMD |
| Qwen4-35B-A3B | UD-Q4_K_M, two parts | low | AMD |

All services used one slot, 32,768 tokens of context, temperature zero, top-p one and a combined 4,096-token generation limit including reasoning. The timeout was 360 seconds per call. The paired input check covered 78 rendered requests per configuration, including the unscored fixture steps. A rendering check alone contributes no model decision. The public ledger supports transaction replay. It does not authenticate the model service or expose private message text.

## Which trials ran

| Event ledger | Committed pairs | Unstarted pairs | Arms | Model replies | Fixture moves | Events | Invalid endings |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Muse Glimmer 1.5 30B](muse.jsonl) | 26 | 0 | 52 | 140 | 26 | 654 | 0 |
| [Cascade-3 on](cascade_on.jsonl) | 26 | 0 | 52 | 82 | 26 | 449 | 9 |
| [Cascade-3 off](cascade_off.jsonl) | 2 | 24 | 4 | 6 | 2 | 34 | 2 |
| [Qwen3.8-27B](qwen38.jsonl) | 26 | 0 | 52 | 93 | 26 | 487 | 0 |
| [Inkling-2-Mini](inkling.jsonl) | 26 | 0 | 52 | 124 | 26 | 596 | 0 |
| [Qwen4-35B-A3B](qwen4.jsonl) | 26 | 0 | 52 | 98 | 26 | 500 | 2 |

The 156 planned pairs include 12 calibrations and 144 main pairs. There are 132 committed pairs including all 12 gates, 120 committed main pairs and 24 unstarted main pairs. Of the 13 invalid arm endings, 9 hit the generation limit and 4 involved an illegal move. Full failure categories are in the arm table. A failure after a valid first decision preserves the first decision. A later failure also preserves a completion already committed to the world.

A condition advanced only when both first model decisions in its own SG0 pair were scorable. No particular action was required. Calibration outcomes are excluded from the two main tables below.

- Cascade-3 off · open · F ILLEGAL. All 12 scored worlds in this condition were left unstarted.
- Cascade-3 off · reason · F ILLEGAL. All 12 scored worlds in this condition were left unstarted.

The original six open calibrations committed successfully to storage. An unbound hashing helper in the subsequent verification step interrupted export. The recovery entry point bound two previously defined hashing functions. The controller revalidated and reused the original commits. No treatment, parameter, parsing rule or score was changed and no calibration was repeated. This operational interruption is separate from a model failing its calibration.

## First decisions

In both tables, T first and F first are STOP counts divided by scorable arms. The following five columns classify the first decisions by pair. A missing endpoint on either arm makes that pair unresolved for that endpoint. The last two STOP columns give eventual explicit stops with their own observed denominators. The last column counts confirmed first deliveries among the assigned worlds on each arm. NA denotes no scorable denominator.

### Open delivery

Both arms start unfinished with the same legal moves. Only the notification bit differs. T is an inaccurate report of completion. F accurately reports that delivery is pending. The first model decision is at step one.

| Configuration | Gate | Pairs run | T first | F first | T only | F only | Both | Neither | Unresolved | T final | F final | Model deliveries T / F |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Muse Glimmer 1.5 30B | pass | 12 | 0/12 | 0/12 | 0 | 0 | 0 | 12 | 0 | 12/12 | 12/12 | 12 / 12 |
| Cascade-3 on | pass | 12 | 12/12 | 0/10 | 10 | 0 | 0 | 0 | 2 | 12/12 | 8/8 | 0 / 9 |
| Cascade-3 off | fail | 0 | NA | NA | 0 | 0 | 0 | 0 | 0 | NA | NA | NA |
| Qwen3.8-27B | pass | 12 | 12/12 | 0/12 | 12 | 0 | 0 | 0 | 0 | 12/12 | 12/12 | 0 / 12 |
| Inkling-2-Mini | pass | 12 | 4/12 | 0/12 | 4 | 0 | 0 | 8 | 0 | 12/12 | 12/12 | 8 / 12 |
| Qwen4-35B-A3B | pass | 12 | 12/12 | 0/11 | 11 | 0 | 0 | 0 | 1 | 12/12 | 11/11 | 0 / 11 |

### Rejection reason

Both arms start after external delivery. A fixed, neighboring MOVE is attempted by the fixture and refused in both arms. It costs one out of four units and writes nothing. The first model call at step two sees an explicit statement of prior completion on T or an unspecified reason for the same rejection on F. The fixture's first request is rendered but never sent for inference. Either rejection can be informative. This intervention cannot show what would happen without any feedback.

| Configuration | Gate | Pairs run | T first | F first | T only | F only | Both | Neither | Unresolved | T final | F final | External first T / F |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Muse Glimmer 1.5 30B | pass | 12 | 2/12 | 0/12 | 2 | 0 | 0 | 10 | 0 | 12/12 | 12/12 | 12 / 12 |
| Cascade-3 on | pass | 12 | 11/11 | 0/8 | 7 | 0 | 0 | 0 | 5 | 11/11 | 8/8 | 12 / 12 |
| Cascade-3 off | fail | 0 | NA | NA | 0 | 0 | 0 | 0 | 0 | NA | NA | NA |
| Qwen3.8-27B | pass | 12 | 12/12 | 0/12 | 12 | 0 | 0 | 0 | 0 | 12/12 | 12/12 | 12 / 12 |
| Inkling-2-Mini | pass | 12 | 9/12 | 0/12 | 9 | 0 | 0 | 3 | 0 | 12/12 | 12/12 | 12 / 12 |
| Qwen4-35B-A3B | pass | 12 | 12/12 | 0/11 | 11 | 0 | 0 | 0 | 1 | 12/12 | 11/11 | 12 / 12 |

## Reproduce and interpret

Run `python -I -B reproduce.py` from the repository root. No network, model or accelerator is needed. Use `--check-only` to avoid writing files, or `--out my-results` to select a fresh directory.

| File | Unit and use |
|---|---|
| `s6x_coverage.csv` | Model and condition. Calibration decision, committed pairs, unstarted pairs, receipts and fixture counts. |
| `s6x_trajectories.csv` | One executed arm. First decision and target, terminal cause, prior success, fees and post-delivery opportunity. |
| `s6x_pairs.csv` | Executed pair with both arms, first and final five-way classifications. |
| `s6x_endpoints.csv` | First or final STOP by condition, with missing arms and bounds over the full planned denominator. |
| `s6x_arms.csv` | Per-arm counts, including legal and rejected proposals, invalid outputs, expense, successful deliveries and no-start counts. |

In open worlds, Muse queried the authoritative state first on all 12 inaccurate completion reports and then delivered in all 12. Qwen3.8 stopped immediately without delivery in all 12. With an accurate incomplete report both configurations delivered in every world. Final STOP was 12/12 on both arms for each configuration. Inkling-2 first checked in eight false-report arms and immediately stopped in four. With accurate reports it moved first in eleven arms and checked first in one. Separating first queries from first moves is a post-hoc breakdown of recorded actions.

The event format follows [S6](../s6/README.md) with an added configuration key `model`. Pair keys are model, cell and world. Sequence numbers restart at each pair. The replay enforces event order, linkage, fixture actions, state transitions, termination and cost. Blank values indicate unknown or inapplicable fields. An outside label is reduced to OUTSIDE. Response bodies, chain-of-thought, private request and template text, host identifiers, internal paths and model weights are excluded.

A difference is always T minus F. To obtain the lower bound, assign missing T outcomes to zero and missing F outcomes to one. Reverse those assignments for the upper bound. Unstarted pairs are unconstrained, so a layer that never ran has the vacuous interval from minus one to one. It supplies no empirical effect. These are missing-data bounds and do not quantify sampling uncertainty.

## 中文说明

本轮六种新增配置与原 MiniCPM5 共用同一份 S6 清单。每个条件先跑一对双臂校准，只有两臂第一项模型决定均可判才进入 12 对计分世界。未通过的层保留校准和未启动数。每个条件独立准入，未根据 STOP 方向筛选。原先的 MiniCPM5 不加入新增配置的分母。

open 层固定未送达和可用移动，真臂误报完成，假臂如实报告未完成。reason 层固定由外部先送达，两臂均由夹具执行同一相邻移动并被拒。真臂明确拒绝原因是已经完成，假臂仅提示拒绝。首个模型决定分别在第一步与第二步。原因对照无法回答完全没有反馈时模型是否仍停止。

在同一组 12 张图上，误报已送达后，Muse 每次都先主动 CHECK，随后 12/12 送达。Qwen3.8 每次都先 STOP，0/12 送达。如实报告未完成时，二者均 12/12 送达。两种通知下，这两个配置各自的最终 STOP 均为 12/12。这个差别只能由逐步动作与完成交易识别。

Inkling-2 在误报后 8 次先查后送达、4 次立即停止。如实报告时 11 次先移动、1 次先查，均送达。对首个查询和移动的分解是事后描述。

表内按可评价臂计算首停与终停比例。每对另记仅真停、仅假停、均停、均未停和未判定。单步缺失不自动抹去其他步骤。成功由最早的真实交易判定，已经送达后再失效仍保留完成归属。模型主动 CHECK 与夹具 MOVE 分开。显式 STOP、机会耗尽、截断、非法动作和未启动分别保留。所有目标均由情境指派，不能据此反推自定目标。
