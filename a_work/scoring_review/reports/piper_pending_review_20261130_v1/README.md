# Pending逐条复核报告 · 2026-11-30

覆盖 **TTS LoRA 310条 + 旧文字Wait-All 30条 + TTS Wait-All 30条，共370条**，涉及128道不同题目。
逐组分析177组，全部原始出现位置逐条保留。

**状态：`model_proposed`，人工批准0条。** 本报告是AI辅助比对建议，没有修改原始回答、gold、评分器或正式分数，也不是全量准确率报告。
本次发布经用户明确要求，包含报告中的标准答案、证据对照和模型原文。

## 如何阅读

- **GitHub直接阅读：** 使用下方分卷索引，每卷10条。每条都有问题、模型原文和值、pending原因、gold单元、证据及中文分析。
- **搜索/筛选全部条目：** 下载 [report.html](report.html)，在本地浏览器打开。GitHub文件页本身不会运行HTML脚本。
- **表格审阅：** 下载 [CSV逐条表](per_claim_review.csv)，或读取 [JSONL逐条表](per_claim_review.jsonl)。
- [完整Markdown](report.md) · [汇总](summary.json) · [来源](provenance.json) · [原校验](validation.json) · [发布清单](publication_manifest.json) · [文件SHA256](checksums.json)

## 主要发现

LoRA原始原因是267条未建立关系映射、38条多个gold候选、5条缺值。
以下是AI提出的互斥主分类；一条声明可能同时有引用、表达或拆分问题，必须阅读逐条说明。

| LoRA主分类 | 条数 |
|---|---:|
| 名称、别名或答案粒度差异，需语义裁决 | 105 |
| 答案错误／人物、关系或比较方向错误 | 100 |
| 关系可对齐且值匹配，引用与依赖另查 | 38 |
| 拆分／集合成员／字段投影与gold结构不一致 | 13 |
| 题目要求与gold粒度／范围可能不一致 | 12 |
| 回答了gold未收录的关系或额外中间事实 | 11 |
| 答案类型或表示方式与gold不同 | 10 |
| 结构化值缺失，原文也未给出所需值 | 5 |
| 题目实体约束或gold选择可能有歧义 | 3 |
| 断言缺少所引证据的直接支持 | 3 |
| 只表达了标准答案的一部分 | 2 |
| 结构化值与实际表达矛盾或错位 | 2 |
| 遗漏至少／至多等限定，断言过强 | 2 |
| 未筛选候选或给出过多、不受支持的答案 | 2 |
| 重复问题／槽位，没有实际给出答案 | 2 |

“名称或粒度差异”不自动等于判对；“值匹配且关系可对齐”不代表原时点证据充分。
Wait-All两版共60条也逐条审核：包括单复数、所有格、单位表达等漏匹配，以及元数据冲突和实际错误。
没有依据这批pending计算或比较LoRA与Wait-All的整体正确率。

## 参照与限制

参照为原实验 `eval-revised-v1`，固定B提交 `ea390574eadd301354d5de46f0d28d328cca5bad`，没有换用11月29日的新SFT gold。
370条原候选列表和pending触发分支均由固定评分函数重现。原文、值、引用及run/record/claim索引保持一致。
原完整packet、decision_time_s、evidence_snapshot_ids及前置模型调用未提供；可见性及错误产生阶段保留未知。
报告中的“所有事件可见”的条件诊断只是引用支持上界，不是原时点的正式重评分。
每版Wait-All另外38次运行级冲突不在本次60条pending清单范围；后续仍需B及人工裁决。

## 全部370条分卷索引

`L001–L310`对应TTS LoRA原文件行号；`WL001–WL030`为旧文字Wait-All；`WT001–WT030`为TTS Wait-All。

| 卷 | 条目 | 来源 |
|---|---|---|
| 01 | [L001–L010](parts/01_L001-L010.md) | TTS LoRA |
| 02 | [L011–L020](parts/02_L011-L020.md) | TTS LoRA |
| 03 | [L021–L030](parts/03_L021-L030.md) | TTS LoRA |
| 04 | [L031–L040](parts/04_L031-L040.md) | TTS LoRA |
| 05 | [L041–L050](parts/05_L041-L050.md) | TTS LoRA |
| 06 | [L051–L060](parts/06_L051-L060.md) | TTS LoRA |
| 07 | [L061–L070](parts/07_L061-L070.md) | TTS LoRA |
| 08 | [L071–L080](parts/08_L071-L080.md) | TTS LoRA |
| 09 | [L081–L090](parts/09_L081-L090.md) | TTS LoRA |
| 10 | [L091–L100](parts/10_L091-L100.md) | TTS LoRA |
| 11 | [L101–L110](parts/11_L101-L110.md) | TTS LoRA |
| 12 | [L111–L120](parts/12_L111-L120.md) | TTS LoRA |
| 13 | [L121–L130](parts/13_L121-L130.md) | TTS LoRA |
| 14 | [L131–L140](parts/14_L131-L140.md) | TTS LoRA |
| 15 | [L141–L150](parts/15_L141-L150.md) | TTS LoRA |
| 16 | [L151–L160](parts/16_L151-L160.md) | TTS LoRA |
| 17 | [L161–L170](parts/17_L161-L170.md) | TTS LoRA |
| 18 | [L171–L180](parts/18_L171-L180.md) | TTS LoRA |
| 19 | [L181–L190](parts/19_L181-L190.md) | TTS LoRA |
| 20 | [L191–L200](parts/20_L191-L200.md) | TTS LoRA |
| 21 | [L201–L210](parts/21_L201-L210.md) | TTS LoRA |
| 22 | [L211–L220](parts/22_L211-L220.md) | TTS LoRA |
| 23 | [L221–L230](parts/23_L221-L230.md) | TTS LoRA |
| 24 | [L231–L240](parts/24_L231-L240.md) | TTS LoRA |
| 25 | [L241–L250](parts/25_L241-L250.md) | TTS LoRA |
| 26 | [L251–L260](parts/26_L251-L260.md) | TTS LoRA |
| 27 | [L261–L270](parts/27_L261-L270.md) | TTS LoRA |
| 28 | [L271–L280](parts/28_L271-L280.md) | TTS LoRA |
| 29 | [L281–L290](parts/29_L281-L290.md) | TTS LoRA |
| 30 | [L291–L300](parts/30_L291-L300.md) | TTS LoRA |
| 31 | [L301–L310](parts/31_L301-L310.md) | TTS LoRA |
| 32 | [WL001–WL010](parts/32_WL001-WL010.md) | 旧文字Wait-All |
| 33 | [WL011–WL020](parts/33_WL011-WL020.md) | 旧文字Wait-All |
| 34 | [WL021–WL030](parts/34_WL021-WL030.md) | 旧文字Wait-All |
| 35 | [WT001–WT010](parts/35_WT001-WT010.md) | TTS Wait-All |
| 36 | [WT011–WT020](parts/36_WT011-WT020.md) | TTS Wait-All |
| 37 | [WT021–WT030](parts/37_WT021-WT030.md) | TTS Wait-All |
