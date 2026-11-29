# Batch 1–5 审核结果

用户于 2026-11-29 确认 batch1–5 已完成人工审核，共 150 题和 412 个单元。按各题当前 Note 同步审核状态和说明，原题、context、旧 gold 和原始拆题保留。

## 每批结果

| Batch | 题数 | 单元数 | 重点核对的批内题号 | 当前标注 |
|---|---:|---:|---|---|
| 01 | 30 | 77 | 无单独列出的疑点 | [batch_01.md](batch_01/batch_01.md) |
| 02 | 30 | 82 | 17 | [batch_02.md](batch_02/batch_02.md) |
| 03 | 30 | 85 | 6 | [batch_03.md](batch_03/batch_03.md) |
| 04 | 30 | 93 | 15、21、22 | [batch_04.md](batch_04/batch_04.md) |
| 05 | 30 | 75 | 无单独列出的疑点 | [batch_05.md](batch_05/batch_05.md) |

以下五题均已纳入人工审核：两题按证据不足保留 UNRESOLVED，三题采用已确认解释。当前 Note 已同步至 JSON，审核状态为 `reviewed`。

## 采用的规则

- 新旧含义、目标和依赖一致时，沿用核对后的旧答案和证据，不按编号直接复制。
- 新旧都合理时保留新版，标签跟新单元对齐；合并多跳时，相关证据都需要。
- 新版实体、关系、目标或题型不合理时，改正或采用旧拆法；原始拆题留在 `raw_decomposition`。
- 原题、train/dev 归属、旧 gold 和完整 context 不变，审核意见记录在 Note 并同步至 JSON 的 `annotation_review.human_note`。
- 证据不足先留 null，不能因旧 gold 有答案就当作有证据；依赖未解决时，下游也保持 UNRESOLVED。
- 当前为单元标注，逐时刻标签还没有重建。

## 五题的处理结论

| 位置 | 当前处理 | 处理依据 |
|---|---|---|
| [batch 02 第 17 题](batch_02/batch_02.md) | u1 留 null，u2 受依赖阻塞，按证据不足保持 UNRESOLVED | d5s0 未明确 Cosima 是生母；d10s0 只证明 Cosima 的父亲是 Franz Liszt，不能补上缺失的母女关系。 |
| [batch 03 第 6 题](batch_03/batch_03.md) | u1 为 LDS Church，u2 按证据不足留 null/UNRESOLVED | d1s0 说明出版者；d10s4 只说 Joseph Smith 创立 movement，未说明他创立该出版者教会，不能直接复制旧答案。 |
| [batch 04 第 15 题](batch_04/batch_04.md) | 去掉单元描述中的 song，保留两步及答案 American | 作品由标题 Revolver (Lewis Black EP) 明确定位；d5s0 对应 Lewis Black，d4s0 明确为 American。song 是类型误写，不影响人物和国籍。 |
| [batch 04 第 21 题](batch_04/batch_04.md) | country of origin 改为 nationality，两人均为 American，结论 yes | 沿用旧 gold 的国籍口径，d2s0、d6s0 均支持 American；Italian-born 表示出生地信息，不参与本题国籍比较。 |
| [batch 04 第 22 题](batch_04/batch_04.md) | 出生日期为 13 June 1978，答案 Lenore Glen Offord，源文保留 | d10s2 明确死亡日期为 1 January 2011，可解释 d10s0 的日期连写；另一人出生于 October 24, 1905，比 1978 年早。 |

前两题按证据不足保持 UNRESOLVED，不把旧 gold 的候选值当作有证据的答案。后三题按作品类型、国籍口径和日期解析给出明确答案。

## 其他主要修正

- batch 01 第 20 题：把“母亲的父亲”修正为 Elizabeth 本人的父亲；删除只说明母亲丈夫身份的 d9s0 替代支持。
- batch 02 第 9 题、batch 03 第 5/19 题：将带逗号的完整地名视为一个实体，去掉多余比较对象。
- batch 02 第 30 题：寿命比较使用生卒日期，不能只比较死亡日期。
- batch 03 第 2 题：新旧 u1/u2 顺序相反，按实体交换答案与证据。
- batch 05 第 10 题：去掉未定义的 member 1/member 2，采用成员识别→获奖成员两步。
- batch 05 第 19 题：修正 necessary 目标，回答节日名称，而不是哲学家。
- batch 05 第 30 题：保留新“季→Region 1 DVD→日期”结构，分别标注 season 5、DVD 对象和 December 21, 2004。
- 九题保留合并国籍单元，联合电影→导演和导演→国籍证据，不恢复旧五单元。
- batch 05 第 6/12 题保留 single，证据必须覆盖全部条件；第 25 题保留两个必要刊物类型单元。
- batch 05 第 24/27 题保留 single，不再为题目已经给出的实体复制旧识别依赖。

## 证据不足与特殊标记

五个单元答案为 null：batch 02 第 17 题 u1、batch 03 第 6 题 u2，以及 batch 05 第 7/11/13 题的缺证据候选。

batch 05 第 7/11/13 题的最终选择保留 `by_presupposition` 和 `presupposition_sets`：按二选一条件，有证据的一方可以支持选择，另一方仍为 UNRESOLVED，不能填成已证实的 no。batch 05 第 9 题保留职业定义介绍的 `by_omission`。

## 检查结果
逐题决定见 [decisions_batch01_05.json](annotation_audit/decisions_batch01_05.json)，检查结果见 [validation_batch01_05.json](annotation_audit/validation_batch01_05.json)，修改前标识见 [before_batch01_05.json](annotation_audit/before_batch01_05.json)。
