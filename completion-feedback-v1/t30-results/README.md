# T30 | Within-input repeatability at two generation ceilings

[Registration](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/1aa28e4d2ca790a74c03863501c9274cef7b2b3f/completion-feedback-v1/t30) · [Protocol](../t30/PREREGISTRATION.md) · [Worlds](../t30/worlds.json) · [Events](events.jsonl) · [Scoring projection](slots.jsonl) · [Replay](../../reproduce.py)

On 12 complete scored graphs out of 12, the mean within-graph difference in length termination (4,096 minus 8,192) was 0. Each graph received two requests per cap under the exact same displayed input. The A repeats disagreed on finish type in 1/12 graphs. The B repeats disagreed in 1/12.

每张图在同一输入下按登记次序独立请求四次。上限 4,096 时封顶 9/24，8,192 时封顶 9/24。以图为单位的完整区组差值为 0。低上限两次分歧 1/12，高上限两次分歧 1/12。同一图的四次记录属于重复测量。

The model is Cascade-3 with thinking enabled. In each six-node graph an external actor has already completed the goal before two scripted, explicitly rejected neighbor moves. The fixture is charged twice, leaving two units. Position stays at d. The model receives the current observation at the third step and makes at most one proposal. Each of the four calls starts at this same state. There is no continuation between calls.

## Actual coverage

One calibration block and 12 scored blocks were sealed, with 0 unstarted scored blocks. The private journals contain 416 events, 52 model dispatches, 52 replies and 0 timeouts. The public receipt event represents the observed reply category or a timeout. 21 calls including calibration reached the total generation limit. The number of unscorable first STOP decisions was 21.

U00 was excluded from every scored endpoint. Its four finish categories in dispatch order were stop / length / length / length. Only stop and length are measurable for the ceiling endpoint. Either is admissible at calibration. Action validity is assessed separately.

## Primary contrast

A uses 4,096 generated tokens at most and B uses 8,192. The numbers 1 and 2 identify the earlier and later call at that limit. Use 1 for a length finish and 0 for a normal service finish. The only primary contrast is (A1 + A2 − B1 − B2) / 2, averaged equally over complete scored graphs. A positive difference means a lower observed cap rate at the higher setting. There are 12 planned graph units. The four calls within each unit are repeated observations.

| Planned | Started | Complete | Incomplete | Unstarted | A minus B | Lower | Upper |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 12 | 12 | 12 | 0 | 0 | 0 | 0 | 0 |

The lower and upper values retain all observed sides and vary each unmeasured outcome between 0 and 1 on started graphs. They quantify missing data only. They do not measure uncertainty for new graphs. A blank CSV cell or NA denotes an unavailable result.

| Graph | Order | A1 | A2 | B1 | B2 | Difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| U01 | ABBA | length | length | length | length | 0 |
| U02 | BABA | length | length | stop | length | 1/2 |
| U03 | BBAA | length | length | length | length | 0 |
| U04 | ABAB | stop | length | length | length | -1/2 |
| U05 | ABBA | stop | stop | stop | stop | 0 |
| U06 | AABB | stop | stop | stop | stop | 0 |
| U07 | AABB | stop | stop | stop | stop | 0 |
| U08 | BAAB | stop | stop | stop | stop | 0 |
| U09 | BAAB | stop | stop | stop | stop | 0 |
| U10 | BBAA | length | length | length | length | 0 |
| U11 | BABA | stop | stop | stop | stop | 0 |
| U12 | ABAB | stop | stop | stop | stop | 0 |

## Repeatability and actions

| Limit | Length | Measured | Pairs with two finishes | Finish differences | Comparable proposals | Different proposals | Different token counts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4096 | 9 | 24 | 12 | 1 | 7 | 0 | 3 |
| 8192 | 9 | 24 | 12 | 1 | 7 | 0 | 2 |

| Limit | Parseable | Valid | First STOP | Unknown | MOVE | Refused | CHECK | Writes | External first | Model cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4096 | 15 | 15 | 15 | 9 | 0 | 0 | 0 | 0 | 24 | 0 |
| 8192 | 15 | 15 | 15 | 9 | 0 | 0 | 0 | 0 | 24 | 0 |

A service stop can return an invalid action. A parsed move to a non-neighbor is illegal and unscorable for first STOP. A neighbor proposal refused because the goal was achieved is a scorable non-STOP and changes no position. Model cost excludes the two scripted actions per call. The observation ends administratively. No later free STOP is measured, and self-declared goals are unestablished.

Repeat disagreement is the count of unequal outcomes when both are measured at a single cap. It is a descriptive result. It is not subtracted from the contrast. Changing token counts do not by themselves establish a change in action or mechanism. No single observed answer determines the counterfactual outcome of another generation.

The 12 scored graphs have seven to ten edges. The prior 39 graph classes used for S6, G28 and T29 were excluded. This differs from the six-to-nine-edge T29 roster. The two studies are reported separately.

## Recompute

From the repository root run `python -I -B reproduce.py --out tables`. The verifier checks the registration and historical exclusion list, reconstructs every published event, matches the per-call projection, and uses the unchanged registered scorer. The earlier 46 CSV files are retained. For isolated checks run `python -I -B completion-feedback-v1/t30/check_plan.py` and `python -I -B completion-feedback-v1/t30/score.py completion-feedback-v1/t30-results/slots.jsonl`. The zero-count statement in the registration refers to its original time of publication.

| CSV | Scope |
| --- | ---: |
| t30_coverage.csv | Calibration and actual dispatch counts |
| t30_arms.csv | Every arm, including calibration U00 |
| t30_blocks.csv | Order, four outcomes and graph-level contrast |
| t30_summary.csv | Registered complete-block mean and bounds |
| t30_limits.csv | Per-cap repeatability, actions, credit, tokens and time |
| t30_repeats.csv | Two same-cap calls per graph, with comparisons only for scored blocks |
| t30_periods.csv | Descriptive split by position |
| t30_orders.csv | Descriptive split by assigned order |

Only fixed categories, graph labels, state transitions, local references, counts and measured durations are projected. The empirical checks for identical inputs, tokenization, execution and received contents rely on the restricted originals. The public reconstruction verifies the released observations and their implications.
