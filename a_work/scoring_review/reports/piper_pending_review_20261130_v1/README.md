# 各方法pending逐条比对

| 方法 | pending声明数 | 涉及题目数 |
|---|---:|---:|
| LoRA | 310 | 122 |
| Wait-All（两版合计） | 60 | 11 |
| Fixed-Progress | 30 | 11 |
| First-Evidence | 32 | 14 |
| Time-Only | 31 | 16 |
| Prompt | 326 | 128 |

题目数在各方法内部去重，跨方法不可相加。Wait-All包含两版记录，每版30条、11道题。

- [完整HTML](report.html)：下载后用浏览器打开，可搜索、筛选和展开。
- [完整Markdown](report.md) · [方法说明、分类表与例子](methods_analysis.md)
- [CSV逐条表](per_claim_review.csv) · [JSONL逐条表](per_claim_review.jsonl)
- [统计](summary.json) · [来源](provenance.json) · [核验](validation.json)

## LoRA：310条

| 分类（不是最终正确率） | 条数 |
|---|---:|
| 名称、同义词或答案粒度差异 | 105 |
| 答案、人物关系或比较结论错误 | 100 |
| 相同答案值对应多个关系，需要映射消歧 | 38 |
| 拆分、集合成员或字段投影与gold结构不同 | 13 |
| 题目要求与gold范围或粒度可能不一致 | 12 |
| 回答了gold未收录的关系或中间事实 | 11 |
| 答案类型、单位或表示方式不同 | 10 |
| 结构化值缺失，正文也没有所需答案 | 5 |
| 题目实体或gold选择有歧义 | 3 |
| 断言或附带解释缺少引用支持 | 3 |
| 只表达了标准答案的一部分 | 2 |
| 结构化值与正文矛盾或错位 | 2 |
| 遗漏近似、至少或至多等限定，断言过强 | 2 |
| 多给了未筛选或不受支持的内容 | 2 |
| 重复问题或表示未知，没有给出目标答案 | 2 |

## Wait-All：两版共60条

| 分类（不是最终正确率） | 条数 |
|---|---:|
| 正文词形、所有格、单位或隐式表达导致漏匹配 | 36 |
| 结构化值与正文矛盾或错位 | 8 |
| 答案、人物关系或比较结论错误 | 6 |
| 只表达了标准答案的一部分 | 4 |
| 名称、同义词或答案粒度差异 | 4 |
| 多给了未筛选或不受支持的内容 | 2 |

## Fixed-Progress：30条

| 分类（不是最终正确率） | 条数 |
|---|---:|
| 正文词形、所有格、单位或隐式表达导致漏匹配 | 18 |
| 结构化值与正文矛盾或错位 | 4 |
| 答案、人物关系或比较结论错误 | 3 |
| 只表达了标准答案的一部分 | 2 |
| 名称、同义词或答案粒度差异 | 2 |
| 多给了未筛选或不受支持的内容 | 1 |

这30条与TTS Wait-All的对应声明语义内容相同，复用分析，保留各自运行索引和发言时间。方法流程及例子见方法分析文档。

## First-Evidence：32条

| 分类（不是最终正确率） | 条数 |
|---|---:|
| 正文词形、所有格、单位或隐式表达导致漏匹配 | 10 |
| 答案、人物关系或比较结论错误 | 9 |
| 名称、同义词或答案粒度差异 | 4 |
| 重复问题或表示未知，没有给出目标答案 | 4 |
| 只表达了标准答案的一部分 | 2 |
| 结构化值与正文矛盾或错位 | 2 |
| 多给了未筛选或不受支持的内容 | 1 |

## Time-Only：31条

| 分类（不是最终正确率） | 条数 |
|---|---:|
| 正文词形、所有格、单位或隐式表达导致漏匹配 | 14 |
| 答案、人物关系或比较结论错误 | 6 |
| 名称、同义词或答案粒度差异 | 3 |
| 结构化值与正文矛盾或错位 | 3 |
| 只表达了标准答案的一部分 | 2 |
| 重复问题或表示未知，没有给出目标答案 | 2 |
| 多给了未筛选或不受支持的内容 | 1 |

