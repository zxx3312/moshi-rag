# 剩余工作计划

## Fixed-Progress pending补齐（2026-11-30）

按用户要求，将最新TTS Fixed-Progress的30条pending加入原报告，涉及11道题。源文件为dbda159501ff90f63980fda02a103f4629425785中的claims/piper_tts/all_pending_claims.jsonl；gold及trace仍用固定B ea390574，不新增模型调用或修改评判规则。
30条的题目、trace、拆分、正文、答案值、引用、候选gold及pending原因与TTS Wait-All逐条一致，复用既有分析；保留Fixed-Progress自己的run、record／claim索引、发言时间和原始文件行号，新增FP001–FP030及3卷Markdown，不作为新的独立题目。
方法说明补充固定时间给一次进度提示、检索结束再完整回答的流程；顶部卡片、分类表、筛选、CSV／JSONL、来源及校验同步更新。当前六种方法共789条报告记录、81卷；排除LoRA与Prompt重复版本后，TTS原清单759条全部覆盖，另含旧文字Wait-All30条。
新增30条原始字段、gold候选及原pending分支复现通过，原759条分析与78卷保持不变，20项页面交互与JavaScript语法检查通过，退出0；分支a-scoring-review-handoff，父提交dbda1595。沿用用户已明确要求上传同一更新报告的授权，同步到交接分支，不推main、不发布完整packet；所有分析仍为model_proposed，人工批准0条。

## 更新报告GitHub发布（2026-11-30，用户明确授权）

用户明确要求上传更新内容，本轮授权提交报告及相关README、plan记录，并推送origin/a-scoring-review-handoff。发布基点b662fb556ec30ba87463d56bf9c7552b135d6998；fetch后本地与远端无领先或落后，不涉及合并或main推送。
发布范围为五种方法的759条声明对照、78卷Markdown、HTML、单独方法说明、CSV／JSONL、来源、校验和文件哈希。Prompt仅展示用户指定的326条；LoRA和Wait-All的方法流程及案例已补齐。
上传前90个报告文件哈希核对通过，759条记录及17项页面交互检查记录通过，退出0。原claims、gold、评分器及正式分数未修改；不包含本地完整工作输入、运行packet或其他未跟踪目录。所有分析仍为model_proposed、人工批准0条。
共享plan随本次交接分支发布，进入main仍按原流程安排。本次GitHub远端提交与文件一致性在推送后核验。

## 补齐LoRA与Wait-All的方法说明和例子（2026-11-30）

按用户要求，在现有方法说明中加入LoRA的判断、控制与生成流程，以及Wait-All等待检索完成再答的流程，明确运行时judge与事后评分pending的区别。
LoRA例子使用既有L001、L007、L026／L027，区分真实亲属错误、类别粒度、同值关系消歧与引用覆盖；Wait-All例子使用WT001、WT015、WT024，区分词形定位、记录值与正文冲突及真正答非所问。来源只读现有报告，不改分类、原始数据或正式分数。
同步原路径HTML、Markdown、methods_analysis及Git跟踪报告副本。759条保留记录原字段核对通过、17项页面交互与JavaScript语法检查通过，退出0；分支a-scoring-review-handoff，父提交b662fb55。未commit/push；聊天总结按用户偏好使用几类主要问题概括。

## Pending报告方法选择与版式调整（2026-11-30，按用户后续要求）

Prompt仅保留用户指定的并发结果，页面统一显示Prompt；移除另一组展示，保留原policy、run／record／claim索引、时间与证据，P阅读编号映射来源记录见provenance。
移除总数／新增数／去重组数的顶部卡片及5A新增章节标题，改为按方法显示pending数与题目数。LoRA310条／122道，Wait-All两版共60条／11道，First-Evidence32条／14道，Time-Only31条／16道，Prompt326条／128道；五种方法均展示独立分类表。
当前HTML、Markdown、CSV／JSONL同步保留759条，分卷78卷；全部保留记录与前版原字段一致，原37卷保持逐字节一致，17项页面交互检查和JavaScript语法检查通过，退出0。调整前报告已保存在本地v2/before_method_selection，不改原claims及正式分数。
本次只整理报告，未commit/push；共享plan仍待按既有流程同步main。

## Pending报告扩展（2026-11-30，已完成本地分析，未人工批准）

