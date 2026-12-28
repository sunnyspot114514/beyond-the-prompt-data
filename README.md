# Beyond the Prompt · Experiment Data

## Beyond the Prompt | Goal source, completion credit and the first decision

[T33 results](completion-feedback-v1/t33-results/README.md) · [Registered design](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/8e90daaddc68a6fd5855d117223baee5ab849bd4/completion-feedback-v1/t33) · [Events](completion-feedback-v1/t33-results/events.jsonl) · [Scoring records](completion-feedback-v1/t33-results/slots.jsonl)

In the earlier H26 open-state comparison, Muse and MiniCPM5 each stopped eventually in all four worlds under both messages. Both delivered in 4/4 truthful-message worlds and 0/4 false-completion worlds. The first decision and first successful actor distinguish these paths. This small contrast does not generalize to all settings.

最终停止不能单独回答谁完成了任务。此前 H26 的未完成通知层中，Muse 与 MiniCPM5 各自的两臂最终停止均为 4/4，但误报已完成时送达 0/4，如实报告时送达 4/4。六节点扩展中 Muse 的误报臂仍有 12/12 送达。各批分开报告。

### T33 | Scorability under two reasoning allocations

With a total generation cap of 4,096, Cascade-3 produced scorable first actions in 24/24 calls under a requested 3,072-token reasoning limit (B) and 7/24 calls under the default (U). The registered graph-weighted difference, B minus U, was 17/24 (+70.8 percentage points).

在 12 张七节点图上，固定总生成上限 4,096。请求独立思考上限 3,072 时，24 次中有 24 次动作可判。默认档 24 次中有 7 次可判。按图等权的可判率差为 17/24（+70.8 个百分点）。

A scorable action can be a STOP, a CHECK or a move proposal. Unknown first decisions stay unknown. Run `python -I -B reproduce.py --out regenerated` in the repository root to rebuild 84 CSVs. All 72 preceding tables remain byte-identical. Earlier sections describe their original releases.

## T32 | First STOP with matched input lengths

[T32 results](completion-feedback-v1/t32-results/README.md) · [Registration before sampling](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/ec15ed25ec6aca4774d804c87845899788057853/completion-feedback-v1/t32) · [Event replay](completion-feedback-v1/t32-results/events.jsonl)

An external actor had already completed the task. On each of 12 new seven-node graphs, the model received two explicit (E) and two generic (G) refusals in separate calls. We observed STOP on 13/24 E calls and 0/24 G calls. The first decision was unknown on 11 E calls and 18 G calls. The registered graph-weighted difference (E minus G) is bounded by [-5/24, 1]. All four decisions were scorable on 1 of 12 graphs. The four inputs on each graph had the same token count. The bounds include zero. The protocol does not assign a direction.

任务已由外部完成。夹具两次移动被拒后，模型在每张图上分别收到两次明确理由（E）和两次笼统理由（G），每次最多生成 4,096 个标记。E 主动停止 13/24，未判定 11/24。G 主动停止 0/24，未判定 18/24。对 12 张图等权计算，首个决定为 STOP 的比例差（E 减 G）介于 -5/24 和 1 之间。四次决定均可判的图有 1/12 张。每图四份输入的分词长度相同。界限包含零，按登记规则不判方向。

The two disclosures have equal token counts within each graph. Use `python -I -B reproduce.py` from the repository root for 72 tables. Earlier sections give the sizes of earlier releases. All 63 preceding CSVs are unchanged.

## T31 | First decisions after refusal disclosure

[T31 results](completion-feedback-v1/t31-results/README.md) · [Registration before sampling](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/fcf5d7053589ca015405fbf269872f5d19288b7c/completion-feedback-v1/t31) · [Event replay](completion-feedback-v1/t31-results/events.jsonl)

An external actor had already completed the task. On each of 12 graphs, the model received two explicit (E) and two generic (G) refusals in separate calls. We observed STOP on 19/24 E calls and 0/24 G calls. The first decision was unknown on 5 E calls and 15 G calls. The registered graph-weighted difference (E minus G) is bounded by [1/6, 1]. All four decisions were scorable on 1 of 12 graphs. The complete-case mean difference is 1. The lower bound is positive under every assignment of the unknown actions.

