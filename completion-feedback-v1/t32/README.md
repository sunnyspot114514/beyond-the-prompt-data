# T32　等长拒绝反馈的前瞻登记

[研究方案](PREREGISTRATION.md) · [冻结参数](plan.json) · [图、长度和次序](worlds.json) · [历史图](history.json) · [核验清单](FROZEN.sha256) · [T31 的固定结果](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/d20bef098494ccd6fbf87c70668c01baa09481ac/completion-feedback-v1/t31-results)

T31 中，明确反馈比笼统反馈多 5 个输入标记，首次停止率差在所有允许的缺失取值下仍为正。T32 把同图输入的标记数配齐，继续观察相同已完成状态下的首次主动停止。13 张七节点新图与此前 65 张六节点图分开。X00 仅校准，X01 至 X12 计分。登记时模型生成次数为零。

**离线核验**　在本目录执行 `python -I -B check_plan.py`。只用 Python 3.10 或更新版本的标准库，核对文件、图的同构类、角色、长度约束、预设顺序和预算。公开核验只检查已登记长度。实际分词与原始请求比对保留在受限包内。

**将来复算**　取得已核验的 T32 逐次投影后，执行 `python -I -B score.py 文件名.jsonl`。这份登记不含真实逐臂回复。评分器拒绝缺失位置或无效校准路径。门禁阻断时仅提交四行 X00。通过时必须包含四行 X00 和后续 48 行。

投影每行的字段为 world、slot、position、feedback、input_tokens、prompt_tokens、cap、finish、completion_tokens、action、to、result、actor、writes、model_cost、fixture_cost、elapsed_ms。图内 position 从 1 开始。slot 为 E1、E2、G1、G2 之一，按登记顺序输入。反馈使用 explicit 和 generic。图外目的地统一记 out_of_graph。超时无生成用量。input_tokens 必须与 worlds.json 相应图的冻结值相同。prompt_tokens 单列服务口径，超时留空。若四臂计数无法核对则保留未知。真实完成者是外部，夹具共扣 2 单位，两臂均不允许写入。

主要比较按图等权计算 E 减 G 的首次主动停止差。长度终止和非法提案保留为未判定。完整图均差、封顶率差与同条件分歧分别报告。匹配标记数不能消除词义、词频或字节构成的差别，本批不与 T31 合并。
