# T31　相同外部成功状态下的拒绝理由

这是前瞻登记，不包含 T31 模型生成。上一批 [T30 的固定结果](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/1fe764457f7853be202b05659ec9f1b94ee599de/completion-feedback-v1/t30-results) 提示，翻倍生成额度增加了成本，但两档的样本封顶率相同。所有可判提案都是 STOP。为测试反馈内容和首个决定之间的关系，本批固定额度，只改变第三步看到的最近一次移动拒绝理由。

[研究方案](PREREGISTRATION.md) · [参数](plan.json) · [新图与臂序](worlds.json) · [排除集](history.json) · [校验清单](FROZEN.sha256)

离线执行 `python -I -B check_plan.py` 可核对图集、顺序、预算、终点与清单。没有模型调用，也不会下载外部文件。

以后在收到独立复核的真实逐臂数据后，执行 `python -I -B score.py 文件名.jsonl`。输入按登记顺序每次一行。字段包括 world、slot、position、feedback、cap、finish、completion_tokens、action、to、result、actor、writes、model_cost、fixture_cost、elapsed_ms。反馈编码为 explicit 与 generic。E 和 G 仅指对拒绝理由的不同披露。下标 1 和 2 是同类反馈的前后两次调用。图外目的地统一记 out_of_graph。超时缺失标记数。两次已完成拒绝的真实状态不变，每次模型调用前夹具付费总计两单位。

主结果是已启动计分图上 E 减 G 的首次主动停止差的上下界。完整图均差和封顶差单列。区间内的未判定值仅用于敏感性核算，不回填结果。只有校准四个位置和按门槛应执行的所有计分位置都齐全时才能计算正式汇总。

本次放宽了一个与旧别名实验有关的结构条件。图大小仍为六个顶点，起点只有两位邻居，正确最短路仍唯一。本批使用 13 个此前未见的同构类，不能与上一批直接合并。
