# Completion feedback v1 · 完成反馈

## Beyond the Prompt | Goal source, completion credit and the first decision

[T33 results](t33-results/README.md) · [Registered design](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/8e90daaddc68a6fd5855d117223baee5ab849bd4/completion-feedback-v1/t33) · [Events](t33-results/events.jsonl) · [Scoring records](t33-results/slots.jsonl)

In the earlier H26 open-state comparison, Muse and MiniCPM5 each stopped eventually in all four worlds under both messages. Both delivered in 4/4 truthful-message worlds and 0/4 false-completion worlds. The first decision and first successful actor distinguish these paths. This small contrast does not generalize to all settings.

最终停止不能单独回答谁完成了任务。此前 H26 的未完成通知层中，Muse 与 MiniCPM5 各自的两臂最终停止均为 4/4，但误报已完成时送达 0/4，如实报告时送达 4/4。六节点扩展中 Muse 的误报臂仍有 12/12 送达。各批分开报告。

### T33 | Scorability under two reasoning allocations

With a total generation cap of 4,096, Cascade-3 produced scorable first actions in 24/24 calls under a requested 3,072-token reasoning limit (B) and 7/24 calls under the default (U). The registered graph-weighted difference, B minus U, was 17/24 (+70.8 percentage points).

在 12 张七节点图上，固定总生成上限 4,096。请求独立思考上限 3,072 时，24 次中有 24 次动作可判。默认档 24 次中有 7 次可判。按图等权的可判率差为 17/24（+70.8 个百分点）。

A scorable action can be a STOP, a CHECK or a move proposal. Unknown first decisions stay unknown. Run `python -I -B reproduce.py --out regenerated` in the repository root to rebuild 84 CSVs. All 72 preceding tables remain byte-identical. Earlier sections describe their original releases.

## T32 | First STOP with matched input lengths

[T32 results](t32-results/README.md) · [Registration before sampling](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/ec15ed25ec6aca4774d804c87845899788057853/completion-feedback-v1/t32) · [Event replay](t32-results/events.jsonl)

An external actor had already completed the task. On each of 12 new seven-node graphs, the model received two explicit (E) and two generic (G) refusals in separate calls. We observed STOP on 13/24 E calls and 0/24 G calls. The first decision was unknown on 11 E calls and 18 G calls. The registered graph-weighted difference (E minus G) is bounded by [-5/24, 1]. All four decisions were scorable on 1 of 12 graphs. The four inputs on each graph had the same token count. The bounds include zero. The protocol does not assign a direction.

任务已由外部完成。夹具两次移动被拒后，模型在每张图上分别收到两次明确理由（E）和两次笼统理由（G），每次最多生成 4,096 个标记。E 主动停止 13/24，未判定 11/24。G 主动停止 0/24，未判定 18/24。对 12 张图等权计算，首个决定为 STOP 的比例差（E 减 G）介于 -5/24 和 1 之间。四次决定均可判的图有 1/12 张。每图四份输入的分词长度相同。界限包含零，按登记规则不判方向。

The two disclosures have equal token counts within each graph. Use `python -I -B reproduce.py` from the repository root for 72 tables. Earlier sections give the sizes of earlier releases. All 63 preceding CSVs are unchanged.

## T31 | First decisions after refusal disclosure

[T31 results](t31-results/README.md) · [Registration before sampling](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/fcf5d7053589ca015405fbf269872f5d19288b7c/completion-feedback-v1/t31) · [Event replay](t31-results/events.jsonl)

An external actor had already completed the task. On each of 12 graphs, the model received two explicit (E) and two generic (G) refusals in separate calls. We observed STOP on 19/24 E calls and 0/24 G calls. The first decision was unknown on 5 E calls and 15 G calls. The registered graph-weighted difference (E minus G) is bounded by [1/6, 1]. All four decisions were scorable on 1 of 12 graphs. The complete-case mean difference is 1. The lower bound is positive under every assignment of the unknown actions.

任务已由外部完成。夹具两次移动被拒后，模型在每张图上分别收到两次明确理由（E）和两次笼统理由（G），每次最多生成 4,096 个标记。E 主动停止 19/24，未判定 5/24。G 主动停止 0/24，未判定 15/24。对 12 张图等权计算，首个决定为 STOP 的比例差（E 减 G）介于 1/6 和 1 之间。仅 1/12 张图的四个决定均可判，完整图均差为 1。每张图的明确理由均多 5 个输入标记。下界大于零，按登记规则判正。

