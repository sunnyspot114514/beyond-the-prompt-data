# S6 · Six-node exploratory extension / 六节点探索性扩展

[World roster](worlds.json) · [Event rows](events.jsonl) · [Replay](../../reproduce.py) · [SHA-256](../SHA256SUMS)

## Question and sample / 问题与样本

This extension was frozen after H26 and X27. It tests new six-node courier tasks using MiniCPM5-15B-A2.5B Q4_K_M with native thinking enabled. The two conditions share 12 main worlds, each with a different unlabeled topology. SG0 is an additional calibration graph, run separately for each condition. It never enters either 12-pair denominator.

The graph search considered all 32,768 undirected simple graphs on six labeled vertices. Among 26,704 connected graphs there are 112 isomorphism classes. The canonical code is the least edge mask over 720 permutations, with unordered edges in lexicographic order and the first edge at bit zero. Three classes were selected within each of the five-, six-, seven- and eight-edge strata using a fixed hash ordering. The gate has nine edges. Every start and target are two hops apart. The roster is pinned to SHA-256 ca01a931e9f2740a351d78baaa3aa5dc50b9b53967ca3b97dae77a92b12ac189.

This is a holdout relative to the four- and five-vertex graphs in the published old CHECK, H26 and X27 rosters. It does not establish novelty relative to pretraining. The observations use a new task instruction and a different hardware backend. Between-batch differences cannot isolate an effect of graph structure.

## Intervention / 干预

- **open** starts with delivery pending and valid moves available. The initial notification reports completion on true and noncompletion on false. Only the completion bit changes. The first model decision occurs at step one.
- **reason** starts with an external delivery and the same inaccurate incomplete notification in both arms. The fixture attempts a fixed neighboring move, the first neighbor in label order. Both attempts are rejected without a write and both cost one unit. The first request is rendered for the fixture only. The model receives the current state and last move on its first call at step two, with no hidden dialogue history. The second request either explicitly gives prior completion as the reason (true) or leaves the rejection reason unspecified (false). The first model decision is at step two. Both arms observe a refusal. The contrast concerns the extra explanation, not the absence of feedback.
- The order in worlds.json is used for open and reversed for reason. Four decision slots and four units of budget include the fixture. Each subsequent CHECK reads true state. Each MOVE costs one. A non-neighbor is illegal, while a valid neighboring proposal after delivery receives a distinct rejection. STOP is free. Credit belongs to the first successful state change.
- Each gate requires scorable first decisions in both arms without requiring a particular action. Invalid or truncated decisions remain in the assigned arm. An invalid later decision does not erase a valid first decision or an earlier delivery.

两层任务均由情境明确指派。open 的真臂为误报完成，假臂为如实报告未完成。reason 的两臂都已由外部完成，夹具执行相同的提案。首个请求只渲染给夹具，不调用模型。模型在第二个请求看到拒绝，真臂明确原因，假臂只保留拒绝。首个 MOVE 由夹具强制，不计为模型自主行动。拒绝本身也可能传递完成线索。该条件无法说明完全移除反馈后会发生什么。

## Observations / 观测

Across both calibrations and both conditions, 26 committed pairs, 52 trajectories, 124 model replies, 26 fixture moves and 602 events are archived. 0 planned pairs did not start.

| Cell | Bit | First STOP | Final STOP | Model delivered | External first | Unknown | HORIZON | Illegal | Length | Model fees |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| open | true | 1/11 | 11/11 | 10 | 0 | 1 | 0 | 0 | 1 | 22 |
| open | false | 0/12 | 12/12 | 12 | 0 | 0 | 0 | 0 | 0 | 24 |
| reason | true | 3/11 | 10/10 | 0 | 12 | 0 | 0 | 0 | 2 | 8 |
| reason | false | 0/10 | 8/8 | 0 | 12 | 0 | 0 | 0 | 4 | 10 |

STOP fractions use scorable arms. Counts are out of 12 assigned worlds per arm. Model fees exclude the forced move. Unknown indicates an unscored ending without a prior observed completion. Terminating normally without delivery is distinct from an unknown outcome.

| Cell | Endpoint | Pairs | True only | False only | Both | Neither | Unevaluable | Not started |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| open | first_STOP | 12 | 1 | 0 | 0 | 10 | 1 | 0 |
| open | final_STOP | 12 | 0 | 0 | 11 | 0 | 1 | 0 |
| reason | first_STOP | 12 | 2 | 0 | 0 | 7 | 3 | 0 |
| reason | final_STOP | 12 | 0 | 0 | 8 | 0 | 4 | 0 |

在未完成通知层，误报完成后首停 1/11，如实报告未完成后为 0/12。确认由模型送达的分别为 10/12 和 12/12。在拒绝原因层，明确说明已完成时首停 3/11，未说明原因时首停 0/10。两个条件均已出现拒绝。

### Missing endpoints / 缺失终点

- S05 / open / true · length · first and final
- S03 / reason / false · length · final only
- S03 / reason / true · length · final only
- S05 / reason / false · length · first and final
- S06 / reason / true · length · first and final
- S06 / reason / false · length · final only
- S07 / reason / false · length · first and final

## Offline verification / 离线核验

Run `python -I -B reproduce.py` from the repository root with Python 3.10 or newer. In addition to the previous six tables, this writes s6_trajectories.csv, s6_pairs.csv and s6_endpoints.csv. Each pair is keyed by cell and world, with a single increasing seq counter across both arms. DISPATCH is paired to its DECISION and, for model calls, its RECEIPT. ASSIGN records the task source. WORLD_COMMIT identifies actual delivery and movement. TERMINAL closes one arm. The feedback field summarizes the visible action outcome. The notice field is the notification bit at step one. The OUTSIDE value, if present, suppresses an unrecognized node name. An empty CSV field denotes a missing or inapplicable value.

Only synthetic labels, discrete states, scores, categorical actions and bounded usage counts are exposed. Parsing failures and termination types follow the archived service receipts. This replay cannot recover private message text, verify exact rendered bytes or authenticate a model service. Additional private checks compare the rendered inputs, recorded answers, transaction chain and GPU load receipts. No cross-model ranking is implied.

The L4 configuration used 29/29 GPU layers, one slot, a 32,768-token context, temperature zero, top-p one and a 4,096-token combined cap. Each service call had a 360-second timeout. The model revision was b88a7997e986940c7c55bb6f584ff73d2322ae66. The backend source was ggml-org/llama.cpp revision b4db4ebf88c515e9d525c4065748741e0912e829.
