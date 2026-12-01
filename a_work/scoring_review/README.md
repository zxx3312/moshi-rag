# 主实验评分复核交接

这是 A/B 评分缺口的第一优先级交接材料。数据来自已经完成、用户已授权的最终运行。
本次只整理评分复核输入，没有修改 A 模型、提示词、gold 或 B 评分规则，也没有新增 GPU 任务。
GitHub 仓库为公开仓库。用户明确要求发布待审核claim及后续逐条报告；本分支含claims中的原始声明清单，以及reports中的分析、对应gold和证据对照。完整gold/trace/log运行包仍通过原交接渠道提供。
不要把这些主评测题用于训练、调提示词或选择模型。

## 直接审核 claim

先看 [claims/README.md](claims/README.md)。截图对应 [旧文字321条](claims/legacy_text/lora_pending_claims.jsonl)，最新TTS为 [310条](claims/piper_tts/lora_pending_claims.jsonl)。这些文件受Git跟踪，不受results或packet忽略规则影响。两版Wait-All待复核项也已附上。

### 逐条辅助分析与报告发布（2026-11-30）

按用户要求，报告保留TTS LoRA310条、两版Wait-All各30条，以及最新TTS Fixed-Progress30条、First-Evidence32条、Time-Only31条、Prompt326条。Prompt只展示用户选定的一组结果，页面统一称为Prompt。
报告入口为 [逐条报告总览](reports/piper_pending_review_20261130_v1/README.md)，包含81卷逐条Markdown、完整HTML/Markdown、CSV/JSONL、来源及校验记录。方法说明、分类统计与例子可单独阅读 [方法分析](reports/piper_pending_review_20261130_v1/methods_analysis.md)。
方法说明已覆盖LoRA、Wait-All、Fixed-Progress、First-Evidence、Time-Only和Prompt。LoRA补充L001亲属角色错误、L007类别粒度及L026／L027映射与引用差异；Wait-All补充WT001词形匹配、WT015元数据冲突及WT024答非所问。Fixed-Progress新增FP001–FP030，与TTS Wait-All的30条语义内容逐条一致，复用分析并保留自己的运行索引和时间。
顶部按方法显示pending与题目数：LoRA310条／122道，Wait-All两版合计60条／11道，Fixed-Progress30条／11道，First-Evidence32条／14道，Time-Only31条／16道，Prompt326条／128道。每种方法均有独立主分类表。题目数在方法内部去重，跨方法不可相加。
保留记录的原候选及pending分支均已核验。当前HTML、Markdown和CSV一致保留789条，原759条分析与78卷保持不变。新增30条原始字段、候选及pending分支核对通过；排除LoRA与Prompt重复版本后，最新TTS原清单的759条全部覆盖，另保留旧文字Wait-All30条。20项页面交互检查通过，退出0。这不是完整日志的正式重评分。
本次全部分析为 `model_proposed`，人工批准数仍为0；未修改原始声明、gold或分数。
完整packet和原决策快照未提供，可见性、前置判断及错误产生阶段不能独立核验，报告明确保留未知。
原370条报告已按用户明确要求上传，目录为reports/piper_pending_review_20261130_v1，含报告需要的标准答案与证据对照；用户本轮明确要求上传当前扩展及版式调整，发布范围为同目录报告及相关说明。本地原报告路径仍为results/analysis/piper_pending_review_20261130_v1，完整工作材料、原370条快照及调整前双版本报告保存在同级v2目录。报告不用于训练或提示词调整。

## 完整数据包在哪里

本分支的 `packet/` 未上传，下面列出的数据文件需要先从集群取得。
自动审批拒绝将含 gold、证据及完整日志的包发布到公开仓库；公开发布需要用户明确确认。
有读取权限的组员可取得以下 ZIP（或由负责人通过约定渠道交付）：

`/u/xzhu81/CS546/moshi-rag/a_work/results/handoffs/scoring_review_20261129_v1/scoring_review_packet_20261129_v1.zip`

获取 ZIP 后，在仓库根目录执行：

