# T30　同输入、双上限、各重复两次

这是分析前冻结的后续实验方案，未执行模型生成。[研究依据](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/6eca8c88895be5d2f33d5f68dca02b643607060f/completion-feedback-v1/t29-results)来源于上一批 T29。T30 的图、条件和测量单位单列。

[登记正文](PREREGISTRATION.md) · [固定参数](plan.json) · [13 个新区组](worlds.json) · [排除的历次图结构](history.json) · [校验清单](FROZEN.sha256)

在本目录运行 `python -I -B check_plan.py` 可独立复核图结构、排除集、顺序、臂序配平、上限和完整性。脚本不会联网或启动模型。

`score.py` 为计分实现，输入是经逐事件核对的分臂 JSONL 投影，顺序与 worlds.json 完全相同。尚无 T30 真实投影。校准四次中有未识别终止类别时，仅允许读取四个校准位置。其余情况必须全部 52 个位置齐备，否则拒绝将中间结果汇总成正式估计。未产生有效动作与未测得长度类别有不同的分母。

| 字段 | 含义 |
|---|---|
| world、slot、position、cap | 新图、同额度内的重复编号、图内实际派发序号与总生成上限 |
| finish、completion_tokens、elapsed_ms | 服务结束类别、生成量及毫秒。超时无计数 |
| action、to、result | 固定类别提案、移动顶点和结局。图外目标统一记 out_of_graph。未解析时动作为空 |
| actor、writes、model_cost、fixture_cost | 首次完成主体、写入数、模型费用和夹具费用 |

终止类别取 stop、length、timeout、other。图内四臂都出自同一个权威已完成状态，每次都置回相同决策点，不在试验臂之间共享生成内容。每图最大 24,576 个生成标记。完成归属、模型对给定目标的动作、自定目标与结束行为分开解释。