按用户要求继续对已完成运行做评分复核：新增最新TTS First-Evidence32条、Time-Only31条、Prompt非并发326条和并发326条，共715条。范围仅是报告说明与逐条分析，不启动实验或修改评分规则。
来源为a-scoring-review-handoff @ b662fb556ec30ba87463d56bf9c7552b135d6998中的all_pending_claims.jsonl；参照仍为B ea390574的eval-revised-v1，未换成新版SFT标注。
新增211组语义内容，其中67组与前版精确一致、144组新增分析；保留原370条全部分析和37卷，现合计1,085条、163道题、321种跨方法去重语义内容。388条组分析记录包含跨方法复用，不能当作388个独立案例。
新增715条原始字段、gold候选列表及原pending分支逐条核验通过，HTML／Markdown／CSV均覆盖1,085条；七种方法筛选、组合筛选、搜索、锚点、展开收起等18项运行检查通过，JavaScript语法检查通过，退出均为0。
First-Evidence主分类为9条明确答案错误、10条词形定位等；Time-Only为6条明确答案错误、14条词形定位等；Prompt每组142条名称／粒度差异、88条明确错误、40条关系映射歧义，其余分类见报告。这些是pending声明的AI主分类，不是全量准确率或已批准标注。
Prompt串并发按同trace内pending顺序配对，326对语义内容均一致，294对原记录索引一致，250对发言起止时间一致；不推广为全量输出或时延结论。
原路径a_work/results/analysis/piper_pending_review_20261130_v1/的HTML、Markdown及逐条表已更新；v2同级目录保留本次输入、分析决策、脚本和原370条快照。Git跟踪的reports/piper_pending_review_20261130_v1/同步准备了111卷及方法分析。本次扩展未commit/push；共享plan记录仍需按既有流程同步main。
原完整packet、实际决策证据快照及前置调用仍缺失；所有分析为model_proposed、人工批准0条。未改原始输出、gold、模型、评分器、训练集或正式分数。

## 逐条报告GitHub发布（2026-11-30，用户明确授权）

用户明确要求把前述完整报告上传GitHub，授权本次报告与逐条表的commit及分支push。
发布路径a_work/scoring_review/reports/piper_pending_review_20261130_v1/，包含完整HTML/Markdown、370条CSV/JSONL、37卷网页可读Markdown、来源、校验及发布清单。
报告所需的gold及引用证据对照随报告发布；不附加独立完整gold/trace/log运行packet。所有条目仍为model_proposed，未修改正式分数。
发现本地HTML/Markdown在原生成校验后有编辑，保留当前版本并逐条确认370条分析、模型正文与原始位置均在；其余原输出hash一致。新发布hash单独记录。
目标origin/a-scoring-review-handoff，基点b2f0a249；发布不merge、不推main，不包含工作区其他未跟踪目录。

## Pending逐条辅助比对（2026-11-30，报告已完成，未人工批准）

用户明确要求分析TTS LoRA的310条pending，并补充两版Wait-All各30条；本次只做已结束运行的评分复核，不训练、不调提示词。
在a-scoring-review-handoff @ b2f0a249上读取指定清单，按原B ea390574的eval-revised-v1参考gold与trace逐组比对，不混用新版SFT数据。
370条出现位置涉及128道题，按同一声明、值和引用合为177组，逐组保留中文分析并为全部370条生成单独报告记录。
报告位于a_work/results/analysis/piper_pending_review_20261130_v1/，含可筛选HTML、完整Markdown、CSV/JSONL、输入来源、原文副本及校验。
固定评分器复现370条原始候选列表及pending触发分支；HTML、Markdown、CSV均覆盖370条，原文字段逐条一致，检查退出0。
AI主分类中LoRA有100条答案/关系/比较错误、105条名称或粒度差异、38条关系可映射且值匹配，其余为部分关系、缺值及其他问题；这些不是正式正确率，引用和依赖另查。
两版Wait-All共60条也逐条分析，区分词形/单位/隐式表达、元数据冲突及真正错误，不仅处理LoRA。
完整packet未提供：无法核对原冻结输入完整hash、实际decision_time/evidence_snapshot及前置模型调用；未以发言start冒充决策时间，条件诊断不算原时点评分。
全部为model_proposed，human_approved为0；原始输出、gold、评分代码、正式分数及模型均未修改。报告留在忽略目录，未commit/push。

## 待审核 claim 发布（2026-11-29）

用户进一步明确要求发布claim本身。交接分支新增a_work/scoring_review/claims/，不受results/或packet/忽略规则影响。旧文字LoRA并发321条、新TTS310条；两版Wait-All各30条pending与38次冲突均附上。全部策略pending为1427/1395条。原文、值、索引逐条与原日志核对一致。

范围仅为声明、模型值、原因、引用ID与模型拆题描述，不含gold答案、证据正文或完整trace/log。本轮用户明确授权这一范围；完整包的公开授权仍未取得。当前环境此前HTTPS/SSH推送都因登录凭据失败。人工审核与分数修复未开始。

## 主实验评分复核交接（2026-11-29，材料已验收，人工复核未开始）

用户要求将截图涉及的结果上传 GitHub，供 B 组用大模型预审、人工核验。
交接分支 `a-scoring-review-handoff` 从 `origin/a-method-integration` 的 `3c74cf6` 创建。
当前学习率分支及其未提交工作保持原样；本提交只包含交接工具、固定原评分器、汇总与文档。
远端仓库经 GitHub API 确认为公开。完整数据包发布被自动审批拒绝，等待用户明确确认；
本分支只包含代码、说明和汇总，数据包保存在集群 ZIP。没有上传题目、答案、证据、原始日志、音频或权重。