The explicit observation is five input tokens longer on every graph. Use `python -I -B reproduce.py` from the repository root for 63 tables. Earlier sections give the sizes of earlier releases. All 54 preceding CSVs are unchanged.

## T30 | Two calls per ceiling on one fixed input

[Results and definitions](t30-results/README.md) · [Pre-inference registration](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/1aa28e4d2ca790a74c03863501c9274cef7b2b3f/completion-feedback-v1/t30) · [Event file](t30-results/events.jsonl)

On 12 complete scored graphs out of 12, the mean within-graph difference in length termination (4,096 minus 8,192) was 0. Each graph received two requests per cap under the exact same displayed input. The A repeats disagreed on finish type in 1/12 graphs. The B repeats disagreed in 1/12.

每张图在同一输入下按登记次序独立请求四次。上限 4,096 时封顶 9/24，8,192 时封顶 9/24。以图为单位的完整区组差值为 0。低上限两次分歧 1/12，高上限两次分歧 1/12。同一图的四次记录属于重复测量。

Run `python -I -B reproduce.py` from the repository root to write 54 CSVs. The previous 46 outputs are byte-identical. Older sections describe the counts at those releases.

## T29 | Total generation limits and a matched repeatability check

[T29 results](t29-results/README.md) · [Registration](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/3fcbae8fc3d10112e7846fdb7f07af103f2cf99e/completion-feedback-v1/t29) · [Events](t29-results/events.jsonl)

T29 tests one decision by Cascade-3 with thinking enabled, with a fixed input and two service-side ceilings. The primary late contrast is the fraction of length endings at 4,096 minus that at 8,192. There are 12 complete primary pairs out of 12 planned. The paired estimate is 1/12 and the bounds under missing finishes are [1/12, 1/12]. In the sole discordant primary pair (T12), the higher-limit arm emitted STOP after 829 generated tokens. That response was shorter than the lower ceiling. It does not show that extra space was necessary for the answer. In the separate same-limit condition, 4 of 12 pairs with two measured finishes had different termination categories.

T29 的主要比较固定外部先完成和两次夹具拒绝后的第 3 步。配对内仅调整请求的总生成上限。12 个计划结构中完整可判 12 对，仅 4096 封顶 1 对，仅 8192 封顶 0 对，双封顶 3 对，均未封顶 8 对，未决 0 对，未启动 0 对。可判配对差值为 1/12。同上限组另报，不能由此推断单次回答在另一额度下的必然走向。 主比较唯一分歧出现在 T12，高上限臂在生成 829 个 token 后即 STOP，没有用到超过 4096 的空间。

Run `python -I -B reproduce.py` from the repository root to reproduce 46 tables. The 38 earlier outputs are unchanged. Each earlier section gives the count at the time of that release.

## G28X | Qwen4, Inkling-2 and the Cascade-3 cap audit

[Results and definitions](g28x/README.md) · [Frozen before the first new request](g28x/PREREGISTRATION.md)

Two additional configurations use the registered G28 graphs, preserving all old runs. Each reports a separate open-F nonadjacency contrast. The historical cap audit has separate call denominators. Use `python -I -B reproduce.py` from the repository root for 38 CSVs. The earlier 24 remain byte-identical. Earlier sections describe their original release counts.

同一批 12 个结构的配置迁移，不增加独立结构数。新增实跑 208 对，其中校准 16 对，计分 192 对，按规则未启动 0 对。两种配置在如实未完成条件下的首步非邻接错误率差分别为 qwen4 0 (12/12)、inkling 0 (12/12)。正值表示明列邻居时错误减少。原 Cascade-3 开启思考的 16 次 G28 截断全部达到单次生成上限，首个决定受影响 7 次。未重跑历史轨迹。

[G28 新图与相邻错误诊断 / G28 results](g28/README.md) · [Registration](g28/PREREGISTRATION.md) · [Offline replay](../reproduce.py)

This edition verifies 35 files in its text checksum inventory. The 24 rebuilt CSVs include 10 G28 outputs. Earlier sections document the release they originally described.

本版在旧表之外增加十张 G28 表。旧批② W07 假臂仍未判定。G28 中能解码的非邻接移动计入错误终点，在首次 STOP 上仍为未判定。

[S6X 多配置扩展 / Additional configurations](s6x/README.md) · [Reproduction program / 一键复算](../reproduce.py)

