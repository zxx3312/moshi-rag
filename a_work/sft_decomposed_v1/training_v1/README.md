# 审核后 SFT 数据构建 v1

来源：10 个 reviewed batch，共 300 题，784 个单元。按 sample_id 核对 B 原实际 SFT 的题目划分，保持 train 243 / dev 57。父目录 train.json/dev.json 是原始拆题，不是本次输入。

| 文件 | 内容 |
|---|---|
| gold_sft.jsonl | 汇总后的 300 题单元标注；含 split、问题、答案、证据及适用的特殊推理字段 |
| traces_train.jsonl / traces_dev.jsonl | 729 / 171 条训练模拟 trace；每题 3 种文档顺序 |
| supervision_train.jsonl / supervision_dev.jsonl | 7290 / 1689 个完整逐时刻快照；含可见证据 ID、各单元标签及充分性状态 |
| sft_train.jsonl / sft_dev.jsonl | 筛选后的 1938 / 481 条 messages 格式 Judge SFT 样本 |
| manifest.json | 来源提交、输入/产物 SHA256、设置、标签统计及空答案/不完整问题清单 |

## Trace

沿用旧构建方案 seed=42，每题随机排列文档 3 次，每秒到达一个完整文档，句子 ID 始终为原 dNsM。每步只暴露已到达的句子和文档标题。保留所有文档，包括干扰文档。不同问题文档数不同，因此总快照为 8979 而非 9000。时间为训练增强的模拟时间，不是检索性能或正式延迟实验。

## 监督标签规则

1. 正常支持：某个 support_sets 内层集合全部可见，且所有 depends_on 单元已 SUPPORTED，才标 SUPPORTED，输出 expected_answer 和该集合引用。
2. 外层多个支持集合为 OR，内层多个证据为 AND。`[[]]` 仅用于依赖推导结论，其引用为依赖单元引用的并集；`[]` 表示没有直接支持路径。
3. 已审核的 presupposition_sets：某一组全部可见，且至少一个依赖已支持（无依赖时无需此条件），允许预设支持，并标 by_presupposition=true。只使用标注中明确保留的路径。
4. by_omission 随已审核的定义性介绍支持路径迁移，不自动为其他问题扩展省略推理。
5. 其他情况标 UNRESOLVED，value=null，citations=[]。回答 no 可以是 SUPPORTED，不等于 CONTRADICTED。当前 gold 未给冲突标签，因此不自动生成 CONTRADICTED。
6. 6 个 null 答案单元均无支持路径；全部快照保持 UNRESOLVED。3 道题完整 context 下必要单元仍未解决，详见 manifest；保留它们用于学习证据不足，不强行丢弃或补答案。

例如 batch 8 第 1 题：仅见 d2s2 时 u1 不成立；d2s2、d4s0 同时可见时 u1=TAAG Angola Airlines；u1 成立且 d4s2 可见时 u2=1975。若 d4s2 先到，u2 仍被依赖阻塞。

## SFT 输入与筛选

使用当前工作区 A turntaking.judge.judge_messages(with_examples=False)，固定其源码 SHA256，不使用旧 origin/a-prompt-judge，不重复追加旧提示词扩展。输入只有问题、无答案的单元描述/依赖、当时可见证据；gold 只交给标签生成器，不进入用户提示。输出为 unit_id/label/value/citations/by_omission/by_presupposition。

每题去重相同可见证据集合，优先保留标签变化或依赖阻塞变化时刻；最多添加 2 个无变化快照，最多 10 条，始终保留 1 条完整 context 样本。完整逐时刻标签仍全部保存在 supervision 文件，未因 SFT 筛选丢失。

## 验证与复现

8979 个快照的标签、值、引用及特殊标记与当前 OracleJudge 完全一致，0 分歧；独立回读验证 2419 个 SFT 目标与快照一致、无未来引用、300 题无遗漏/划分交叉、每题有完整 context 样本、null 答案始终未解决。源文件哈希不变。命令退出码 0；未运行训练或 GPU 任务。

从仓库根目录运行（输出目录已存在时拒绝覆盖）：

```bash
python3 a_work/build_reviewed_sft.py --out /tmp/reviewed_sft_rebuild
```

构建程序仅导入 B build_sft.py 的纯函数，不执行其 main，不读取 debug/预留评测集。仅读取原 SFT 划分与 SFT candidates。原 B 文件和审核 batch 不变。正式训练前还应使用训练脚本核对 tokenizer 长度限制与训练参数。

## 新旧 gold 对比

[gold_structure_comparison.md](gold_structure_comparison.md)：30 题单元结构变化（train 27 / dev 3）的完整清单、10 题查询顺序调整，以及关键答案/证据处理说明。只比较最终 gold，不把原始拆题器差异当成最终修改。