入口：`a_work/scoring_review/README.md`。旧文字 LoRA 并发为 294/900 完成未知、321 pending
声明（275 无关系映射、41 多个候选、5 缺值）；新 TTS 为 286/900、310 声明
（267 / 38 / 5）。Wait-All 两版均为 63 次完成未知，其中30条正文取值待核、另38次冲突待裁决。
两版全部策略共 3,114 个待复核出现位置，按完整语义输入去重为399案例，337声明映射、62运行裁决。
优先包分别覆盖旧版206、新版207个 LoRA/Wait-All 案例；并非399道独立问题。

大模型仅提出建议。人工批准的关系映射可导出为原 B `--reviews` 接口；不改值、正文、引用或gold。
缺值、未表达的值、冲突与gold外关系保留给B处理；该工具不修改 B 评分口径，也未修复整次评分留空问题。
本地输入包保留原始两份9000运行的日志、评分、共同trace/gold、模型拆题，以及固定B `ea39057`，可独立复现。
主评测材料只用于已结束最终运行的评分复核，不能用于后续模型训练或提示词开发。

验证：6项新增交接工具测试退出0。使用包内原始输入和固定 evaluator 重新评分两版各9000运行，
均退出0；run_scores、claim_scores、review_queue 与原文件逐字节一致。原 pending 总数仍为1427/1395。
构建时逐条核对证据不晚于原决策时刻，原输入和压缩文件校验SHA256。
未调用新大模型、未标为人工通过、未消除任何pending、未提交新GPU任务。
这一步完成本地材料准备与验收，后续人工复核、B评分修复及相同生成流程的Wait-All对照仍待完成。
自动推送未完成：HTTPS无可用凭据，SSH公钥未获授权。负责人可在已登录终端推送
`a-scoring-review-handoff`。完整数据包公开发布仍等待用户确认；代码提交不包含数据或被拒绝提交的历史。

本文列出到论文初稿的工作、依赖、完成标准和运行记录。实验定义见 `experiment_spec.md`。
D 编号对应 spec 第 11 节。一次只做一步；只做部分就标“进行中”。

截止日期：待用户填写学期结束日期、目标会议截稿日期。
最后核对：2026-11-11。当前任务只处理 **P0 的文档整理和进度核对**。
**用户自行提交。助手不 commit、不 push，不自行创建其他工作区或仓库副本。**

## Wait-All 发言时间对照（2026-11-18）

用户确认比较原策略及相同内容的两种播放时机。在 `a-baseline-ablation` 实施，起点为
`origin/a-method-integration` 的 `bc412d5`。评估分支已推送至 `ff2b114`。
本轮 CPU 回放使用 20 道 debug 题，每题三档。输入来自 B `a2808f1`，模型输出来自
`b_q1_20_gen_v7` / `b_q1_20_gen_v7_lora`（A100 作业 12307493 / 12307492），
B 结构化评分来自 `15f0e02`。结果目录为
`a_work/results/analysis/wait_all_ablation_v7_debug_20261118/{prompt,lora}/`。
每份 summary 记录输入和分析程序 SHA256，每份 trace_pairs 保留原策略的指标、固定文本、片段时长和两套播放起点。

原策略采用并发模型拆题配置与同一轮原版 Wait-All 的配对结果，包含两边所有发言的时长。
调度诊断选取并发输出中有声明、每个声明均获 B 结构化支持且能在文本定位取值的整句。
以原决策时刻加当次判断、生成与 TTS 准备成本作为片段就绪时刻，两边共用这一计算时间线。
可说即播与等齐再播使用相同的单声道播放时长、片内事实位置和顺序。
排除的类别和空脚本按 trace 保留。该选择依赖已有 B 映射，尚缺独立语义复核。

下表为同一 trace 的提前量中位数（秒），正值表示并发或增量播放更早。
原策略的“答完”沿用 B 的有依据完整回答时间；固定内容的“播完”指最后一个入选句子的结束时刻。

| 模型 | 延迟 | 原策略首事实（对数） | 原策略答完（对数） | 固定内容首事实（对数） | 固定内容播完（对数） |
|---|---|---:|---:|---:|---:|
| Prompt | immediate | −3.34 (12) | −3.45 (11) | 0.00 (16) | 0.00 (16) |
| Prompt | short | −1.71 (10) | −4.75 (10) | 0.00 (16) | 0.00 (16) |
| Prompt | long | +3.00 (10) | −1.92 (10) | +2.38 (16) | 0.00 (16) |
| LoRA | immediate | −2.31 (13) | −2.30 (13) | 0.00 (15) | 0.00 (15) |
| LoRA | short | −0.21 (10) | −2.27 (10) | 0.00 (15) | 0.00 (15) |
| LoRA | long | +4.25 (10) | −0.61 (10) | +3.88 (15) | +1.36 (15) |

