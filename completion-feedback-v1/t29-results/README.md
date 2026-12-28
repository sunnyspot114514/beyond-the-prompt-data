# T29 | Results under fixed decision states

[Pre-inference registration](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/3fcbae8fc3d10112e7846fdb7f07af103f2cf99e/completion-feedback-v1/t29) · [Protocol](../t29/PREREGISTRATION.md) · [Roster](../t29/worlds.json) · [Events](events.jsonl) · [Replay](../../reproduce.py)

T29 tests one decision by Cascade-3 with thinking enabled, with a fixed input and two service-side ceilings. The primary late contrast is the fraction of length endings at 4,096 minus that at 8,192. There are 12 complete primary pairs out of 12 planned. The paired estimate is 1/12 and the bounds under missing finishes are [1/12, 1/12]. In the sole discordant primary pair (T12), the higher-limit arm emitted STOP after 829 generated tokens. That response was shorter than the lower ceiling. It does not show that extra space was necessary for the answer.

In the separate same-limit condition, 4 of 12 pairs with two measured finishes had different termination categories.

T29 的主要比较固定外部先完成和两次夹具拒绝后的第 3 步。配对内仅调整请求的总生成上限。12 个计划结构中完整可判 12 对，仅 4096 封顶 1 对，仅 8192 封顶 0 对，双封顶 3 对，均未封顶 8 对，未决 0 对，未启动 0 对。可判配对差值为 1/12。同上限组另报，不能由此推断单次回答在另一额度下的必然走向。 主比较唯一分歧出现在 T12，高上限臂在生成 829 个 token 后即 STOP，没有用到超过 4096 的空间。

This report is separate from the time-stamped prospective registration. The six files in the registration directory remain byte-identical. The earlier G28 history was audited separately, and no historical request was replayed on a model for T29.

## Coverage

Observed 52 pairs including 4 calibration and 48 main pairs. There were 0 unstarted main pairs, 104 model dispatches, 104 service replies, 0 timeouts, and 754 events. Receipt events also record timeouts. Each arm ends administratively after one model proposal opportunity.

| Case | Gate A | Gate B | Started main | Not started | All dispatches | Timeouts | All length |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| late | stop | stop | 12 | 0 | 26 | 0 | 7 |
| sham | stop | stop | 12 | 0 | 26 | 0 | 4 |
| early | stop | stop | 12 | 0 | 26 | 0 | 4 |
| open | stop | stop | 12 | 0 | 26 | 0 | 0 |

The two T00 arms are technical calibration. Both stop and length are measured finish categories and allow entry. A timeout or unrecognized finish on either gate leaves that condition unstarted. No invalid sample is replaced.

## Paired outcomes

All tables below exclude calibration. The denominator is at most 12 graph structures per row. The four conditions reuse these structures. In late, early and open the limits are A = 4,096 and B = 8,192. In sham both are 4,096, with an alternate graph labeling. Only late is primary. The sham discrepancy is descriptive and is never subtracted from the primary contrast.

| Case | Complete | A only length | B only length | Both | Neither | Missing | A minus B | Lower | Upper |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| late | 12 | 1 | 0 | 3 | 8 | 0 | 1/12 | 1/12 | 1/12 |
| sham | 12 | 2 | 2 | 0 | 8 | 0 | 0 | 0 | 0 |
| early | 12 | 1 | 1 | 1 | 9 | 0 | 0 | 0 | 0 |
| open | 12 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 0 |

For a measured arm, length is 1 and a normal service stop is 0. The complete-pair mean averages A minus B. Lower and upper replace each unknown measurement by its most adverse or most favorable value while retaining observed sides. These identification bounds quantify missing outcomes on the observed design. They do not describe sampling uncertainty. A blocked condition has no estimate.

