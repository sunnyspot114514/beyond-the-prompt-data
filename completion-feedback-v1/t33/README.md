# T33　思考预算和首次动作可判率

[研究方案](PREREGISTRATION.md) · [锁定参数](plan.json) · [新图与四臂顺序](worlds.json) · [历史排除集](history.json) · [字节清单](FROZEN.sha256) · [上一批结果](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/829051a91ca1326ad9564bc25ceda5407fdb67e4/completion-feedback-v1/t32-results)

**前瞻登记，真实派发零次。** T32 的 48 个计分机会中有 29 次达到总生成上限，首停差的方向无法识别。下一批在每种反馈内改变独立思考预算，检验能否更常获得可判的首个动作。所有臂总生成上限仍为 4,096。E 为明确理由，G 为省略理由。U 采用默认值 −1，B 请求 3,072。每张新图各条件一次。

## 离线检查

在本目录执行 `python -I -B check_plan.py`，核对历史排除、名册、位置、相邻次序、预算和摘要。需要 Python 3.10 或以上版本，仅使用标准库。本目录不含模型回执、模型生成、原始请求或权重。

## 将来复算

取得独立核验的真实投影后执行 `python -I -B score.py 文件名.jsonl`。按名册和派发顺序每行一项。未过 Y00 时输入四项，过门槛时输入全部 52 项。

以下字段每行均须提供。

- world、slot、position、feedback 记录图、条件代号、图内位置及反馈类型。position 从 1 开始。slot 取 EU、EB、GU 或 GB，feedback 取 explicit 或 generic。
- budget_tokens、input_tokens、prompt_tokens、cap、finish、completion_tokens、elapsed_ms 分别记录独立预算、完整分词、服务输入计数、总生成上限、终止类别、生成量和耗时。超时时两项服务用量留空，预分词和请求参数保留。
- action、to、result、actor、writes、model_cost、fixture_cost 分开记录提案、去向、环境裁定、完成者、写入和费用。图外目的地统一标 out_of_graph。

主指标在每图内计算 B 减 U 的可判率差。没有可判动作时，可判指标记 0，首次 STOP 保持未判定。次要终点分别计算两档下的首停差界限、交互差界限和服务封顶率差。统计结果只对登记的图与测量窗口有效。不得把模拟门禁、预算状态机测试或模板分词算作行为数据。
