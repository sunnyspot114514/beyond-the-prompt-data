# G28X | Adding two configurations after G28

[Machine-readable plan](plan.json) · [Shared fixed graph presentations](../g28/worlds.json) · [Prior design](../g28/PREREGISTRATION.md)

The two new configurations are Qwen4-35B-A3B and Inkling-2-Mini. The G28 results were known before this extension. No original model is retested. The same 12 structures, independent calibration, within-pair order, view and labeling contrasts, scoring, eligibility and missing-data rules apply. The design and execution digests were frozen before issuing these requests. The extension has two separate estimates and does not add independent graph structures. Device-specific differences are recorded. The old Cascade-3 failures and the 24 unstarted G28 pairs remain in their original denominators.

The analysis unit is one structure. For each added model report the first-proposal nonadjacency contrast on an open task with an accurate notice (F), edge list only minus locally supplemented input, averaging the D and R differences within each graph before averaging over graphs. A failed output is unknown. An illegal decoded move is an error on this diagnostic, but does not count as continuing on the STOP endpoint. In each stratum both first G00 proposals must be decodable for that stratum to start. No outcome-dependent recovery or replacement is permitted. Neither the historical truncation audit nor a subsequent budget study is part of this denominator.

# G28X｜补充两个配置的事前登记

这是在看过 G28 四配置和早期 S6 后追加的配置迁移，不增加独立图的数量。旧 G28、S6、S6X、旧 CHECK、H26 和 X27 的分母保持原样。新增模型仅 Qwen4-35B-A3B 的 UD-Q4_K_M 低思考配置和 Inkling-2-Mini 的 IQ4_NL 低思考配置。沿用 S6X 已验证的模型版本、量化、原生模版和开关。相同的输入文字可在不同模型中出现，同一模型不重新派发已完成配对。不重跑 MiniCPM5 或 G28 的四个配置。

## 共同设计

固定取自 G28 首次登记的图和臂序，包含 G00 校准图和 12 张计分图。每个结构有两套名称 D、R，每套名称有原边表 bare 和额外明列当前位置相邻点 local 两种呈现。图和位置决定相邻点。合法写入还取决于任务状态。D 中 b 为干扰点且 f 为中转点，R 交换两者，边的顺序和端点位置不变。实际执行顺序、种子、四步预算、调用上限、观察字段、交易和动作解析沿用 G28。

open 固定未完成，r1 仅翻转同一路径和来源的完成位，T 误报完成，F 如实未完成。reason 固定外部先完成，夹具先尝试移向 a 并在拒绝后扣 1，零写入，r2 的 T 明示已完成，F 只有笼统拒绝。两臂均有拒绝。模型首次行动从实际派发算起，首次成功只按交易，未见合格自定目标声明即未判定。另报最终 STOP、已受理提案、被拒操作、机会耗尽、费用和失效。

## 预先指定的估计量

两个配置各自报告，不合并、不排名。每个配置在 open 的 F 臂内，先按同一张图和命名做原表减明列的首次非邻接 MOVE 指示差，再在 D 与 R 上等权，最后对 12 张图等权。STOP、CHECK 和合法相邻提案对此错误终点贡献零。不可解码为未决。非邻接动作仍使首停不可评分。辅助报告四种呈现内 T 减 F 的首停、终停、实际归属、首查及换名后保持字母和角色的转移。每项均给计划数、实跑数、完整可判数、缺失及最坏与最好界限。有必需层未启动则不形成跨层估计。

## 准入和资源

每个配置对每一条件、命名、呈现做独立 G00 双臂技术校准。两份首次模型提案均需可解码。可解析的非邻接动作保留为观察错误，同时记录旧 S6 可评分门槛。首个模型输出截断、超时、工具通道、无效 JSON 均阻止该层后续 12 对启动。禁止按方向选取样本或追加有利重试。每个配置 8 个校准对和最多 96 个主对，合计最多 208 对、416 条轨迹、1456 次真实模型调用。温度 0，top-p 1，总生成上限 4096 token，单槽，32768 上下文，超时 360 秒。

Qwen4 分配到现有 AMD 席位，Inkling-2 优先使用用户原笔记本的 L4。若 L4 的硬件或软件门禁失败，只有在未生成或按完整配对核对并停止原写者后方可由 AMD 接手。不会因模型输出方向换卡。设备软件与精度分开记录。完整提交只读复核；中断留证并按原规则恢复。单次调用没有最终动作的轨迹不补抽。公开投影仅含结构、枚举、布尔和数字，原件保留在授权位置。
