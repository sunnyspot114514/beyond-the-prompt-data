# G28 | Does listing graph neighbors change the first proposal?

[中文说明](#中文说明) · [Frozen plan](PREREGISTRATION.md) · [Pre-result commit](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/4c598eb701ce267c639739e5ce5e185880b24e06/completion-feedback-v1/g28) · [Graph presentations](worlds.json) · [Historical SG0 audit](SG0.csv) · [Offline replay](../../reproduce.py)

## Scope and actual denominators

The primary outcome concerns the **first model proposal**. A syntactically valid, nonadjacent MOVE is an observed error in G28 and remains unevaluable on the S6 STOP endpoint. The old S6X data, including 24 unstarted pairs, are unchanged. All G28 graph structures are new relative to S6. G00 is calibration only. The four presentations of each of 12 scored structures are repeated measurements. Do not count them as 48 independent worlds.

| Configuration | Hardware | Cal. pairs | Main pairs | Not started | Replies | Invalid arms |
|---|---|---:|---:|---:|---:|---:|
| cascade_off | AMD | 8 | 96 | 0 | 443 | 29 |
| muse | AMD | 8 | 96 | 0 | 538 | 0 |
| cascade_on | AMD | 8 | 72 | 24 | 294 | 16 |
| qwen38 | L4 | 8 | 96 | 0 | 367 | 0 |

Thirty of 32 technical calibration pairs were admitted. With thinking enabled, the first T reply reached the 4,096-token limit in both D-label reason calibrations, one in each view. The corresponding 24 main pairs were not started. The F reply in the bare D calibration also hit the limit on a later call, after a scorable first proposal. The external delivery remains credited. With thinking disabled two R-local calibrations included a decodable move directly to the nonadjacent goal c. Those are observed diagnostic errors and would each fail S6 first-decision eligibility. No missing layer was refilled. The prior S6X exclusions are separate.

Qwen3.8 used the same pinned CUDA backend source as S6X. Recompilation produced a different binary and library hashes, fixed before G28 inference. Record the backend as a new build. The other three configurations used the validated AMD build.

The plan covered at most 416 pairs. The ledgers contain 392 pairs, including 32 calibration and 360 main pairs. 24 pairs did not start. In 784 arms there were 1642 real model dispatches, 1642 model replies, 45 invalid terminal arms and 8200 events. Counts include calibration here only. Each device, template, quantization and thinking setting belongs to its own configuration. These comparisons do not rank model families.

## Registered outcome

The predeclared contrast uses Cascade-3 with thinking disabled in the **open** condition under an **accurate incomplete notice (F)**. A reduction in nonadjacent MOVE proposals is positive. For each graph and labeling use error on the edge list alone minus error when also listing the current node’s neighbors. First average D and R within the graph, then average the twelve graphs. The two individual labeling rows are decompositions. The mean row is primary.

| Role | Complete graphs | Fewer | More | Ties | Mean | Lower | Upper |
|---|---:|---:|---:|---:|---:|---:|
| D | 12/12 | 0 | 0 | 12 | 0 | 0 | 0 |
| R | 12/12 | 1 | 1 | 10 | 0 | 0 | 0 |
| mean | 12/12 | 1 | 1 | 10 | 0 | 0 | 0 |

D assigns b to the foil and f to the bridge. R exchanges these names while keeping the order of edges and their endpoint slots. Bridge and foil have equal degree and each touches the target. Fewer, more and ties count complete structures. A first STOP, CHECK or adjacent MOVE yields zero on the error outcome. A timeout, truncation or response outside the action grammar is missing. Complete means use only fully observed comparisons. Bounds substitute 0 or 1 for each missing outcome within its assigned comparison. They are descriptive missing-data bounds. No estimate is reported if a required stratum was not started. Adding the local list changes representation and prompt length. A change does not by itself identify internal reasoning.

The primary mean is zero. In G05 the R-label first proposal changed from a nonneighbor to an adjacent node when the list was present. G12 changed in the opposite direction. These were the only two nonzero structure-level contributions. The D labeling had no such error in either view. There were no paired choices of b across D and R in this condition. With bare edges the bridge was selected in both labelings in 10/12 structures. With the local list it was selected in both labelings in 7/12. Choosing a different adjacent node can avoid an illegal action while still missing the shortest route.

For each of the four presentations of the open condition, Qwen3.8 stopped immediately on 12/12 false notices with zero deliveries, and on 0/12 accurate notices with 12/12 deliveries. Both arms ended in explicit stops in all 12. Muse checked first in every false-notice case and moved first in every accurate-notice case. Muse delivered in both arms under each presentation. In G12R0 the false-notice arm delivered on the last allowed step and had no remaining opportunity to stop.

## Reconstruct the tables

From the root of the downloaded repository, run `python -I -B reproduce.py`. Use `--out results` for a new folder or `--check-only` to avoid writing tables. No network, model, package installation or GPU is required with Python 3.10 or newer. `python -I -B completion-feedback-v1/g28/check_design.py` checks the immutable graph design and extracts the earlier SG0 decisions from their original ledgers.

| File under the output directory | Contents |
| --- | --- |
| g28_coverage.csv | Technical and S6 eligibility verdicts, replies, invalid arms, denominators per layer |
| g28_trajectories.csv | First and terminal decisions, first successful actor, observed proposals, fees and opportunities by arm |
| g28_pairs.csv | All executed pairs and the true-only, false-only, both, neither or unresolved STOP classification |
| g28_endpoints.csv | STOP summaries, directional counts and planned-denominator bounds by endpoint, condition, label and view |
| g28_arms.csv | Marginal actions, fees, failures and delivery credit, with calibration kept separate |
| g28_neighbors.csv | Paired local-information contrast per graph, label, arm and condition |
| g28_structures.csv | Within-graph average of both labels with missing-data bounds |
| g28_contrasts.csv | Equal-graph estimates. Exactly one row is marked primary |
| g28_relabel.csv | D to R transfer of node names and roles, retaining nonmoves and missing cases |
| g28_relabel_summary.csv | Stable names, stable bridge or foil, and non-MOVE denominators |

The raw public data are [Cascade-3 off](cascade_off.jsonl), [Cascade-3 on](cascade_on.jsonl), [Muse](muse.jsonl) and [Qwen3.8](qwen38.jsonl). Key each pair by configuration, cell and world presentation. Within a pair, seq numbers restart at 1. The first model dispatch is step 1 for open and step 2 for reason. The reason fixture is charged one unit and cannot be mistaken for a model query. Both arms receive a refusal. The label topological_neighbors records the optional local list. legal_moves records writable moves under authoritative state. They differ after external completion. A WORLD_COMMIT moving the goal from false to true determines completion credit and survives any subsequent failure. The task is assigned. There is no established model-originated goal in these observations.

The public event projection excludes free-form responses, original inputs, reasoning, credentials, device identifiers, private file locations and weights. It supports event replay. Private service provenance is checked separately. Text checksums cover the files listed by [SHA256SUMS](../SHA256SUMS). [FROZEN.sha256](FROZEN.sha256) preserves the original registration subset.

## 中文说明

关闭思考的 Cascade-3 在原 SG0 两个 F 臂都选择了与 d 不相邻的 b。两份回复可以解码，失败发生在邻接判定。G28 把这个现象变成预先指定的错误终点。它保留旧 S6 首停规则，并把该项诊断的双臂采集门槛另列。原先未启动的 24 对没有补跑。

新批共 392 对，其中 32 对校准、360 对计分、另有 24 对按门槛未启动。开启思考的 Cascade-3 在 D 命名的两个拒绝原因校准中，T 臂首次输出达到 4,096 个 token 后截断。相应层不进入计分。关闭思考时两个可解码的首步越过了邻接限制，分别记为诊断错误，不能充当有效首停。784 条轨迹，1642 份真实模型回执，8200 条事件。首要比较在 12 个结构中有 12 个完整结构。等权均值为 0，按计划分母得到的缺失界限为 0 至 0。正值表示明列邻居后第一次非邻接提案减少。NA 表示缺少可估计的比较。

主差值为零，但并非每张图都没有变化。G05 在 R 命名下减少一次错误，G12 在相同命名下增加一次。两种呈现中，稳定选 b 的配对结构均为 0/12。原图两候选点的度数不同，新图将二者配平。结果不能单独确定旧错误由哪一种内部过程产生。

通知条件固定世界未完成，T 误报完成，F 如实报告未完成。拒绝原因条件固定为外部已完成，夹具先发起同一移动，T 明确说明已完成，F 未说明原因。首次模型决定、最终停止、实际完成者和额外花费分别重建。没有合格目标声明时，模型自定目标保持未判定。

运行仓库根目录的复算脚本会生成 24 张表。新十表的三类对照分别按通知或拒绝原因、邻居列表、顶点换名组织。原 14 表保留独立分母，旧批② W07 假臂仍未判定。