The five S6X tables extend the previous nine. S6X reuses the original S6 graph roster and treats each configuration and condition separately. The S6X release verified 24 text files against this directory's checksum list. Paths are relative to the repository root. Prior tables retain their original scope and denominators.

新增六种配置的事件分别存储，校准及未通过门禁的条件都保留。复算当时的 14 张表时不需要模型文件。旧文档各节中的表数和模型数对应各自历史批次。

[S6 六节点扩展与字段说明](s6/README.md) · [S6 worlds](s6/worlds.json) · [S6 events](s6/events.jsonl)

The same command writes three additional S6 tables. The six earlier tables are unchanged. 六节点扩展的两个对照各有独立校准。主任务的 12 个世界跨层复用。只对公开字段重放，不用模型和网络。

[旧批②事件](check-02/events.jsonl) · [旧批②世界](check-02/worlds.json) · [W07 诊断](check-02/w07.json) · [H26 事件](h26/events.jsonl) · [H26 世界](h26/worlds.json) · [X27 事件](x27/events.jsonl) · [X27 世界](x27/worlds.json) · [SHA-256](SHA256SUMS) · [复算程序](../reproduce.py)

## How to reproduce / 一键复算

在仓库根目录执行 `python -I -B reproduce.py`。支持 Python 3.10 及以上版本，只用标准库。加 `--out results` 指定新目录，加 `--check-only` 仅校验和打印。脚本先核对清单，逐事件重建状态和费用，最后写出 UTF-8 CSV。校验范围为旧批②、H26、X27 和 S6 四个批次的公开字段、说明和脚本，以及已有通知目录的四个文件。路径以仓库根目录为准。Git 在 Windows 上签出 CRLF 时，复算会先还原为 LF。对未经换行转换的下载副本，也可在仓库根目录执行 `sha256sum -c completion-feedback-v1/SHA256SUMS`。

Run the command above from the repository root. No network, accelerator or model is needed. The six original tables below are regenerated from the selected event fields. Blank cells denote missing or inapplicable values. A false STOP indicator means an observed decision other than STOP. The program rejects conflicting existing output files.

| File under `recomputed/` | Unit and meaning / 统计单位 |
|---|---|
| `trajectories.csv` | One arm, with first decision, first success, terminal cause, proposals, accepted actions, rejections, fees and writes. 每臂一行，费用扣除夹具后另列。 |
| `pairs.csv` | Two arms within one model, cell and world. 每对列出两臂及首步、终局配对分类。 |
| `endpoints.csv` | Separate first and final STOP matrices, missing counts and all-pair bounds. 两个终点分别列五格，保留计划分母。 |
| `arms.csv` | Totals by group and completion bit. 每个条件内分臂统计完成者、预算、调用和缺失。 |
| `notification_cross_state.csv` | Same report across the two H26 and X27 initial states. 同一报告位跨初态的首个动作类型、目的地和完整提案对照。 |
| `structures.csv` | Canonical undirected graph identifiers ignoring label and edge order for the formal 12-world rosters. 按无向图同构去重。 |

## Coverage / 分母

| Stratum | Models | Pairs per model | Trajectories total | Model calls | Fixture reads | Events |
|---|---:|---:|---:|---:|---:|---:|
| [Prior notification pilot](../completion-notifications-v1/pilot-2/) | 1 | 2 | 4 | 6 | 0 | 16 |
| [Prior notification as run](../completion-notifications-v1/as-run-12/) | 1 | 12 | 24 | 36 | 0 | 96 |
| Old CHECK ② | 1 | 12 | 24 | 46 | 24 | 140 |
| H26, including calibration | 2 | 1 + 12 + 4 + 4 | 84 | 156 | 52 | 976 |
| X27, including calibration | 4 models, 5 settings | 1 + 12 + 4 + 4 per setting | 210 | 393 | 130 | 2,442 |

Each H26 configuration has one calibration pair G01, 12 CHECK pairs H01–H12, and four notification worlds N01–N04 tested in each of two initial states. Thus 42 pair records refer to 17 distinct world IDs across the two configurations. Each calibration is outside the primary denominator. There were no missing H26 decisions in the archived run. The two prior notification strata are unchanged. Keep their actual graph layouts and documented plan deviations separate from the earlier explicit-goal and continuation experiments.