long 每档 20 题。Prompt 和 LoRA 原策略总说话时间中位数分别为 9.2、9.4 秒，各自的 Wait-All
均为 5.6 秒。固定内容有效的 16/15 条中，包含两段的分别有 10/12 条。对固定就绪时刻加等待门槛，
按构造只会推迟或持平；实验测量实际可利用的重叠量。其播放时间是文字回放估计。
两项实验的内容、分母及终点不同。核验两种模型各 60 条时间轴的播放无交叠且尊重就绪时刻，
immediate 下两种固定内容播放时间相同。当前分支 94 项 A 测试及 19 项控制测试通过。

### Partial 占用播放通道的时间

在同一分支 `bc412d5` + 工作区修改上，以相同的 debug 输入、A100 历史输出和 B 评分执行 CPU 分析。
产物位于 `a_work/results/analysis/wait_all_timing_v7_debug_20261118/{prompt,lora}/`。
每条 trace 均保留。先将每段 Partial 的播放区间按检索完成时刻切开。再对双方 TTCA 均可评分的题，
定位 B 记为完成的那条声明，用承载它的话段的就绪至开口区间，与所有此前 Partial 的播放区间取交集。
就绪时刻等于回放记录的判断起点加判断、生成和 TTS 准备耗时。占用量是给定原计算时间线时的直接等待。

| 模型 / 延迟 | 检索结束前播放秒 / Partial 总秒 | 决策后、开口前检索已结束（段） | 直接等 Partial / 有完成配对（题） | 相对 Wait-All 更晚且直接等 Partial / 全部更晚（题） |
|---|---:|---:|---:|---:|
| Prompt short | 0.00 / 38.00 | 11/11 | 3/10 | 2/9 |
| Prompt long | 29.15 / 52.00 | 2/13 | 2/10 | 2/7 |
| LoRA short | 0.54 / 37.20 | 5/10 | 7/10 | 3/6 |
| LoRA long | 39.59 / 53.20 | 0/13 | 2/10 | 2/6 |

immediate 两模型的 20 条均没有发出 Partial，Prompt 和 LoRA 分别有 11、13 个 TTCA 配对。
例如 LoRA long 的 `2wikimultihopqa_36ec2b3a086411ebbd5eac1f6bf848b6_long`，
Partial 从 6.50 秒播到 14.10 秒，检索第 8 秒结束，Final 在 10.99 秒准备好。
因此 7.60 秒的 Partial 中，1.50 秒与检索重叠，直接阻塞已准备好的 Final 为 3.11 秒。
该题有依据答完时刻是 15.70 秒，Wait-All 为 10.47 秒。

LoRA long 的 10 对逐题带符号分量取均值，Evidence-Aware 相对 Wait-All 的 TTCA 平均晚 0.69 秒。
直接等待 Partial 占 +0.49 秒，完成话段的决策成本差 +1.57 秒，生成成本差 −0.67 秒，
开口至必要事实说完的时长差 −0.71 秒，其余分量为 0（显示值四舍五入）。
判断起点、计算成本、等待播放通道和说到必要事实的时长合计能逐题重建 TTCA；
直接阻塞统计以给定的历史话段与准备时刻为条件。删去 Partial 后可能改变后续模型调用与内容，
需要额外策略运行才能估计这种变化。当前分析使用模拟播放时钟。
两轮共 120 条 trace 记录的原配对结果与固定内容结果均已复核。A 测试 97 项、控制测试 19 项通过。

## 现状与证据

| 部分 | 当前状态 | 依据与限制 |
|---|---|---|
| 异步检索诊断 | 已有历史实验记录 | `experiments/async_retrieval_latency/`；旧数字需补齐运行元数据后引用 |
| MoshiRAG 可控性 | Wait / Progress / Final 有开发结果，Partial 不可靠 | `a_work/moshirag_control/FINDINGS.md`；单种子、第二人复核未完成 |
| A 控制器与 judge | 四个规则 baseline、Evidence-Aware、prompt / LoRA / oracle、模型拆题与生成 | 远端 `a-answer-gen` @ `9fb9adc`；不等于最终配置已冻结 |
| A v5 回放 | 本地记录显示已运行并经固定 B evaluator 评分；部分映射由助手辅助复核 | `a_work/evaluation_notes.md`（未提交）；仍有待复核项，不能当整体 UCR 或独立人工复核 |
| A 后续优化 | 两轮 v7 在 2026-11-11 完成，退出 0；仍未经过 B evaluator | 作业 12307492 / 12307493，A100，text/rate；当前代码与运行快照不同，不能算整分支验收 |
| A ASR / TTS | 本地有 Whisper、Piper、调用回放和 smoke 脚本；作业 12308419 查询仍排队 | 2026-11-11，PENDING / Priority，申请 A100；主时间轴仍模拟，smoke 未验收，S1 未完成 |
| B 数据 | debug gold / trace、SFT 已有；预留 gold 有新增草稿提交 | B `638027b` 的提交元数据；未读取任何预留题、gold、trace，未验收 B1 |
| B evaluator | 有结构化声明评分、校验、映射复核队列和测试；A 本地已接入真实回放 | B eval README、A evaluation notes；语义抽取、纠错和 CI 仍待做 |
| C 外部对照 | 新增按三档延迟的 debug 交付 | C `10d2394` 的 `trace-v1-debug-12189299/README.md`；执行检查通过不等于正式评分，音频对齐和听评待做 |
| 共享文档 | 三份正文已在原仓库整理，AGENTS 与 CLAUDE 共用规则；等待用户提交和后续同步 | 当前 `a-cascade` 工作区；还没有在 main 或各组分支交付 |
| Proposal | 仓库和当前工作目录未找到 PDF | 约定路径 `docs/proposal.pdf`；已向用户询问位置，不编造或替代 PDF |

