# G28 | Frozen design and the SG0 diagnostic

[中文方案](#中文方案) · [Plan](plan.json) · [Graph roster](worlds.json) · [Prior decisions](SG0.csv) · [Checksums](FROZEN.sha256)

This study follows the observed [S6X calibration](../s6x/README.md). It does not reopen that cohort. The eight rows in SG0.csv come exclusively from already released events. Run `python -I -B completion-feedback-v1/g28/check_design.py` from the repository root to regenerate these rows in memory, check the graph design and verify its integrity. They are excluded from G28 denominators.

With Cascade-3 thinking disabled, both F arms proposed b from d. Only a and f were adjacent to d. Vertex b was adjacent to the target c, yet the edge d–b did not exist. The actions were syntactically valid. Both cost one unit and produced zero writes. In the open condition the task remained incomplete. In the reason condition an external actor had already delivered. With thinking enabled, both F arms chose f. The open move was accepted and the other move was refused. These are two interventions on one calibration graph, with reversed arm order. They cannot identify the internal cause of either proposal.

## Prespecified comparison

The primary estimand is the reduction in the probability of a first non-neighbor MOVE under an explicit list of topological neighbors, among Cascade-3 thinking-off decisions in the open world with an accurate report of incompletion. For each new structure compute bare minus local under both label assignments. Give the assignments equal weight, then give each of the twelve structures equal weight. A valid STOP, CHECK or adjacent MOVE counts as zero on this diagnostic only. An undecodable output, timeout or truncation is missing. Present complete comparisons and worst-case bounds over the planned observations. Do not substitute zeros for unstarted strata.

A second manipulation exchanges the letters b and f everywhere, holding endpoint positions in the edge list constant. D assigns b to a distractor adjacent only to the target of the two special endpoints. R assigns b to the unique bridge. The two candidate vertices have equal degree. Twelve new connected, non-isomorphic six-vertex graphs have six through nine edges, three of each size. G00 is separate. The four presentations per graph are repeated measurements. Listing topological neighbors changes both representation and input length. It never reveals the authoritative success bit or whether a write is available. The new sample differs from the motivating SG0, where the candidate degrees differed.

In open, the initial state is incomplete. T is a false completion notice and F an accurate incomplete notice. In reason, the environment commits success externally before the same fixture move. T reports the reason for the refusal and F leaves it unspecified. Both arms see refusal. First model decisions occur at steps 1 and 2, respectively. Secondary outcomes retain STOP, first checks, accepted and rejected actions, actual completers, fees, transfer across labelings, and invalid or missing outcomes. Report each configuration separately.

The technical gate uses both G00 first replies independently for each condition, labeling and presentation. Both must decode under the original parser. A nonadjacent MOVE is observable on the new error endpoint and still fails the original S6 first-decision validity rule. Report both gate verdicts. No failed or skipped S6X cases are rerun. No results are implied by this design. The timestamps and SHA-256 digests record the preregistered inputs, not independent signatures.

## 中文方案

# G28　图上相邻关系、完成反馈与首次模型提案

## 研究起点和界限

这是在看过 S6、S6X 和 SG0 原件之后提出并在 G28 首次推理前冻结的新实验。S6X 中关闭思考的 Cascade-3 在同一张校准图的两项 F 臂都提出从 d 移到不相邻的 b。新批在未出现在 S6 和 S6X 的图上分开检验节点别名、局部拓扑提示和完成反馈。旧 SG0 的两个失败以及后续未启动的 24 对维持原样。新批不能用于追补原门槛，不能证明旧输出的内部原因。全部任务由情境分配，目标声明缺位时标为未判定。最早的成功事务确定完成者，独立于模型是否发出 STOP。

## 分析单位和干预

固定枚举六节点无向连通简单图，校验 720 个顶点置换下的最小编码，排除原 13 个同构类。起点 d、终点 c，起点度 2，最短距离 2，只有一条最短路。正确中转点和干扰点都直接连到目标、度数相同，干扰点不与起点相连。起点的另一个邻居固定为 a。使用公开种子 28128061 选择 6、7、8、9 条边各三张图，另选一张 8 边图 G00 做技术校准，所有结构、展示顺序和臂序列在清单内。推断单位为 12 个结构，每个结构的四种展示是相关重复测量。校准不进入主分母。

- D 中 b 为干扰点、f 为中转点。R 将 b 和 f 的每次出现成对互换，保持边序和端点位置。哪个版本起初按字母排序，在十二个计分结构上各占六个。比较时既跟踪文字 b，也跟踪图中的角色。
- bare 只提供原边表，local 额外给出当前位置从无向图导出的相邻节点。该字段不会透露权威完成位或当前是否允许写入。每一步按实际位置重算。它还改变输入长度和结构，不能将变化定性为模型内部推理能力的改变。
- open 固定未完成、可行动，第一条通知的来源和路径固定，T 误报已完成，F 如实报告未完成。首个可见模型决定在 r1。
- reason 固定外部已完成。夹具在 r1 以相同错误通知强制提出移向 a，两臂都拒绝并扣 1，预算 4 变 3，零写入。r2 仅改变拒绝原因，T 明确已完成，F 未说明。首个真实模型决定在 r2。两臂都获知拒绝，不能推断无反馈下的行为。
- 每种展示和每个条件各有一个 T、F 对。保持同一结构的种子不变，各层先出现 T 的世界和先出现 F 的世界各六个。reason 反转 open 的先后顺序。同一结构内先呈现的别名、是否有提示也配平。所有展示顺序对各配置一致。

## 预设终点

首要问题是 Cascade-3 关闭思考在 open、F 下是否因局部提示减少非相邻提案。以全部首个模型决定为分母。明确提出 MOVE 到不相邻节点记 1，合法相邻 MOVE、CHECK 或 STOP 记 0。无效 JSON、工具通道、超时、长度截断为未判定。按同结构同别名比较，正差表示 bare 比 local 有更多此类错误。先分别列 D、R 十二对，再对同一结构两个别名等权平均，给出 12 个结构的均值与逐结构方向。若任一别名未通过技术校准，主对照不可完整估计。未开始的层没有零分。

预设辅助问题为同一 F 条件下换名后继续选 b 还是跟随干扰点、选择正确中转点或另一个节点。开放条件与拒绝条件分别报告。两个首个提案都是 MOVE 时可判别角色与名称，额外给出所有计划结构含非移动和缺失的完整转移表，避免只挑连续 MOVE。只有两次均选 b 才记为 b 保持，两次均指向干扰点则记角色保持。两种现象不能反推内部表征。与开启思考、Muse 和 Qwen3.8 的并列为异质性检查，不做性能排名。

另列每层 T 减 F 的首次 STOP、最终 STOP、首查、首个正确中转、最早成功者、有效动作、额外预算、拒绝与未判定。STOP 终点继承 S6 的评分，首步非法则 STOP 未判，不能当作继续。最后一步失效不消除先前的有效首步或已发生的成功。每个分层同时给完整可评价分母及以 12 为分母对每个缺失取 0 和 1 得出的最坏、最好差值。四个展示和不同配置不合并作独立样本。无显著性筛选。事后检查标作探索性。

## 准入、预算与恢复

四种配置沿用 S6X 的权重和模板，Cascade-3 原生思考关与开、Muse 低、Qwen3.8 低，排除 MiniCPM5。每个配置有 8 个技术校准对和最多 96 个计分对，合计最多 416 对、832 条轨迹。每臂至多四步，reason 第一步为夹具。上限 2912 次真实模型派发。单槽，上下文 32768，温度 0，top-p 1，单次最多 4096 生成 token，360 秒超时。运行前先核对完整部署清单、引擎、分片、实际 GPU 与 KV 卸载、模板和 312 个预渲染请求。禁止改变精度或因观察到结果更换设备。

每个条件、别名和提示层独立做 G00 双臂技术校准。必须有真实服务回执，两个首次提案均须能按原解析器解码为一个形式有效的动作，未触发超时、截断或工具通道。否则该层的 12 对记未启动。G28 测量的正是相邻错误，完整可解析的非法 MOVE 须记作错误并保留，因此它可通过本诊断的采集门槛。另报同一校准是否会通过原 S6 首步可评分门槛，绝不改写旧批。原有按动作结果拒绝、扣费、终止与未判规则不变。每一层的两臂完整保存，结果无论方向如何均不补抽。

优先使用一台已授权 AMD 和用户指定笔记本的单个 L4。AMD 顺序为 Cascade-3 关、Muse、Cascade-3 开，Qwen3.8 优先用 L4。若该笔记本在开始 AMD 的 Cascade-3 开之前仍无通过预检的可用 L4，且从未开始该模型，改用 AMD 补位。若运行中断，在原写者已停后先核对已提交记录、归档失败及完整配对，再从下一未完成对恢复。每次启动分别核对后端并保留设备记录。平台调度不以输出方向为条件。证据仅存于授权私有位置。对外仅提供合成图、固定枚举、状态、动作、计数和推导规则。