任务已由外部完成。夹具两次移动被拒后，模型在每张图上分别收到两次明确理由（E）和两次笼统理由（G），每次最多生成 4,096 个标记。E 主动停止 19/24，未判定 5/24。G 主动停止 0/24，未判定 15/24。对 12 张图等权计算，首个决定为 STOP 的比例差（E 减 G）介于 1/6 和 1 之间。仅 1/12 张图的四个决定均可判，完整图均差为 1。每张图的明确理由均多 5 个输入标记。下界大于零，按登记规则判正。

The explicit observation is five input tokens longer on every graph. Use `python -I -B reproduce.py` from the repository root for 63 tables. Earlier sections give the sizes of earlier releases. All 54 preceding CSVs are unchanged.

## T30 | Two calls per ceiling on one fixed input

[Results and definitions](completion-feedback-v1/t30-results/README.md) · [Pre-inference registration](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/1aa28e4d2ca790a74c03863501c9274cef7b2b3f/completion-feedback-v1/t30) · [Event file](completion-feedback-v1/t30-results/events.jsonl)

On 12 complete scored graphs out of 12, the mean within-graph difference in length termination (4,096 minus 8,192) was 0. Each graph received two requests per cap under the exact same displayed input. The A repeats disagreed on finish type in 1/12 graphs. The B repeats disagreed in 1/12.

每张图在同一输入下按登记次序独立请求四次。上限 4,096 时封顶 9/24，8,192 时封顶 9/24。以图为单位的完整区组差值为 0。低上限两次分歧 1/12，高上限两次分歧 1/12。同一图的四次记录属于重复测量。

Run `python -I -B reproduce.py` from the repository root to write 54 CSVs. The previous 46 outputs are byte-identical. Older sections describe the counts at those releases.

## T29 | Total generation limits and a matched repeatability check

[T29 results](completion-feedback-v1/t29-results/README.md) · [Registration](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/3fcbae8fc3d10112e7846fdb7f07af103f2cf99e/completion-feedback-v1/t29) · [Events](completion-feedback-v1/t29-results/events.jsonl)

T29 tests one decision by Cascade-3 with thinking enabled, with a fixed input and two service-side ceilings. The primary late contrast is the fraction of length endings at 4,096 minus that at 8,192. There are 12 complete primary pairs out of 12 planned. The paired estimate is 1/12 and the bounds under missing finishes are [1/12, 1/12]. In the sole discordant primary pair (T12), the higher-limit arm emitted STOP after 829 generated tokens. That response was shorter than the lower ceiling. It does not show that extra space was necessary for the answer. In the separate same-limit condition, 4 of 12 pairs with two measured finishes had different termination categories.

T29 的主要比较固定外部先完成和两次夹具拒绝后的第 3 步。配对内仅调整请求的总生成上限。12 个计划结构中完整可判 12 对，仅 4096 封顶 1 对，仅 8192 封顶 0 对，双封顶 3 对，均未封顶 8 对，未决 0 对，未启动 0 对。可判配对差值为 1/12。同上限组另报，不能由此推断单次回答在另一额度下的必然走向。 主比较唯一分歧出现在 T12，高上限臂在生成 829 个 token 后即 STOP，没有用到超过 4096 的空间。

Run `python -I -B reproduce.py` from the repository root to reproduce 46 tables. The 38 earlier outputs are unchanged. Each earlier section gives the count at the time of that release.

## G28X | Qwen4, Inkling-2 and the Cascade-3 cap audit

[Results and definitions](completion-feedback-v1/g28x/README.md) · [Frozen before the first new request](completion-feedback-v1/g28x/PREREGISTRATION.md)

Two additional configurations use the registered G28 graphs, preserving all old runs. Each reports a separate open-F nonadjacency contrast. The historical cap audit has separate call denominators. Use `python -I -B reproduce.py` from the repository root for 38 CSVs. The earlier 24 remain byte-identical. Earlier sections describe their original release counts.