```bash
python3 -m zipfile -e /path/to/scoring_review_packet_20261129_v1.zip a_work/scoring_review
python3 a_work/scoring_review/review_tools.py verify --packet a_work/scoring_review/packet
```

统计和 ZIP SHA256 见 `review_inventory.json`。本分支忽略解压出的 `packet/`，避免误提交数据。
本分支提供代码、说明和固定 evaluator；数据包的可访问性取决于集群权限或负责人的交付渠道。

## 先看哪个文件

| 文件 | 用途 |
|---|---|
| `packet/priority_piper_tts.jsonl` | 优先处理最新 TTS 结果中 LoRA 并发方法与 Wait-All：207 个唯一案例 |
| `packet/priority_legacy_text.jsonl` | 对照截图里的旧文字实验：206 个唯一案例 |
| `packet/batches/batch_*.jsonl` | 两版实验全部策略的 399 个唯一案例，每批最多 25 个 |
| `MODEL_REVIEW_PROMPT.md` | 给大模型预填建议的任务说明；模型不能代替人批准 |
| `packet/review_form.jsonl` | 空白审核表；复制到包外再编辑 |
| `packet/organizer/occurrences.jsonl` | 案例到原 run/record/claim 的对应；包含方法名，初审时不要提供给模型或评分者 |
| `packet/manifest.json` | 两版来源、各策略 pending 原因和原文件哈希 |
| `packet/sources/` | 压缩保存原始日志、评分、trace、gold；下载后可独立复现评分 |
| `review_tools.py` | 校验、解包、导出人工批准的映射、运行固定 evaluator |
| `evaluator/` | B `ea390574eadd301354d5de46f0d28d328cca5bad` 的未修改代码，仅作历史复现 |

原始完整文本输入共两份 policy log，各含 9,000 次运行，覆盖全部策略。旧版和 TTS 版没有混合计分。
399 个案例对应 3,114 个复核出现位置：337 个声明映射案例、62 个整次运行裁决案例。
仅当问题、gold、拆题、实际表达、目标声明、可见证据和待复核原因相同才去重。
不同日程或串并行版本的时间仍保留在原始日志；相同语义审核不等于独立样本增加。
这不是新的独立测试集，也不是已经完成的人工标注。

## 截图里的数字是什么

| 版本 / 策略 | 完成未知 / 900 | Pending 声明 | 无明确关系映射 | 多个 gold 候选 | 缺值 | 值不在正文 |
|---|---:|---:|---:|---:|---:|---:|
| 旧文字 LoRA 并发 | 294 | 321 | 275 | 41 | 5 | 0 |
| 最新 TTS LoRA 并发 | 286 | 310 | 267 | 38 | 5 | 0 |
| 旧文字 Wait-All | 63 | 30 | 0 | 0 | 0 | 30 |
| 最新 TTS Wait-All | 63 | 30 | 0 | 0 | 0 | 30 |

Wait-All 每版另有 38 次运行因同一个 gold 单元出现不同值而需要裁决，不在那 30 条 pending 声明里。
这些也已入包，不能只复核 LoRA。321 是声明数、294 是运行数，不是 321 道题，也不是 LoRA 训练日志。

当前 evaluator 对模型拆题单元不能直接采用同名 gold ID；同名 `u1` 不保证问的是同一件事。
按答案值找候选会让错误值难以映射，部分错误进入 pending 而非错误分母。
关系映射必须先判断实体和关系，答错的值也应映射到正确关系后计错。
一条中间声明待复核还可能使整次完成状态未知；修复这个耦合属于 B 后续评分代码工作。

## 大模型和人的分工

可以让大模型批量建议 `proposed_gold_unit_id`、给出依据、指出无法处理的问题。
人逐条核对问题、实际发言、拆题描述、gold 关系和当时可见证据，然后决定是否批准。
必须同时检查正确、错误、拒答、无法对应的输出。模型建议不默认正确，置信度不自动转换成批准。