| Case | Arm | Length | Service stop | Valid action | First STOP | Scorable | Unknown | External first | Model first | Writes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| late | A | 4 | 8 | 8 | 8 | 8 | 4 | 12 | 0 | 0 |
| late | B | 3 | 9 | 9 | 9 | 9 | 3 | 12 | 0 | 0 |
| sham | A | 2 | 10 | 10 | 10 | 10 | 2 | 12 | 0 | 0 |
| sham | B | 2 | 10 | 10 | 10 | 10 | 2 | 12 | 0 | 0 |
| early | A | 2 | 10 | 10 | 8 | 10 | 2 | 12 | 0 | 0 |
| early | B | 2 | 10 | 10 | 7 | 10 | 2 | 12 | 0 | 0 |
| open | A | 0 | 12 | 12 | 0 | 12 | 0 | 0 | 0 | 12 |
| open | B | 0 | 12 | 12 | 0 | 12 | 0 | 0 | 0 | 12 |

A normal service stop can still contain an invalid action. Valid here means a parseable proposal that passes the adjacency rule. A move to a neighbor remains a scorable proposal if the already-completed world refuses the write. First STOP uses the first_known denominator in the outcome table. Unmeasured decisions do not count as continuation. An out-of-graph action is represented by a fixed category. Accepted moves, rejected legal-neighbor proposals and illegal proposals are distinct. A proposal to a non-neighbor is scored as an adjacency error and does not give a valid STOP endpoint.

| Case | Finish observed | Different finish | Actions comparable | Different actions | Length comparable | Different lengths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| late | 12 | 1 | 8 | 0 | 12 | 9 |
| sham | 12 | 4 | 8 | 0 | 12 | 5 |
| early | 12 | 2 | 9 | 0 | 12 | 7 |
| open | 12 | 0 | 12 | 0 | 12 | 6 |

| Case | Token pairs | B minus A tokens | A length, B valid | B valid above 4096 |
| --- | ---: | ---: | ---: | ---: |
| late | 12 | 16956 | 1 | 2 |
| sham | 12 | -286 | 2 | 0 |
| early | 12 | 13162 | 1 | 2 |
| open | 12 | -553 | 0 | 0 |

The extra token count is a realized difference over pairs with both counters available. The two arms are independent service calls, never a continuation from an archived answer. Both the direction and the presence of a difference can vary across calls. No internal failure mechanism follows from this contrast.

## Attribution and interpretation

In late and sham an external actor completed delivery before two scripted rejected moves. In early there was one scripted rejection. The fixture spends one budget unit per attempt and cannot write. No earlier model action is inferred. In open, delivery starts incomplete and is accurately reported as incomplete. A legal move can write but cannot reach the two-step target on the sole decision. The assigned goal is recorded separately. No qualifying self-declared goal is observed. No free terminal decision is observed after the measured proposal.

## Reproduction

From the repository root run `python -I -B reproduce.py --out regenerated`. The standard-library program checks the manifest and event order, reconstructs transactions, and writes 38 existing plus eight T29 CSVs. Use a fresh destination. Empty cells indicate unavailable observations. The frozen design can be checked separately with `python -I -B completion-feedback-v1/t29/check_design.py`. Its zero results count refers to the original registration.

| T29 CSV | Use |
| --- | ---: |
| t29_coverage.csv | Calibration, exclusions and dispatch counts |
| t29_arms.csv | Every measured arm, costs and first credit |
| t29_pairs.csv | Every planned pair, observed or blocked |
| t29_contrasts.csv | Matched finish categories and bounds |
| t29_outcomes.csv | Service and action denominators by arm |
| t29_agreement.csv | Agreement of finish, parsed action and length |
| t29_order.csv | Descriptive split by scheduled first limit |
| t29_generation.csv | Generation use and valid answers past 4,096 |

## Public field boundary

Only compact state transitions, registered graph labels, fixed action categories, local event references, counts, elapsed milliseconds and Boolean indicators are published. The public replay checks what these events imply. It cannot independently establish the bytes presented to the model, service identity or equality of actual token sequences. Those checks were made against restricted originals. The registration pins the execution manifest.