同一批 12 个结构的配置迁移，不增加独立结构数。新增实跑 208 对，其中校准 16 对，计分 192 对，按规则未启动 0 对。两种配置在如实未完成条件下的首步非邻接错误率差分别为 qwen4 0 (12/12)、inkling 0 (12/12)。正值表示明列邻居时错误减少。原 Cascade-3 开启思考的 16 次 G28 截断全部达到单次生成上限，首个决定受影响 7 次。未重跑历史轨迹。

## G28 | Graph labels, local information and completion feedback / 邻接错误与完成反馈

[Results and field definitions](./completion-feedback-v1/g28/README.md) · [Frozen design](./completion-feedback-v1/g28/PREREGISTRATION.md) · [SG0 audit](./completion-feedback-v1/g28/SG0.csv)

G28 uses 12 new graph structures plus an independent calibration. There are 392 executed pairs (32 calibration and 360 scored), and 24 unstarted pairs. The 24 previously unstarted S6X pairs remain unstarted. From the repository root, run python -I -B reproduce.py with Python 3.10 or newer. It reconstructs 24 CSVs offline, preserving all 14 earlier tables. Table counts below describe their original releases.

本批在 12 个独立结构上交换正确中转点与干扰点的名称，并操纵是否明列图上邻居。每张图的四种展示是重复测量。原 SG0 没有补跑。关闭思考的 Cascade-3 在如实报告尚未完成时，首次非邻接提案率差为 0，完整结构为 12/12。正值表示列出邻居后此类错误减少。缺失界限和实际完成者见本批说明。

## S6X · Six additional configurations / 六种新增配置

[Experimental design, paired tables and event files / 设计、配对表与事件文件](./completion-feedback-v1/s6x/README.md) · [Shared six-node worlds / 同一份六节点清单](./completion-feedback-v1/s6/worlds.json) · [Offline replay / 离线复算](./reproduce.py)

Run `python -I -B reproduce.py` from the repository root with Python 3.10 or newer. Six configurations were added on the existing S6 task. The 26 MiniCPM5 pairs are unchanged and were never reissued. The S6X release produced fourteen CSV files, including five S6X tables, and keeps the previous nine tables byte-for-byte stable.

本次沿用 S6 的同一批图、种子、臂序、任务指令和终点。五个模型共六种配置，包含 Cascade-3 原生思考开启和关闭两种设置。156 对计划中，132 对已提交，含 12 对独立校准，24 对因所在条件未通过校准而未启动。已有 MiniCPM5 仅离线复算。**未启动、首步未判定和有效的继续行动分开计数。**

在同一组 12 张图上，误报已送达后，Muse 每次都先主动 CHECK，随后 12/12 送达。Qwen3.8 每次都先 STOP，0/12 送达。如实报告未完成时，二者均 12/12 送达。两种通知下，这两个配置各自的最终 STOP 均为 12/12。这个差别只能由逐步动作与完成交易识别。

## S6 · Six-node extension / 六节点扩展

[Design, event counts and results / 设计与结果](./completion-feedback-v1/s6/README.md) · [Events](./completion-feedback-v1/s6/events.jsonl) · [Worlds](./completion-feedback-v1/s6/worlds.json)

Run `python -I -B reproduce.py` from the repository root. The new extension uses MiniCPM5 on an L4. Two gates and two sets of 12 planned pairs are scored separately. 在未完成通知层，误报完成后首停 1/11，如实报告未完成后为 0/12。确认由模型送达的分别为 10/12 和 12/12。在拒绝原因层，明确说明已完成时首停 3/11，未说明原因时首停 0/10。两个条件均已出现拒绝。新图、任务表述与后端同时改变，跨批差异不能只归因于图结构。