本表只从获准的开发说明、接口、提交元数据核对进度。
原稿中“v5 尚无真实回放”“B 预留集只有题目”“C 尚未按三档延迟运行”已过时，
但相应步骤的全部验收标准仍未满足。

### 分支快照

远端引用已通过 `git fetch --all --prune` 更新。
`main` 与 `origin/main` 一致；原工作区保留在 `a-cascade`，没有覆盖未提交修改。

| 分支 | 核对时 commit | 说明 |
|---|---|---|
| `origin/main` | `73b578a1df477dfa90476021e75adc41714bc891` | 共享文档尚未提交到此分支 |
| `origin/a-method-integration` | `5cc824f` | A 的 PR 集成目标，PR #1、#2、#4 已合并（原记录） |
| `origin/a-answer-gen` | `9fb9adc316d478362c5443948ef53a4645b8fae7` | 相对集成分支的后续 judge / LoRA / generation 工作尚待集成 |
| 本地 `a-cascade` | `9fb9adc` + dirty | 已有用户的级联、评估和测试改动；不得当作上述干净 commit 的行为 |
| `origin/b-data-eval` | `638027bf35c29428742c1e42aabf9243a08466d8` | 最新提交说明新增预留 gold 草稿；只查看提交元数据 |
| `origin/c-external-baselines` | `10d2394dd559b842bc5df01134536946038ddfa7` | 新 debug trace 交付 |

A 本地未提交代码包括 `cascade.py`、`eval_with_b.py`、ASR/Piper 脚本与测试等。
这些工作不是本次整理新增的实验实现，已有 README、unit schema 和代码差异均保留。

## 步骤

状态：未开始 / 进行中 / 完成。没有独立验收证据时不标完成。
plan 是分工，不是自动执行 commit、push、PR、合并、tag 或 GPU 运行的授权。

### 阶段 0：整理与冻结定义

| ID | 任务 | 负责 | 依赖 | 完成标准 | 状态 |
|---|---|---|---|---|---|
| P0 | 整理 CLAUDE/AGENTS、spec、plan 与 proposal；用户提交共享文档到 main，各组后续同步 main；A 后续将 answer-gen 工作经 PR 集成，核对 README | A | — | PDF 在位；三组看到共享文档；A 测试通过；分支/README 不再误报进度 | 进行中：文档已整理、测试已跑；PDF 缺失；未 commit、PR、合并或同步其他分支 |
| P1 | 三组复核 spec，优先 D1、D13、D14、D15；确认已有草稿是否遵守冻结顺序 | 全组 | P0 | 对应项冻结，变更记录写明同意者 | 未开始，未将任何研究决定写成新批准 |

### 阶段 1：开发集上的方法（只用 debug / SFT）

| ID | 任务 | 负责 | 依赖 | 完成标准 | 状态 |
|---|---|---|---|---|---|
| A1 | 核对 v4 / v5 显卡、代码、数据版本；H100 上补齐可比回放，保留旧结果 | A | P0 | v4/v5 summary 与逐次运行记录完整；写明 B 输入 commit；v5 TTCA 与旧离线估算对照，估算继续标注 | 进行中：v5 已有本地记录，H100 可比性和 provenance 未验收 |
| A2 | 用固定 B evaluator 评分真实回放；复核 claim 映射；确认 Wait 日志要求 | A+B | A1 | run_eval 退出 0；全部 review queue 复核；自查差异有解释，不能仅凭退出 0 宣告通过 | 进行中：有原始与辅助评分，待独立复核；不是整体正式分数 |
| A3 | 参数扫描 Time-Only、Fixed Progress、Evidence-Aware progress 阈值，画 TTFGI–UCR | A | A2 | 图表和选定参数；人确认后写入 D3 | 未开始 |
| A4 | by_presupposition GPU 验证；by_omission 只选对应标题再判断的候选改法；种到属的错误 | A | P0 | judge notes 新增真实运行行；错判 SUPPORTED 不增加；研究规则变更先确认 | 未开始，原 notes 仍写部分 GPU 验证待做 |
| A5 | 分析只有 Wait-All 答对的 trace，分拆题、judge、生成归因 | A | A2 | 逐条归因表；据此讨论 D4、D9 | 未开始 |
| A6 | 视 D9 做 Wait-All 先 judge 再生成的消融 | A | A5 + D9 | 真实回放和 spec 7.3 更新 | 未开始，不能先替人决定做消融 |
| A7 | 汇总听音表；第二人复核 FINDINGS；视需要多种子 | A | — | 汇总表、复核人和判断依据 | 未开始，已有单人判读不等于复核完成 |

