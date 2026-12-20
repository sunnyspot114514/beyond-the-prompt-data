# Beyond the Prompt · Experiment Data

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