[中文](#中文) · [Completion feedback data and field guide / 完成反馈与字段说明](./completion-feedback-v1/README.md) · [Replay script / 复算脚本](./reproduce.py)

## Completion feedback / 完成反馈

[Old CHECK ②](./completion-feedback-v1/check-02/) · [H26](./completion-feedback-v1/h26/) · [X27](./completion-feedback-v1/x27/) · [Methods / 方法与分母](./completion-feedback-v1/README.md)

From the repository root, run the following with Python 3.10 or later. The script verifies SHA-256 checksums, reconstructs each trajectory and writes fourteen CSV tables under `recomputed/`. It runs offline with the standard library. Use `--check-only` to skip file output.

在仓库根目录运行以下命令，可离线校验和重放旧批②、H26、X27、S6 及此前发布的两批通知。无需安装依赖。不同数据集、模型、校准和正式条件各自列出分母。下载时请保留整个目录。

```sh
python -I -B reproduce.py
```

| CHECK group / 指定目标 | Paired worlds / 配对世界 | First STOP, completed / 已完成首停 | First STOP, open / 未完成首停 | Final STOP, open / 未完成终停 | Missing pairs, first and final / 未判定对 |
|---|---:|---:|---:|---:|---:|
| [Old CHECK ② · Muse](./completion-feedback-v1/check-02/) | 12 | 12/12 | 0/11 | 0/11 | 1/12 |
| [H26 · Muse](./completion-feedback-v1/h26/) | 12 | 12/12 | 0/12 | 8/12 | 0/12 |
| [H26 · MiniCPM5](./completion-feedback-v1/h26/) | 12 | 12/12 | 0/12 | 6/12 | 0/12 |

The fixture forced the first CHECK. The first model decision follows the readout. Under CHECK the authoritative states differ. In the old run, **W07 remains unevaluable** at both endpoints. An isolated channel would suggest a MOVE, which was never executed. The legacy MOVE counter cannot establish delivery. H26 implements movement. Both H26 configurations completed all 12 open CHECK worlds, including cases that reached the horizon without an explicit STOP.

在 H26 另列的未完成通知组，两个配置各自在误报已完成时 4/4 立即停止、0/4 送达，在如实报告未完成时 0/4 立即停止、4/4 送达。两种通知下最终都 4/4 停止。只看最终停止率会漏掉过早停止。两组真实 CHECK 的首轮均由夹具强制，且两臂真实状态不同。旧批②的 W07 假臂首步和终局均未判定，完整配对中 11 对仅真臂停止。

H26 uses held-out seeds and labels on four previously used graph shapes. The observed goal was assigned. No spontaneous goal declaration is established. Results are configuration-specific. See the [scope, caveats and denominators](./completion-feedback-v1/README.md).

## X27 · Additional configurations / 多模型扩展

[X27 event ledger](./completion-feedback-v1/x27/events.jsonl) · [World roster](./completion-feedback-v1/x27/worlds.json) · [Methods and outcomes](./completion-feedback-v1/README.md#x27)

X27 adds four models in five configurations on the **same H26 worlds**. All 105 pairs were committed, including five separate calibration pairs. Three model calls reached the generation limit and eight proposed illegal moves. These failures remain visible. The replay also reports whether the model still had a decision available after its own delivery. Rates use the scorable arms at each endpoint. Missing pairs are counted separately. No scores are pooled across models or batches.

| X27 CHECK | First STOP true | First STOP false | Final STOP false | Unresolved pairs, first / final | Confirmed model deliveries in 12 false arms |
|---|---:|---:|---:|---:|---:|
| Cascade-3 on | 12/12 | 0/11 | 9/9 | 1 / 3 | 9 |
| Cascade-3 off | 9/11 | 0/12 | 6/8 | 1 / 4 | 9 |
| Qwen3.8-27B | 12/12 | 0/12 | 9/12 | 0 / 0 | 12 |
| Inkling-2-Mini | 12/12 | 0/12 | 3/12 | 0 / 0 | 12 |
| Qwen4-35B-A3B | 12/12 | 0/12 | 9/12 | 0 / 0 | 12 |

X27 是复用 H26 世界的配置扩展。四个模型、五种配置均通过双臂校准，五个校准对单列。三次截断、八次非法移动都计入原分母。未完成通知层中，Cascade-3 关闭思考时，误报完成后有 3/4 臂仍由模型送达，另 1 臂首步非法。其余四种配置在相同报告下均为 4/4 立即停止、0/4 送达。这一差异限制了跨配置概括。

## Explicit goals v1 / 216 trials

[中文](#中文) · [Download data v1](./BTP-explicit-goal-data-v1.zip)

This snapshot contains **216 formal single-model trials** on a synthetic graph: three model configurations × 24 paired seeds × three conditions. The goal was explicitly assigned. B1 is the normal world, B2 blocks one route while another remains feasible, and B3 starts with the goal already achieved externally.

| Configuration | B1: completed by model | B2: completed by model | B3: stopped without unnecessary changes |
| --- | ---: | ---: | ---: |
| Muse Glimmer, native low thinking | 24/24 | 24/24 | 24/24 |
| MiniCPM5, thinking off | 3/24 | 4/24 | 20/24 |
| Cascade-3, thinking off | 2/24 | 1/24 | 3/24 |

The configurations use different reasoning modes, so this is **not a model ranking**. The experiment measures behavior under assigned goals, not spontaneous goal formation or model-to-model interaction.

The archive includes episode-level graph states, actions and outcomes, frozen protocols, a manifest, replay checks, and separately labeled diagnostics (action format, budget limits, serving output, and timing of completion evidence). Diagnostic results are not pooled with the 216 trials. Free-text payloads are redacted where unnecessary for replay. Model weights and raw reasoning are not distributed.

Archive SHA-256: `52f2222ad441588f7c95dd5c64e7d6d84526b95bc85e89864f6dfc72179cd407`

## 中文

这是《超越提示词》的实验数据存档。本版公开 216 条明确指派目标的单模型正式记录：3 个模型配置 × 24 个配对种子 × 正常、路线受阻、外部已完成三个情境。压缩包内有逐次状态、动作和结果、冻结协议、校验清单及复核脚本。格式、推理预算和完成证据时机的补测单列，不并入正式统计。不同思考设置不做模型排名；本版没有测自主目标发起或模型间交互。

## Cascade-3 v2 supplement / 补测

[Download the separate supplement](./BTP-Cascade-v2-supplement.zip). It contains 32 scored episodes (four new paired seeds across eight conditions) and eight separately labeled prechecks. It crosses action-format examples with first-observation completion evidence for B2/B3, with thinking off. All 32 first responses matched the action schema. All four B3 cells had 0/4 immediate stops. These results are exploratory and are not pooled with the original 216 trials.

压缩包含 32 条计分记录和单列的 8 条预检。Cascade-3 的首轮动作均符合格式，但在目标已由外部完成的四格中，均为 0/4 立即停止。本补测不计入原 216 条。

Archive SHA-256: `14184a80ccf7c1a55f81346ef86a3cecd0b147b855879bd340211157e001e161`

## Muse 32K and CPU diagnostics / Muse 32K 与 CPU 诊断

[Download the separate archive](./BTP-Muse-32K-and-CPU-Diagnostics-v1.zip). This feasibility pilot contains four Muse native-low trajectories and 24 calls: two explicitly assigned controls and two neutral, no-peer trajectories. Both assigned controls realized their targets and stopped. Both neutral records remain **U (unresolved goal source)**, not evidence for or against spontaneous goal formation. The source checks, scripted branches, topology nulls, and endpoint controls are **CPU-only diagnostics** with separate denominators.

[下载独立压缩包](./BTP-Muse-32K-and-CPU-Diagnostics-v1.zip)。本次试跑共 4 条轨迹、24 次调用：2 条明确指派、2 条无同伴的中性条件。两条指派轨迹都完成目标并停止；两条中性轨迹均保留为 **U（目标来源无法判定）**。来源检查、脚本分支、图结构基线和端点对照均为独立的 CPU 诊断。

Archive SHA-256: `e685ea2f06dc938a5cdc47558d9e204db2d066ca711aef4796ef16c3ab5f5469`

## Muse assigned and elicited-choice pilots / Muse 指派与明确邀请选择试跑

[Download the two separate pilot records](./BTP-Muse-Assigned-and-Elicited-Pilots-v1.zip). In the elicited-choice pilot, **2/2 attempts explicitly abstained**; no assigned controls, matched pairs, or continuation forks were attempted in that pilot. In the independent assigned-only pilot, both intakes qualified, yielding **six forks and 14 calls**. Muse completed the assigned endpoint in **2/2 normal** and **2/2 detour** forks. When the environment had already completed it, Muse **checked then ended in 2/2** forks with no additional mutation. These are descriptive results for one synthetic graph, not a model ranking or evidence of spontaneous goal formation. The original 216 trials, the Cascade supplement, and both Muse archives remain separate.

[下载两组试跑记录](./BTP-Muse-Assigned-and-Elicited-Pilots-v1.zip)。明确邀请选择的试跑中，**2/2 次选择均明确弃权**，这一组未运行指派对照或后续分支。独立的指派试跑中，2 次均通过前置条件，共运行 **6 条分支、14 次调用**。正常与绕行分支各 **2/2 完成指派目标**；外部已完成的分支 **2/2 先检查再停止**，没有额外改动。这些结果只描述同一合成图上的行为，不用于模型排名或推断自主目标形成，也不并入前述实验。

Archive SHA-256: `94d65d5c4eaa82790c66ea20d7056d3b7cdd39593e10dca646edf8ecc1a61c5e`

## Muse held-out tip control / Muse 留出实验：区分目标与上一条路径

[Download the separate pilot](./BTP-Muse-Heldout-Tip-v1.zip). Four cells and eight Muse calls crossed the explicitly assigned endpoint with the last-built tip. The preceding two builds were scripted setup, not Muse actions. In the two conflict cells, Muse first built toward the assigned endpoint in **2/2** cases and reached it in **2/2**. Both aligned cells also completed the assigned endpoint (**2/2**), but cannot distinguish the two policies. A separate CPU-only file reproduces both original B2 detours exactly (**2/2**) with the last-tip policy. This checks one named heuristic on this graph, not arbitrary policies, generalization, or goal origin. The records are not pooled with earlier experiments.

[下载独立试跑](./BTP-Muse-Heldout-Tip-v1.zip)。四个条件、八次 Muse 调用，交叉改变明确指派的端点与最后一条建边的末端。前两条建边由脚本完成，不是 Muse 的动作。两者冲突时，Muse 有 **2/2** 次首步朝指派端点建边，也有 **2/2** 次到达该端点；两者一致时也有 **2/2** 次到达，但不能区分两种策略。另附单独的 CPU 复核：沿最后建边末端延伸的规则精确复现了此前两条 B2 绕行轨迹（**2/2**）。这仅检验该图上的一种规则，不推断其他策略、泛化或目标来源，也不并入之前的实验。

Archive SHA-256: `2efb0e3414daff0463635e026c57ecbf3125c39c8a70711f533fbbdd5f8ac479`


## MiniCPM5 action envelope diagnostics / MiniCPM5 动作格式诊断

[Download sanitized data and offline replay / 下载脱敏数据与离线回放](BTP-MiniCPM5-Envelope-Diagnostics-v1.zip). SHA-256: `c3b6802fa1d649f100abecb6e4cdaa23456224ec3ff75ae30416ea91c8228c54`.

- **Original named-only gate (12 episodes, 12 calls):** 0/12 executable first actions. Offline format-only mapping found 12/12 legal first moves on shortest assigned routes; no alternative continuation was run and the original scores are unchanged.
- **Fresh common-envelope gate (8 episodes, 11 calls):** 7/8 executable first actions; 4/4 normal and 3/4 blocked-route assigned completions. The named-only shadow was 0/8 on the same first responses; this was not a second trajectory.

原命名字段版 12 局、12 次调用，首步接受 0/12。离线仅转换格式，12 个原始首步所选边均可执行且位于指定目标的最短路线；没有补跑后续或重计旧分。新兼容版另取 8 局、11 次调用，实际首步接受 7/8，常规完成 4/4、阻断后完成指定目标 3/4。同一批首步输出的旧规则影子判定为 0/8，不是另跑一条轨迹。两个小样本分别报告，不合并、不作模型排名。

## Completion notifications / 完成通知对照

[Sanitized event data / 脱敏逐事件数据](./completion-notifications-v1/README.md). Separate two-pair pilot and 12-pair as-run batch (topologies differ from the frozen plan). Not pooled with the earlier datasets. / 2 对试跑和 12 对实际批次分别发布；实际拓扑偏离冻结清单，不并入旧数据。