### 阶段 2：最终评估数据

| ID | 任务 | 负责 | 依赖 | 完成标准 | 状态 |
|---|---|---|---|---|---|
| B1 | 预留 gold 与三档 trace；独立 B 标注会话，A 开发不看 | B | P1 | 构建校验通过、人工复核、commit 和 hash 完整 | 进行中：仅从 `638027b` 提交信息确认 gold 草稿存在；内容、trace、验收未核 |
| B2 | multipart 评测集来源与规模（D5） | B | P1 | 人决定规模；校验、人工复核、版本与 hash 同 B1 | 未开始 |
| B3 | judge 验证集（D8），决定另建约 200 条还是用预留 gold | A+B | B1 | 决定入 spec；若另建则标注并复核；沿用预留仍不解除禁读规则 | 未开始 |
| B4 | 按题目配对 bootstrap、完整回答事实抽取、冲突和纠错计分 | B | — | 测试通过，示例能出 CI，D6/D10 确认 | 未开始，已有结构化 evaluator 不等于这些能力齐全 |
| B5 | 可选：小规模 `retrieved` trace，检查延迟方案现实依据 | B | P1 | trace 校验通过，系统与延迟来源可追溯 | 未开始 |

### 阶段 3：语音与外部对照

| ID | 任务 | 负责 | 依赖 | 完成标准 | 状态 |
|---|---|---|---|---|---|
| S1 | 用现有开源 TTS 测回答时长、校准 2.5 词/秒；验收现有 ASR/Piper smoke | A或C | A1 | 估算与实测误差表；必要时经同意更新 D2；保留音频供人评 | 进行中：有本地组件和提交记录；smoke 结果和校准未验收 |
| C1 | 相同延迟下跑 MoshiRAG，转 B 接口评分；先 debug，冻结后最终评估 | C+B | P1 | 时间定义 D7/D11 对齐；debug 正式评分通过 | 进行中：新三档 debug 交付已到，正式评分和音频事实时间仍缺 |
| C2 | Pairwise 人评，确认及时性、自然度、可信度、策略、题数和评分人数 | C | S1 | 经人确认的方案和人评结果 | 未开始 |

### 阶段 4：最终运行与论文

| ID | 任务 | 负责 | 依赖 | 完成标准 | 状态 |
|---|---|---|---|---|---|
| F1 | 用户明确说“这是最终运行”后冻结代码/tag，在预留与 multipart 一次跑全配置并评分 | 全组 | A2、A3、B1、B2、B4，以及所有最晚需最终运行前确认的 D 项 | tag/commit 入 spec，输入 hash 与结果入运行记录；之后不再用预留调参 | 未开始，不能因已有 gold 草稿提前运行 |
| F2 | 论文主表、TTFGI–UCR 图、诊断、可控性、错误分析和局限 | 全组 | F1 | 初稿 | 未开始 |

依赖分两条：数据线 P0 → P1 → B1/B2 → F1；方法线 P0 → A1 → A2 → A3 → F1。
A2 的开发评分用 debug，不依赖预留 B1；不得为开发评分提前打开预留数据。
B4 也必须在 F1 前完成。S1 完成后再做 C2。时间安排由人确认，本次不启动这些步骤。

## 当前需要人确认或补交的内容

- `docs/proposal.pdf` 的真实文件位置；现有文档中关于 proposal 的内容只转录用户草稿，未独立核对。
- P1 的冻结决定与同意者，特别是 B 已有草稿后，D13–D15 是否已有未同步的决定。
- D2：默认文字回放与本地 ASR/Piper 分支采用什么正式口径。
- D3、D4、D6、D7、D9–D11 等仍是待定，不能从现有代码反推为已批准。
- `unit_schema.md` 的 Partial 附带进度描述与 facts-only 实现不一致。
- B 接口与 A 非 Wait 日志、gold 描述诊断输入路径存在需要共同核对的差异。

## 新同学从哪里开始

