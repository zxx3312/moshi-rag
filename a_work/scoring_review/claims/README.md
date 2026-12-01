# 需要审核的 claim

用户已明确要求将待审核声明发布到 GitHub。本目录受 Git 跟踪，不在被忽略的 results/ 或 packet/ 中。
这里是原始 pending 工作清单，没有模型预填结果，也没有人工批准。

2026-11-30的逐条AI比对见 [报告总览](../reports/piper_pending_review_20261130_v1/README.md)：TTS LoRA310条、两版Wait-All各30条、Fixed-Progress30条、First-Evidence32条、Time-Only31条、Prompt326条。Prompt仅保留用户指定的一份结果，统一显示为Prompt。Fixed-Progress来源为all_pending_claims.jsonl，报告按FP001–FP030单列；与TTS Wait-All对应内容相同，复用分析但保留各自原始运行记录。各方法的题目数、分类与例子见 [单独分析](../reports/piper_pending_review_20261130_v1/methods_analysis.md)。原清单保持不变，报告均为model_proposed，尚未人工批准或重新计入正式分数；用户已明确要求上传该报告的更新。

| 文件 | 内容 |
|---|---|
| `legacy_text/lora_pending_claims.jsonl` | 截图中的旧文字主实验，LoRA 并发策略321条 |
| `piper_tts/lora_pending_claims.jsonl` | 最新TTS主实验，同一策略310条，优先审核 |
| `<版本>/wait_all_pending_claims.jsonl` | Wait-All的30条pending，双方都需审核 |
| `<版本>/wait_all_conflicts.jsonl` | Wait-All另有38次运行因多个值需裁决 |
| `<版本>/all_pending_claims.jsonl` | 全部策略pending，旧版1427、新版1395条；包含上述子集，不要重复计数 |
| `manifest.json` | 来源、原日志hash、行数和各输出文件hash |

每条claim有实际发言text、模型给出的value、pending原因、sample_id、run_id、record_index、claim_index、
模型自己的controller_units和引用证据ID。没有将模型答案替换成gold答案。
本目录不包含gold答案、证据正文、完整trace、完整policy log、音频或权重。
B应按sample_id关联原实验固定版本的gold单元描述；判断事实支持还需要当时可见证据。
原B版本为 `ea390574eadd301354d5de46f0d28d328cca5bad`，不要任意换成最新gold混合评分。
完整本地数据包和获取方式见上级README。

## 大模型先整理，人工再确认

把claim与B对应的gold单元描述一起提供给模型，要求：

1. 先判断实体和关系，再建议gold_unit_id；值答错也要正确映射后计错。
2. 不能仅因为两个值相同就认为关系相同，不修改原text、value、引用或时间。
3. 缺值、正文未表达、gold外关系与运行级冲突单独说明，不能靠随便填ID清除pending。
4. 模型只给出建议和理由，状态为model_proposed；人工逐条检查后才设human_approved。

这里的原始claim格式与上级packet/batches的case格式不同。
使用review_tools.py的export-approved时，需要按完整packet的case_id和review_form审核。
如果B直接按本清单审核，人工批准后的映射按原B接口保存，包含：

- run_id、record_index、claim_index：直接复制，不能重新编号。
- gold_unit_id：人工确认的对应单元。
- source_log_sha256：manifest中该版本的原policy log hash。
- review_status、reviewer、reviewed_at、reason：记录人工批准、身份、日期及依据。

两版映射分开保存。未批准的建议不能交给评分器。
补映射不等于判正确；原B evaluator仍按原值、实际表达和引用计分。