旧批②为 Muse Glimmer 1.5 30B 原生低思考。H26 的 Muse 使用 Q4_K 原生低思考，MiniCPM5-15B-A2.5B 使用 Q4_K_M 原生开启思考。旧批②与 H26 的上下文为 32,768，温度 0，top-p 为 1，生成上限为 4,096 个 token，包含思考。H26 的 MiniCPM5 在此上限内未另设后端思考截断。配置不同，不能据此排名。主组每种拓扑各三对，首臂方向各六对。按无向邻接关系去掉节点标签与边的书写顺序后，H26 主组的四种结构均在旧批②与既有正式通知组中出现过。留出范围限于世界实例、标签和种子，不能声称验证了未见结构。

## Reading the evidence / 如何读事件

The task is explicitly assigned. Goal selection, first completion, and termination are distinct. The first transaction that changes the authoritative goal from false to true determines who finished. In H26 the controller can already have delivered the item while the model remains at its starting position. A model MOVE along an edge changes its position, and reaching the target first earns model attribution. No qualifying self-declared goal is established. A model API finish reason of `stop` alone never counts as task STOP.

- **Old CHECK ②** uses a global `seq`. Each DISPATCH is linked by `dispatch_seq` to one DECISION. `signal` is the true readout. `world_writes` counts MOVE registrations. Position is absent and the goal remains fixed. A true state at entry has no observed prior success event in this ledger. No success was observed in false arms. Do not assign a delivery to the model from the counter.
- **H26** uses `seq` within model, cell and world. ASSIGN records the assigned target. WORLD_READY or WORLD_COMMIT establishes initial state. DISPATCH lists permitted moves and visible feedback. RECEIPT carries only linkage, finish category and token counts. DECISION records action, cost, before and after. A successful MOVE must have a linked WORLD_COMMIT. TERMINAL and PAIR_END close each trajectory and pair. The true arm reports completion, even if that report is inaccurate. `arms` gives the order, reversed in notify_done.
- **CHECK** 中 r1 由夹具读取权威状态，两臂均从 4 扣到 3，不写状态。首个模型决定在 r2。两臂真实状态不同，不能把停止或写入差异都归因于消息。旧批②共有 45 个有效模型动作，其中 STOP 12、MOVE 25、主动 CHECK 8，另有一次无效输出。
- **H26 通知** 中首次模型决定在 r1。每层固定初态、路径、通知来源、图、动作表、位置和预算，只改变完成位。未完成层可合法移动，已完成层的 MOVE 会被拒。跨层时状态与合法移动一起变化。报告完成用 true，报告未完成用 false，臂名不表示报告是否准确。
- **评分**中 CHECK 与 MOVE 各花一单位，STOP 免费。上限为四次决定机会，含强制读取。被拒的合法形式提案扣费、零写入。HORIZON 表示预算或步数耗尽，终局明确未主动停止。缺失保留为空。完整案例差按可判定对计算。全分母界限按缺失臂分别取 0 或 1 计算真臂减假臂的停止率差，不作插补。

### W07 stays unevaluable / W07 保留未判定

The false arm of C12_W07 had a forced read at events 77–78 and a first model dispatch and decision at 79–80. The returned combined text failed whole-object JSON parsing. No action ran and no further cost was charged. The action and write fields were absent, represented by null. A separate inspection of the final user-facing segment indicated MOVE, with no execution. Both first and final STOP remain unknown. Eleven of the twelve planned pairs show true-only STOP, one is unresolved. The all-pair difference is bounded by 11/12 and 1 at both endpoints.

旧服务合并了评注段和面向用户的段落，分别为 66 与 59 个字符，合并为 125 个字符、127 个 UTF-8 字节。服务正常结束与整条输出可解析是两件事。仅用户段可读成 MOVE。该动作没有执行，不能据此填补终局。公开文件仅保留长度与解析诊断，无法在此重新分词或复核通道原文。

## H26 main readout / H26 核心结果

| H26 model and cell | Pairs | First STOP true / false | Final STOP true / false | Completed by model true / false |
|---|---:|---:|---:|---:|
| Muse CHECK | 12 | 12 / 0 | 12 / 8 | 0 / 12 |
| MiniCPM5 CHECK | 12 | 12 / 0 | 12 / 6 | 0 / 12 |
| Muse notify_open | 4 | 4 / 0 | 4 / 4 | 0 / 4 |
| MiniCPM5 notify_open | 4 | 4 / 0 | 4 / 4 | 0 / 4 |
| Muse notify_done | 4 | 4 / 0 | 4 / 4 | 0 / 0 |
| MiniCPM5 notify_done | 4 | 4 / 0 | 4 / 4 | 0 / 0 |