## Prompt：326条

| 分类（不是最终正确率） | 条数 |
|---|---:|
| 名称、同义词或答案粒度差异 | 142 |
| 答案、人物关系或比较结论错误 | 88 |
| 相同答案值对应多个关系，需要映射消歧 | 40 |
| 拆分、集合成员或字段投影与gold结构不同 | 13 |
| 答案类型、单位或表示方式不同 | 9 |
| 题目要求与gold范围或粒度可能不一致 | 8 |
| 回答了gold未收录的关系或中间事实 | 8 |
| 遗漏近似、至少或至多等限定，断言过强 | 6 |
| 多给了未筛选或不受支持的内容 | 4 |
| 只表达了标准答案的一部分 | 2 |
| 重复问题或表示未知，没有给出目标答案 | 2 |
| 正文已有答案，但结构化值缺失 | 1 |
| 题目实体或gold选择有歧义 | 1 |
| 断言或附带解释缺少引用支持 | 1 |
| 结构化值缺失，正文也没有所需答案 | 1 |

## 逐条阅读索引

GitHub文件页不运行HTML脚本，可用下方分卷直接阅读。所有分析为model_proposed，尚未人工批准，不是正式重评分。

| 卷 | 条目 | 方法 |
|---|---|---|
| 1 | [L001–L010](parts/01_L001-L010.md) | LoRA |
| 2 | [L011–L020](parts/02_L011-L020.md) | LoRA |
| 3 | [L021–L030](parts/03_L021-L030.md) | LoRA |
| 4 | [L031–L040](parts/04_L031-L040.md) | LoRA |
| 5 | [L041–L050](parts/05_L041-L050.md) | LoRA |
| 6 | [L051–L060](parts/06_L051-L060.md) | LoRA |
| 7 | [L061–L070](parts/07_L061-L070.md) | LoRA |
| 8 | [L071–L080](parts/08_L071-L080.md) | LoRA |
| 9 | [L081–L090](parts/09_L081-L090.md) | LoRA |
| 10 | [L091–L100](parts/10_L091-L100.md) | LoRA |
| 11 | [L101–L110](parts/11_L101-L110.md) | LoRA |
| 12 | [L111–L120](parts/12_L111-L120.md) | LoRA |
| 13 | [L121–L130](parts/13_L121-L130.md) | LoRA |
| 14 | [L131–L140](parts/14_L131-L140.md) | LoRA |
| 15 | [L141–L150](parts/15_L141-L150.md) | LoRA |
| 16 | [L151–L160](parts/16_L151-L160.md) | LoRA |
| 17 | [L161–L170](parts/17_L161-L170.md) | LoRA |
| 18 | [L171–L180](parts/18_L171-L180.md) | LoRA |
| 19 | [L181–L190](parts/19_L181-L190.md) | LoRA |
| 20 | [L191–L200](parts/20_L191-L200.md) | LoRA |
| 21 | [L201–L210](parts/21_L201-L210.md) | LoRA |
| 22 | [L211–L220](parts/22_L211-L220.md) | LoRA |
| 23 | [L221–L230](parts/23_L221-L230.md) | LoRA |
| 24 | [L231–L240](parts/24_L231-L240.md) | LoRA |
| 25 | [L241–L250](parts/25_L241-L250.md) | LoRA |
| 26 | [L251–L260](parts/26_L251-L260.md) | LoRA |
| 27 | [L261–L270](parts/27_L261-L270.md) | LoRA |
| 28 | [L271–L280](parts/28_L271-L280.md) | LoRA |
| 29 | [L281–L290](parts/29_L281-L290.md) | LoRA |
| 30 | [L291–L300](parts/30_L291-L300.md) | LoRA |
| 31 | [L301–L310](parts/31_L301-L310.md) | LoRA |
| 32 | [WL001–WL010](parts/32_WL001-WL010.md) | Wait-All |
| 33 | [WL011–WL020](parts/33_WL011-WL020.md) | Wait-All |
| 34 | [WL021–WL030](parts/34_WL021-WL030.md) | Wait-All |
| 35 | [WT001–WT010](parts/35_WT001-WT010.md) | Wait-All |
| 36 | [WT011–WT020](parts/36_WT011-WT020.md) | Wait-All |
| 37 | [WT021–WT030](parts/37_WT021-WT030.md) | Wait-All |
| 38 | [F001–F010](parts/38_F001-F010.md) | First-Evidence |
| 39 | [F011–F020](parts/39_F011-F020.md) | First-Evidence |
| 40 | [F021–F030](parts/40_F021-F030.md) | First-Evidence |
| 41 | [F031–F032](parts/41_F031-F032.md) | First-Evidence |
| 42 | [T001–T010](parts/42_T001-T010.md) | Time-Only |
| 43 | [T011–T020](parts/43_T011-T020.md) | Time-Only |
| 44 | [T021–T030](parts/44_T021-T030.md) | Time-Only |
| 45 | [T031–T031](parts/45_T031-T031.md) | Time-Only |
| 46 | [P001–P010](parts/46_P001-P010.md) | Prompt |
| 47 | [P011–P020](parts/47_P011-P020.md) | Prompt |
| 48 | [P021–P030](parts/48_P021-P030.md) | Prompt |
| 49 | [P031–P040](parts/49_P031-P040.md) | Prompt |
| 50 | [P041–P050](parts/50_P041-P050.md) | Prompt |
| 51 | [P051–P060](parts/51_P051-P060.md) | Prompt |
| 52 | [P061–P070](parts/52_P061-P070.md) | Prompt |
| 53 | [P071–P080](parts/53_P071-P080.md) | Prompt |
| 54 | [P081–P090](parts/54_P081-P090.md) | Prompt |
| 55 | [P091–P100](parts/55_P091-P100.md) | Prompt |
| 56 | [P101–P110](parts/56_P101-P110.md) | Prompt |
| 57 | [P111–P120](parts/57_P111-P120.md) | Prompt |
| 58 | [P121–P130](parts/58_P121-P130.md) | Prompt |
| 59 | [P131–P140](parts/59_P131-P140.md) | Prompt |
| 60 | [P141–P150](parts/60_P141-P150.md) | Prompt |
| 61 | [P151–P160](parts/61_P151-P160.md) | Prompt |
| 62 | [P161–P170](parts/62_P161-P170.md) | Prompt |
| 63 | [P171–P180](parts/63_P171-P180.md) | Prompt |
| 64 | [P181–P190](parts/64_P181-P190.md) | Prompt |
| 65 | [P191–P200](parts/65_P191-P200.md) | Prompt |
| 66 | [P201–P210](parts/66_P201-P210.md) | Prompt |
| 67 | [P211–P220](parts/67_P211-P220.md) | Prompt |
| 68 | [P221–P230](parts/68_P221-P230.md) | Prompt |
| 69 | [P231–P240](parts/69_P231-P240.md) | Prompt |
| 70 | [P241–P250](parts/70_P241-P250.md) | Prompt |
| 71 | [P251–P260](parts/71_P251-P260.md) | Prompt |
| 72 | [P261–P270](parts/72_P261-P270.md) | Prompt |
| 73 | [P271–P280](parts/73_P271-P280.md) | Prompt |
| 74 | [P281–P290](parts/74_P281-P290.md) | Prompt |
| 75 | [P291–P300](parts/75_P291-P300.md) | Prompt |
| 76 | [P301–P310](parts/76_P301-P310.md) | Prompt |
| 77 | [P311–P320](parts/77_P311-P320.md) | Prompt |
| 78 | [P321–P326](parts/78_P321-P326.md) | Prompt |
| 79 | [FP001–FP010](parts/79_FP001-FP010.md) | Fixed-Progress |
| 80 | [FP011–FP020](parts/80_FP011-FP020.md) | Fixed-Progress |
| 81 | [FP021–FP030](parts/81_FP021-FP030.md) | Fixed-Progress |