每个案例的证据仅来自当次决策的 `evidence_snapshot_ids`；构建时逐条检查未读取未来证据。
gold 的 expected_answer 是评分参照，不是“当时模型已经有证据”的证明。
模型建议和人工判断分开保存，模型名、审核者、日期和理由都保留。
这种流程应描述为“模型辅助、人工核验”，不能描述为独立双人盲标。

### 可以由现有映射接口解决

- `claim_mapping_required`：确定回答描述的是哪个实体的哪个关系。
- `ambiguous_gold_value`：多个单元恰好有同样的值，通过关系和上下文选择。

映射不代表答案正确。导出文件只指定 `gold_unit_id`，不改原值、正文、引用和时间。
错误答案会继续由 B 计错。不要为了匹配 gold 修改原始回答。

### 单靠映射不能解决

- `missing_claim_value`：原结构化记录缺值，现有评分器会在读取映射前留空。
- `value_not_found_in_claim_text`：元数据和实际表达不一致，或者需要语义等价识别。
- `run_adjudication`：多个答案、纠正或错误映射造成的冲突；要由 B 明确裁决规则。
- gold 单元以外的额外事实、缺失的全文声明、gold 错误及新的语义别名。

这些保留为 `needs_b_adjudication`，不能编一个映射清除 pending，也不能未经确认改金标准。
本包不保证覆盖评分器未抽取的所有正文事实；主实验的完整语义评分仍是后续工作。

## 如何审核

1. 先处理 `priority_piper_tts.jsonl`；需要解释截图时再处理旧版。全部方法最终都应覆盖。
2. 只把案例和 `MODEL_REVIEW_PROMPT.md` 提供给大模型。每批建议最多 25 个，复杂项可进一步拆小。
3. 复制 `review_form.jsonl` 到包外。模型填入建议，并设 `review_status: model_proposed`。
4. 人逐条检查；接受时设 `human_approved`，填写本人 `reviewer`、`reviewed_at`、`reason`。
5. 不确定的保持 pending。非映射问题留给 B；不得将所有建议整体批准而不检查。
6. 导出批准的映射，运行原 evaluator，保留原分数与复核后分数并列比较。

原packet审核表保持原状态，没有人工批准或已消除的未知分数。新增reports为独立的AI分析建议，尚未导入审核表或正式评分。

## 下载后运行

从仓库根目录执行，全部使用 Python 标准库，不需要 GPU 或付费 API。

```bash
python3 a_work/scoring_review/review_tools.py verify --packet a_work/scoring_review/packet

# 只复现原始评分，不应用任何人工判断。输出目录必须是新的。
python3 a_work/scoring_review/review_tools.py rescore \
  --packet a_work/scoring_review/packet \
  --out a_work/results/analysis/scoring_original_reproduced_v1

# 审核表放包外，例如 /tmp/scoring_reviews.jsonl，保留输入包不可变。
python3 a_work/scoring_review/review_tools.py export-approved \
  --packet a_work/scoring_review/packet \
  --reviews /tmp/scoring_reviews.jsonl \
  --out a_work/results/analysis/scoring_approved_mappings_v1

python3 a_work/scoring_review/review_tools.py rescore \
  --packet a_work/scoring_review/packet \
  --approved a_work/results/analysis/scoring_approved_mappings_v1 \
  --out a_work/results/analysis/scoring_after_review_v1
```

工具拒绝覆盖已有输出。原始日志与压缩文件都校验 SHA256；人工映射绑定原 policy log。
恢复的原始 `run_scores`、`claim_scores`、`review_queue` 必须逐字节一致，否则原评分复现失败。
最终指标修复须在 B 的 `b-data-eval` 分支完成；不要修改这里的固定 evaluator 后冒充原版。
原始结果和复核后结果都保留，公开可评分分母、完成未知数和剩余原因。

## 当前工作边界

该交接只解决评分复核的可访问性与操作流程。它没有完成独立人评、没有修好 B evaluator，
也没有隔离 judge、生成输入和说话时机三个因素。后续仍需相同判断生成流程的 Wait-All 对照。
当前学习率实验分支与工作区保留，不把本次交接混入训练提交。