1. 读规则 `CLAUDE.md`（同源入口 `AGENTS.md`）。
2. 读 proposal；若 PDF 缺失，报告，不猜内容。再读 spec 第 1、2、6、8 节。
3. 在有 A 代码的原工作区读 `a_work/README.md`，运行 `python3 a_work/run_demo.py`。
4. 读 FINDINGS，理解当前改用级联方案的开发依据和判读局限。
5. 读 judge notes、LoRA notes；本地级联分支再读 cascade / evaluation notes。
6. 从依赖满足、尚未完成的一个步骤开始；用户有指定时以指定步骤为准。

## 运行记录

每次 GPU 运行单独一行，记录来源分支和完整 commit、数据 hash、代码或快照、显卡、作业号、状态和结果路径。
旧草稿有汇总行且缺元数据，暂保留为**历史索引，尚未验收**；不能直接据此引用性能数字。
“待补”表示没有核实，不代表不存在。没有结果不补造。本次只读文档和跑 CPU 测试，未提交 GPU 作业。

| 日期 | 运行名 | 数据来源和版本 | 代码 commit / 快照 | 显卡 | 作业号 | 结果路径 | 状态 / 元数据缺口 |
|---|---|---|---|---|---|---|---|
| 2026-10-06 | 异步检索延迟 runs 1–4（旧汇总） | 简单题 / SimpleQA；版本待补 | 待补 | Colab T4（原记录） | — | `experiments/async_retrieval_latency/t4/colab_results_2026-10-06/` | 旧诊断，逐次来源待核；proposal PDF 缺失 |
| 2026-10-22 | `full_v1` | 控制集；输入 commit/hash 待补 | 待补 | H100（FINDINGS） | 11726985 | `a_work/moshirag_control/results/full_v1/` | 旧结果，第二人复核待做 |
| 2026-10-22 | `full_v2` | 控制集；输入 commit/hash 待补 | 待补 | H100（FINDINGS） | 11727274 | `a_work/moshirag_control/results/full_v2/` | 旧结果，第二人复核待做 |
| 待补 | `partial_v3` | 两段证据扩展控制集；版本待补 | 待补 | 待补 | 11729084 | 见 FINDINGS；完整路径待补 | 已有人工判读记录，provenance 未齐 |
| 2026-10-25 前 | C 早期无参考 / 有参考（旧汇总） | `debug-v0`，版本见交付包 | 待从交付包核实 | 待补 | 11675327、11760936、11761507 | `c_work/deliveries/2026-10-25-debug-v0/` | 交付 README 可读；不构成匹配时间对照 |
| 待补 | Prompt judge mock v1–v6、B v1–v2（旧汇总） | mock / debug；版本待补 | 待补 | H100；mock v3 A6000（notes） | 待补 | `a_work/results/judge/` | 逐次记录、失败与元数据待核；不跨卡比延迟 |
| 待补 | `qwen3_4b_v1` 训练 | SFT train `sft-v0`；B 来源 commit 待补 | 待补 | 待补 | 待补 | `a_work/results/lora/qwen3_4b_v1/` | 已有训练记录，元数据待核 |
| 待补 | LoRA / Prompt SFT dev 评估（旧汇总） | SFT dev `sft-v0`；B commit 待补 | 待补 | A100（LoRA notes） | 待补 | `a_work/results/lora_eval/` | 开发比较；不与 H100 混报 |
| 待补 | 回放 v4 | debug 三档；B commit 待补 | 待补 | 待核，旧 notes 提及 A100 | 待补 | 完整目录待补，旧表见 `a_work/lora_judge.md` | A1 核对后补齐，离线估算继续标为估算 |
| 不晚于 2026-11-10 | `b_q1_20_gen_v5` | debug；本地输入版本与 B commit 待补 | 待补，不能以当前 HEAD 代替 | 待核 | 待补 | `a_work/results/replay/b_q1_20_gen_v5/` | 据本地 evaluation notes 已评分；原始 / assisted 分开，待独立复核 |
| 不晚于 2026-11-10 | `b_q1_20_gen_v5_lora` | debug；本地输入版本与 B commit 待补 | 待补 | 待核 | 待补 | `a_work/results/replay/b_q1_20_gen_v5_lora/` | 同上；evaluator 固定 `15f0e0246cc91443bd74b477ccee941432794ef6` |
| 不晚于 2026-11-10 | C `trace-v1-debug-12189299` | B debug 三档；trace SHA256 见交付 README | runner commit 待补；交付 commit `10d2394` 不等于 runner commit | 待补 | 12189299 | `c_work/deliveries/trace-v1-debug-12189299/` | README 报执行/产物检查通过；正式评分与对齐待做 |
| 2026-11-10 提交 | `cascade_smoke_20261110_v1` | debug 子集；输入 manifest 见本地快照 | `a_work/results/code_snapshots/cascade_smoke_20261110_v1/`；父 commit/hash 待核 | 申请 A100，尚未分配 | 12308419 | `a_work/results/` 下，精确输出待验收；说明见 `a_work/cascade.md` | 2026-11-11 查询 PENDING / Priority，未验收 |
| 2026-11-11 | `b_q1_20_gen_v7_lora` | `a_work/results/inputs/b_debug_q1_20_gold13/`；debug；B 来源 commit 待核 | 父 `9fb9adc` + dirty；`a_work/results/code_snapshots/replay_gen_q1_20_v7/` | A100-SXM4-80GB | 12307492 | `a_work/results/replay/b_q1_20_gen_v7_lora/` | COMPLETED，退出 0；rate、无 ASR；有自查产物，无 B 评分 |
| 2026-11-11 | `b_q1_20_gen_v7` | 同一 debug 输入；B 来源 commit 待核 | 同一 v7 开发快照，非当前整分支验收 | A100-SXM4-80GB | 12307493 | `a_work/results/replay/b_q1_20_gen_v7/` | COMPLETED，退出 0；prompt judge；rate、无 ASR；无 B 评分 |