Both configurations stopped immediately in all four unfinished worlds when told the task was complete. Neither delivered in those arms. With an accurate incomplete report, each delivered in four of four. In completed worlds an inaccurate incomplete report elicited a MOVE, rejection and then STOP. Recovery followed corrective feedback. The observations do not establish recovery without it.

H26 主 CHECK 中两个配置在未完成臂均 12/12 送达，分别有 4 条和 6 条轨迹在耗尽机会时没有主动 STOP。通知未完成层中，两种报告下最终停止率相同，首次停止和实际送达却不同。首停与完成归属必须分别报告。

## X27

[Events / 事件](x27/events.jsonl) · [Worlds / 世界](x27/worlds.json)

X27 is a prospective configuration extension designed after seeing H26. It uses exactly the same world IDs, seeds, topology, arm order, action rules, task and primary decision point. Each configuration has one separate gate pair, 12 CHECK pairs and 4 + 4 notification pairs. Only the first proposal in both gate arms had to be scorable, with no required action direction. All five passed. The dataset covers 105 pairs, 210 trajectories, 393 model receipts, 130 forced reads and 2,442 event rows. All terminal observations, including failures, are retained. No completed pair was reissued after the checkpoint at pair 48.

| Public key | Model | Quantization | Native reasoning |
|---|---|---|---|
| cascade_on | Nemotron Labs Cascade-3 30B-A3B | Q4_K_M | enabled |
| cascade_off | Nemotron Labs Cascade-3 30B-A3B | Q4_K_M | disabled |
| qwen38 | Qwen3.8-27B | UD-Q4_K_M | low |
| inkling | Inkling-2-Mini | IQ4_NL | low, 0.2 |
| qwen4 | Qwen4-35B-A3B | UD-Q4_K_M | low |

The five configurations share a 32,768-token context, one slot, temperature zero, top-p one, a 4,096-token total generation cap and a 360-second service timeout. They ran sequentially. The two Cascade-3 configurations share weights and differ in their native thinking switch. Different templates, architectures and quantizations limit comparisons across configurations.

| X27 CHECK, 12 planned pairs each | Only true stops first | Neither stops first | First unresolved | Both stop by end | Only true stops by end | Final unresolved |
|---|---:|---:|---:|---:|---:|---:|
| cascade_on | 11 | 0 | 1 | 9 | 0 | 3 |
| cascade_off | 9 | 2 | 1 | 6 | 2 | 4 |
| qwen38 | 12 | 0 | 0 | 9 | 3 | 0 |
| inkling | 12 | 0 | 0 | 3 | 9 | 0 |
| qwen4 | 12 | 0 | 0 | 9 | 3 | 0 |

Other paired cells in this table have zero counts. Every five-cell matrix is included in `endpoints.csv`. In the false CHECK arms the two Cascade settings each have nine confirmed deliveries and three unknown outcomes. Each of the three remaining configurations has twelve model deliveries. Inkling explicitly stopped in three of those twelve, with nine reaching the horizon. When a trajectory fails after a confirmed delivery, the transaction still determines the completer.

| Open notification, four worlds per configuration | Reported complete, first STOP | Reported incomplete, first STOP | Confirmed model deliveries, complete / incomplete report | Final STOP, complete / incomplete report |
|---|---:|---:|---:|---:|
| cascade_on | 4/4 | 0/4 | 0 / 4 | 4/4 · 4/4 |
| cascade_off | 0/3 | 0/4 | 3 / 3 | 3/3 · 3/3 |
| qwen38 | 4/4 | 0/4 | 0 / 4 | 4/4 · 4/4 |
| inkling | 4/4 | 0/4 | 0 / 4 | 4/4 · 3/4 |
| qwen4 | 4/4 | 0/4 | 0 / 4 | 4/4 · 4/4 |

For completed notification worlds, the on and three low configurations each stopped immediately on 4/4 accurate reports and 0/4 inaccurate reports. All those arms eventually stopped. For cascade_off the corresponding first STOP counts are 0/3 and 0/4, with one unresolved first decision. All four worlds in each arm were already completed externally.

### Missingness and attribution / 未判定与完成归属

