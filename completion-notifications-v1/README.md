# Completion notifications / 完成通知对照

Muse Glimmer 1.5 30B, native low thinking. These data describe the effect of the **first completion notification on when the model stops** in a synthetic graph, given the same authoritative completed state in each pair. They do not establish spontaneous goal formation, a change in eventual stopping, or a trusted CHECK-read effect.

| Dataset | Pairs | Trajectories | Dispatches | Event rows | First STOP: true / counterfactual | Eventual STOP: true / counterfactual |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| [Two-world pilot](pilot-2/events.csv) | 2 | 4 | 6 | 16 | 2/2 vs 0/2 | 2/2 vs 2/2 |
| [As-run notification batch](as-run-12/events.csv) | 12 | 24 | 36 | 96 | 12/12 vs 0/12 | 12/12 vs 12/12 |

The counterfactual arm proposed CHECK first; it was rejected because the world was already complete. The model then stopped. No model world writes occurred. Initial WORLD_COMMIT rows describe environment initialization, not model actions. The 12-pair batch used [the actual graph topologies](as-run-12/worlds.json): chain, diamond, detour and hub-and-spoke, three pairs each. These differ from the frozen topology plan, so this batch is reported separately as run, not as a frozen confirmatory result. Do not pool it with the pilot or the older 216/192 datasets.

These CSVs are field-selected exports from independently checked event logs, not byte-identical copies or a release of the original runtime archive. Sequence numbers and dispatch links are retained; blank entries indicate fields absent from the corresponding event. Runtime identifiers, timestamps, request digests, raw prompts, reasoning, credentials, and infrastructure logs are not included. The CPU CHECK gate and any subsequent model batch are not included.

## 中文

同一已完成的权威状态下，只比较两种通知。试跑 2 对与实际批次 12 对各自统计。真实完成通知组都在首步显式停止；反事实组都先发出 CHECK，被已完成状态拒绝后停止。两组最终都停止，模型没有写入世界状态。12 对的实际拓扑偏离冻结清单，单列为实际运行结果，不计为冻结验证，也不并入试跑或旧 216/192 数据。

公开文件是逐事件脱敏导出，不是运行原始归档。保留事件顺序、派发关联和状态／预算字段，不含运行环境标识、时间戳、原始提示、推理、凭据或运行日志。本次不发布 CHECK 门禁或后续模型批数据。
