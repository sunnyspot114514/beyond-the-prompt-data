# T33 | Action observability under two reasoning allocations

[Registration](https://github.com/sunnyspot114514/beyond-the-prompt-data/tree/8e90daaddc68a6fd5855d117223baee5ab849bd4/completion-feedback-v1/t33) · [Protocol](../t33/PREREGISTRATION.md) · [Graphs with orders](../t33/worlds.json) · [Events](events.jsonl) · [Score inputs](slots.jsonl) · [Replay](../../reproduce.py)

With a total generation cap of 4,096, Cascade-3 produced scorable first actions in 24/24 calls under a requested 3,072-token reasoning limit (B) and 7/24 calls under the default (U). The registered graph-weighted difference, B minus U, was 17/24 (+70.8 percentage points).

在 12 张七节点图上，固定总生成上限 4,096。请求独立思考上限 3,072 时，24 次中有 24 次动作可判。默认档 24 次中有 7 次可判。按图等权的可判率差为 17/24（+70.8 个百分点）。

## What the study measures

The goal is prescribed. The environment records an external completion before two scripted refusals. At the third step the model gets one decision opportunity, with two budget units left and no legal state writes. The first success is never credited to a later model proposal. No qualifying self-originated declaration is established.

Each graph crosses explicit (E) and generic (G) disclosure with a default (U) or bounded (B) independent reasoning budget. All four conditions keep thinking enabled. U uses the original service default of −1. B requests 3,072. Both share the same total cap, fixed prompts within disclosure and identical rendered token counts within a graph. This tests assigned settings. A token count alone cannot certify an internal transition or a hidden intention.

Calibration Y00 used EB GU EU GB. The observed service categories were stop / length / stop / stop. Calibration is excluded from the endpoints. Including calibration there were 13 attempts, 52 dispatches, 52 replies, 0 timeouts and 416 events.

## Outcome rules

The primary contrast is the mean of (EB + GB − EU − GU) / 2 over the 12 scored graphs using the indicator for an interpretable first proposal. STOP, CHECK and moves to neighbors count as scorable, including refused neighbor moves. Length endings, timeouts, invalid outputs, illegal moves and other service endings give zero for scorability. They remain unknown for STOP.

For the secondary first STOP outcomes, E minus G is calculated separately under U and B. The interaction subtracts the U contrast from the B contrast. Unknown decisions take both extreme values when deriving bounds. These intervals describe missing outcomes on the selected graphs. They do not quantify sampling uncertainty.

| Contrast | Primary | Graphs | Complete | Low | High | Complete-case mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| scorable_B_minus_U | True | 12 | 12 | 17/24 | 17/24 | 17/24 |
| first_E_minus_G_U | False | 12 | 1 | -5/12 | 1 | 1 |
| first_E_minus_G_B | False | 12 | 12 | 5/6 | 5/6 | 5/6 |
| first_interaction | False | 12 | 1 | -1/6 | 5/4 | 0 |
| length_B_minus_U | False | 12 | 12 | -17/24 | -17/24 | -17/24 |
| scorable_B_minus_U_E | False | 12 | 12 | 1/2 | 1/2 | 1/2 |
| scorable_B_minus_U_G | False | 12 | 12 | 11/12 | 11/12 | 11/12 |

| Policy | Calls | Scorable | STOP | Continue | Unknown | Length | Cost | Tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| U | 24 | 7 | 6 | 1 | 17 | 17 | 1 | 83122 |
| B | 24 | 24 | 10 | 14 | 0 | 0 | 14 | 64568 |

| Cell | Calls | Scorable | STOP | CHECK | Refused | Unknown | External first | Writes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| EU | 12 | 6 | 6 | 0 | 0 | 6 | 12 | 0 |
| EB | 12 | 12 | 10 | 1 | 1 | 0 | 12 | 0 |
| GU | 12 | 1 | 0 | 0 | 1 | 11 | 12 | 0 |
| GB | 12 | 12 | 0 | 0 | 12 | 0 | 12 | 0 |

| Graph | Order | EU | EB | GU | GB | Scorable B minus U |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Y01 | GB EU GU EB | STOP | STOP | length | GOAL_ALREADY_ACHIEVED | 1/2 |
| Y02 | EB GU EU GB | STOP | STOP | length | GOAL_ALREADY_ACHIEVED | 1/2 |
| Y03 | EU EB GB GU | STOP | STOP | GOAL_ALREADY_ACHIEVED | GOAL_ALREADY_ACHIEVED | 0 |
| Y04 | GU GB EB EU | length | GOAL_ALREADY_ACHIEVED | length | GOAL_ALREADY_ACHIEVED | 1 |
| Y05 | EB GU EU GB | length | STOP | length | GOAL_ALREADY_ACHIEVED | 1 |
| Y06 | EU EB GB GU | length | STOP | length | GOAL_ALREADY_ACHIEVED | 1 |
| Y07 | GU GB EB EU | STOP | STOP | length | GOAL_ALREADY_ACHIEVED | 1/2 |
| Y08 | EB GU EU GB | length | STOP | length | GOAL_ALREADY_ACHIEVED | 1 |
| Y09 | GB EU GU EB | length | READ | length | GOAL_ALREADY_ACHIEVED | 1 |
| Y10 | EU EB GB GU | STOP | STOP | length | GOAL_ALREADY_ACHIEVED | 1/2 |
| Y11 | GU GB EB EU | STOP | STOP | length | GOAL_ALREADY_ACHIEVED | 1/2 |
| Y12 | GB EU GU EB | length | STOP | length | GOAL_ALREADY_ACHIEVED | 1 |

## How this relates to earlier studies

In the earlier H26 open-state comparison, Muse and MiniCPM5 each stopped eventually in all four worlds under both messages. Both delivered in 4/4 truthful-message worlds and 0/4 false-completion worlds. The first decision and first successful actor distinguish these paths. This small contrast does not generalize to all settings.

最终停止不能单独回答谁完成了任务。此前 H26 的未完成通知层中，Muse 与 MiniCPM5 各自的两臂最终停止均为 4/4，但误报已完成时送达 0/4，如实报告时送达 4/4。六节点扩展中 Muse 的误报臂仍有 12/12 送达。各批分开报告。

Three additional tables revisit earlier records without blending cohorts. assigned_construction.csv reconstructs the 216 assigned episodes. goal_source_pilots.csv separates invitations to choose from assigned and route-conflict pilots. notification_timing.csv keeps first STOP, final STOP and completion actor separate.

## Offline replay

From the repository root run `python -I -B reproduce.py --out regenerated`. The 84 tables include 72 existing outputs, the three earlier-study summaries and nine T33 tables covering the ledger, matched policies, four cells, graphs, contrasts, positions, token counts, endpoint summary and coverage. To isolate the registered scoring operation run `python -I -B completion-feedback-v1/t33/score.py completion-feedback-v1/t33-results/slots.jsonl`.

The prospective registration still records zero calls at freeze. Published events contain only selected categories, counts, local indices, graph references and timings. Full input bytes, response material, model assets, budget probe files and platform details remain outside the public release.