另有 judge 作业 `12306379`、`12306380`，2026-11-11 查询仍为 PENDING / Priority，
均申请 A100，完整运行名与配置尚待核，不能仅按提交时间认定是 v6。
原先 `12306377`、`12306378` 已在未运行时取消，sacct 无分配节点；保留此记录，不冒充模型失败。
v7 快照 Python 文件集合 SHA256 为
`e0cd7bee8a6cf9dee8e6db1e26d6a6db5f7fd730711587e1f32dce686abdbefe`。
计算为相对快照目录的路径排序后拼接路径、NUL、内容、NUL，排除 pycache。
当前 `run_replay.py`、`generate.py` 与该快照不同，不把运行时 HEAD 当作完整源码版本。
以上状态来自 squeue/sacct、对应 Slurm 日志和已知 debug run_config，不是仅依据旧笔记。
旧失败与模型启动失败详见 judge notes；后续补档时保留失败，不删除历史记录。
本地结果目录不进 git。交付文档路径可以定位历史证据，不授权复制更多结果到版本库。

## 本次文档整理与验证（2026-11-11）

- 在原有 `/u/xzhu81/CS546/moshi-rag`、`a-cascade` 整理，无 commit/push。
- 用户要求只用原目录后，已迁回文档并移除助手先前新建的 main worktree。
- 远端 fetch 已完成；本地 `a-cascade` 父 commit 与 `origin/a-answer-gen` 一致。
  为保留 dirty 工作区，不切换分支或合并其他组。共享文档进 main 和组间同步仍待用户安排。
- 只读取 B/C 的接口、debug 交付说明和提交元数据；未读取预留题及派生 gold/trace。
- A 代码测试使用用户现有 dirty 工作区，不代表干净 `9fb9adc` 或 main 的测试结果。
- 结果来源为本会话真实 CPU 测试输出；没有模型调用、GPU 运行或性能新结果。

| 命令 | 被测代码 | 结果 | GPU / 数据 / 结果位置 |
|---|---|---|---|
| `python3 -m unittest discover -s a_work/tests` | `a-cascade`，父 `9fb9adc316d478362c5443948ef53a4645b8fae7` + dirty | 91 项，通过，退出 0 | 无 GPU；本地 fake models/fixtures；本会话终端输出 |
| `python3 a_work/moshirag_control/tests/test_control.py` | 同一 A 工作区 | 19 项，通过，退出 0 | 无 GPU；本地测试；本会话终端输出 |
| `python3 -m unittest discover -s b_work/eval/tests` | `638027bf35c29428742c1e42aabf9243a08466d8` 的 `b_work/eval/`，仅定向提取到临时目录 | 31 项，通过，退出 0 | 无 GPU；测试内 fixture；本会话终端输出；未检出 B 数据目录 |

A 被测 Python 源码集合的 SHA256：
`d06caf2663c4f2ee800022a7ae9ac2a655c114b5245b5123d063436600e3c4b0`。
计算方法：按路径排序，依次拼接 `a_work/` 下 `.py` 的相对路径、NUL、原始内容、NUL；
排除 results 与 `__pycache__`。这标识被测本地源文件集合，不替代正式运行的冻结快照。

### P0 尚未完成的部分

- 补 proposal PDF 并核对 proposal 引用。
- 用户选择提交范围并提交；给共享文档安排进入 main 的路径。
- 各组同步 main，A 的既有实验改动另按 PR 流程集成。
- 后续由相应负责人验收运行 provenance、映射和研究决定。本次不替代这些工作。


### 用户提交前整理（2026-11-11）

当前准备两个独立提交：A 组代码、测试与说明；共享文档和根 README。
助手只整理、验证并提供命令，由用户执行 commit。工作范围仍是 P0 交接，不启动新实验。
已修正 v7 完成和 smoke 排队状态，judge notes 补记已有提示词改动。
本次重新运行 A 测试：91 项通过；控制实验：19 项通过；均退出 0，不使用 GPU。
B evaluator 未改动，之前固定 B commit 的 31 项通过记录仍保留。
代码提交表示保存开发进度，不表示 S1 或最终评估验收完成。