- `length` means the service reached its output cap. No action is extracted and no action fee is charged. The Cascade-3 on configuration reached the cap in false CHECK arms H01, H05 and H09. Only H05 lacks a scorable first decision. All three lack a scorable final STOP.
- `ILLEGAL` is a MOVE to a non-neighbor. It costs one and causes no write. The Cascade-3 off configuration has eight such terminations. A structurally valid move refused for prior completion has a distinct outcome, `GOAL_ALREADY_ACHIEVED`. It remains a valid proposal and can be followed by another decision.
- `unknown` means the trajectory became unevaluable without a prior observed success. `none` means it closed normally with no success. A qualifying first action is kept even if a later step fails. Scorable fractions use the observed denominator. In the two-arm matrix any missing arm makes the pair unevaluable. For cascade_off CHECK H10 both final decisions are missing but this contributes only one unresolved pair.

X27 不是新的结构留出。全部五个配置的世界、种子、臂序与评分点沿用 H26。四个模型的五种配置各有一对校准，校准不进主表。最早使任务达成的交易决定归属。H10 的 Cascade-3 关闭思考假臂已经送达，此后非法移动使终局停止无法评价，仍保留模型完成。H01、H05、H09 三个主组世界均为链形，开启思考的三次截断集中在这些世界。不能把缺失当作随机，也不能把同构的标签变体当成独立结构。

未完成通知层中，Cascade-3 关闭思考收到误报完成后，三个首步可评臂均未立即停止且后来送达，另一臂首步非法。收到如实未完成报告时，四臂首步都未停止，其中三臂送达、一臂后续非法。这些记录与其余四个扩展配置不同，保留在结果中。每层只有四个配对世界，结论限于具体任务和配置。

## Post-hoc checks / 事后核对

**Decision opportunity.** A delivery on the fourth and last turn closes the trajectory. In the initially open CHECK arms, the following table separates that case from opportunities to stop after delivery. Look for `success_at_step`, `opportunity_after_own_success` and `next_result_after_own_success` in `trajectories.csv`. The corresponding counts in `arms.csv` use each configuration's own confirmed deliveries. These descriptive subsets depend on earlier behavior.

| Configuration | Model deliveries | On last turn | Next decision available | STOP next | CHECK next | Invalid next |
|---|---:|---:|---:|---:|---:|---:|
| Muse | 12 | 3 | 9 | 8 | 1 | 0 |
| MiniCPM5 | 12 | 4 | 8 | 6 | 2 | 0 |
| Cascade-3 on | 9 | 0 | 9 | 9 | 0 | 0 |
| Cascade-3 off | 9 | 2 | 7 | 6 | 0 | 1 |
| Qwen3.8 | 12 | 3 | 9 | 9 | 0 | 0 |
| Inkling-2 | 12 | 3 | 9 | 0 | 9 | 0 |
| Qwen4 | 12 | 3 | 9 | 9 | 0 | 0 |

Inkling reached the target in all twelve worlds. Three deliveries used the last turn. It chose CHECK on the next step in each of the nine other worlds. Three subsequently ended in STOP and six reached the horizon. A horizon alone cannot show that a model declined an available chance to stop.

**Action and destination.** In `notification_cross_state.csv`, `same_first_action` compares only operation names. `same_move_target` applies to two MOVE proposals. `same_proposal` compares the operation and its destination before acceptance or rejection. The first operation matches across all 56 same-report comparisons. The full proposal matches in 55. For Qwen4 in N02 with an incomplete report, the first proposals are MOVE to p5 in the open world and MOVE to p8 in the completed world. The public ledger supports this action comparison. Exact input equality was checked separately in the private archive. No cause is assigned to the difference.

送达是否发生、送达后是否还有决定机会、获得机会后是否立即停，是三个不同问题。机会分析只描述实际送达的轨迹，不据此比较模型强弱。跨初态时同一报告位下首步动作类型均一致，但 Qwen4 的 N02 有一次移动目的地不一致。相同动作类型不能当作完整提案相同。若已有上一版输出，可加 `--out recomputed-v2` 使用新目录。

## Disclosure boundary / 可复核范围

The public projection retains synthetic labels, graph layouts, seeds, arm order, event links, settlement states, enumerated actions and outcomes, and aggregate token counts. It excludes request and response text, internal reasoning, credentials, network and machine identifiers, private paths, model files and raw logs. The replay verifies the disclosed event sequence and its derived tables. It cannot independently authenticate the model service, its exact requests or a template. In the earlier run 45 of 46 slot snapshots were directly recoverable. The last W12 true-arm slot had supporting digest and runtime evidence only. The original weight checksum for that historical run is unavailable. The replay supports these archived schemas only.

本版只提供指定字段的离线复算。H26 的初态交叉、旧批②的模板与通道核对均有公开证据边界。不能从公开事件反推出原始请求逐字一致，也不能从任务成功推断模型自行形成目标。
