# 剩余工作计划

本文列出到论文初稿的工作、依赖、完成标准和运行记录。实验定义见 `experiment_spec.md`。
D 编号对应 spec 第 11 节。一次只做一步；只做部分就标“进行中”。

截止日期：待用户填写学期结束日期、目标会议截稿日期。
最后核对：2026-11-11。当前任务只处理 **P0 的文档整理和进度核对**。
**用户自行提交。助手不 commit、不 push，不自行创建其他工作区或仓库副本。**

## cascade 分支合并审查（2026-11-22，P0 状态核对）

本次仅审查 `origin/a-cascade` @ `1211833c4bb9fda3709de51c7fcac6f3d5847fa7`，
目标按仓库约定为 `origin/a-method-integration` @ `3c74cf6`。已 fetch；没有切换分支、
合并、提交、推送或启动模型。工作区仍为 `a-tts-synthesis` @ `fb08c6a`，原有未提交 TTS 改动保留。
PR #5 已合入到 `3380a7b` 的早期 A 组实现；cascade 此后另有 `c23d6ae`、`d337547`、
`1211833` 三个未合入提交。双方共同修改的 README/plan 三方文本合并检查均无冲突。

新增 `cascadesystem/` 是独立的 Tinker GPT-OSS-120B / Wikipedia / ASR-TTS 对话原型，
另有 GPT judge LoRA 训练、debug20 与最终集运行入口；不是原 Qwen 控制器的单纯语音封装。
模型、在线多轮流程及根 README 的新定位与现有 spec / CLAUDE 约定尚未对齐。
评估适配器保留 output/claim 时间为 null，评分使用 `timing_kind=unknown`，不能据此替代
A 的 TTFGI/TTCA 方法比较。未读取预留题、gold、trace 或其结果内容，也未验收最终运行。

仅用 Git 文件元数据确认：两个 `eval */artifacts/runs/` 新增 22,596 个文件，
文件内容合计约 2.63 GiB，其中 7,050 个 WAV；与结果和音频不进 git 的仓库约定不符。
这批产物应在准备合并的提交集合中拆出；普通后续删除仍会让 merge 带入已有历史。

在 Linux / Python 3.12.7 上，从固定 Git blob 内存加载源代码，使用原有测试和虚构输入，
禁用外部网络；未创建工作树或检出预留数据。cascade 187 项中 186 通过、1 error；
debug20 28 项、最终集入口的 synthetic 测试 30 项全部通过。总计 245 项，进程退出 1。
失败为 `CancellationTests.test_cancelled_turn_is_saved_without_treating_queued_speech_as_heard`：
`tts=none, play=True` 在 Linux 被 `SpeechOutput` 的 Windows 播放检查拒绝，测试随后超时。
未修改测试或实现来掩盖失败。离线测试不能证明真实 API、GPU 或声卡链路已验收。
源码 `git diff --check` 退出 2，另有四处文件末尾空行。
核查脚本与日志暂存 `/tmp/cascade_review_1211833.py`、`/tmp/cascade_review_1211833.log`。

审查结论：当前不建议整支合并。先拆分代码与实验产物，明确独立原型的研究定位并同步说明，
修复 Linux 测试问题后复核。只需要 A 方法的语音时，已有 `a-tts-synthesis` 及当前时间轴工作
更贴近该范围，无需引入整个 GPT 系统。本条仅记录审查，不推进 S1/F1 或更改实验决定。

## 开发集语音人评材料（2026-11-22，已准备）

用户要求起草 Markdown 问卷并提供人评路径。在 `a-tts-synthesis` 上新增
`a_work/human_evaluation_questionnaire.md` 和 `a_work/human_evaluation_handoff.md`。
问卷评价清晰度、等待可接受度、信息及时性、连贯性、简洁度、主观可信感及总体配对偏好；
主观可信感不解释为事实正确率，不替代 B 的证据评分。

使用作业 `12642434` 已验收的 120 条时间轴音频，无新合成或模型运行。
本地材料在 `a_work/results/human_eval/tts_timeline_debug_20261122_v1/`：
`participants.zip` 可交给评分者，包含问卷、三个清单及空白 CSV；`organizer/` 的方法映射不外发。
60 对全部保留，分成三个每份 20 对的清单，每份不重复问题；每位评分者只做一份。
方法在 A/B 的位置与先听 A/B 的交叉组合每份各 5 题。seed 20261122，映射和来源 hash 可追溯。
120 个 WAV 的复制 hash、全部 run 覆盖、清单内问题唯一性、位置与顺序平衡、
公开文本无方法映射以及 ZIP CRC 均已验证。压缩包 27,361,467 字节。
纯音频播放时长每份分别为 8.18、8.29、8.51 分钟，不含填表与重听。

材料准备对应 C2 的开发集试评，不代表独立评分已收集，也未代发给组员。
每对至少 3 位独立评分者仅为交接文档建议；正式人数、招募与统计仍待 C 组确认。
未读取预留题，未修改 A 模型与阈值、B evaluator 或正式实验指标。

## 保留等待的 TTS 时间轴（2026-11-22，实现与开发验收完成）

用户授权补齐真实语音长度与模拟等待的配对回放。在已提交的 `a-tts-synthesis`
@ `fb08c6a` 上开发，不切换分支，不修改 judge 规则、阈值或 B 评分。
`replay_speech.py` 使用同一 Piper、原有 concurrent 调度，重新跑 Wait-All 与模型拆题
LoRA 策略；没有 gold 输入。随后 `export_timeline.py` 按重算的时刻填充静音、复制源 WAV。
开发输入来自 B `a2808f1` 的 20 道 debug / 60 traces；LLM tape 来自 H100 作业
`12602396_0`，沿用 Qwen3-14B 拆题/生成及 Qwen3-4B LoRA judge，缺失请求立即失败。

CPU 作业 `12642434` 已完成，COMPLETED / 退出 0，耗时 3 分 57 秒，节点 `ccc0085`。
账号 `dilek-ic`、normal QoS、nice 0，4 CPU / 8 GB。
代码 `fb08c6a` + dirty 已冻结，输入与源文件 hash 见
`a_work/results/code_snapshots/speech_timeline_debug_h100tape_20261122_v1/manifest.json`。
实际输出 `a_work/results/audio/speech_timeline_debug_h100tape_20261122_v1/`，
`replay/` 为重放日志和原始语音，`timeline/` 为 120 条带等待音频，60 对 trace。
120/120 成功、208 个完整话段，tape misses 0、judge errors 0。
18 个冻结文件 hash 复核一致；两个新增程序与实际运行快照一致。
逐条核验原始 WAV 字节、初始与中间静音、非重叠、准备好之后才开口，以及决策证据可见性，
均通过。35 条运行存在上一话段播放期间开始的后续计算，13 条运行在检索结束前播放 Partial。
这些计数是模拟日程中的重叠，不是在线线程/声卡并发实测。
完整检查脚本和结果：
`a_work/results/analysis/speech_timeline_debug_h100tape_20261122_v1/{validate.py,validation.json}`。
当前 `fb08c6a` + dirty 的 A 测试 107 项、控制测试 19 项均退出 0；Slurm 语法检查通过。

试听例子 `custom_nasa_apollo11_long`：Wait-All 第 13.494 秒开口、第 21.493 秒结束；
主方法先短反馈，Partial 第 5.903–10.176 秒播放，Final 第 11.882–16.782 秒播放。
Final 的判断第 8 秒开始，早于 Partial 说完。此例仅用于核对音频日程，未经 B 重评分，
不能据此报告整体策略收益。音频不含用户问题本身，时间原点为用户问题结束。

计时仍为 simulated / estimated：声音长度实测，模型耗时取历史记录，TTS 准备使用首块耗时，
固定反馈预合成，证据日程仍为 controlled mock。未启用 ASR、未验证实时声卡播放和资源竞争，
不能报告 observed 的声明时间或在线全双工性能。原始语音可试听，不代替 C 组正式人评。

## 现有回答的 TTS 导出（2026-11-20）

用户要求保留 A 的拆题器、judge 和发言策略，仅迁移组员语音合成所需的功能。
`a-tts-synthesis` 从 `origin/a-method-integration` @ `3c74cf6` 创建。
`export_speech.py` 参考 `a-cascade` @ `d337547` 的句子切分与逐句播放顺序，
复用 A 的 PiperTTS，将 A 日志按 run ID 导出单句 WAV、整段 WAV、文字和索引。
空白或 Wait 不生成语音；对失败运行记录原因且继续其他运行。导出使用新的输出目录，
保留源日志与语音模型 SHA256，不调用 GPT、拆题器、judge 或评分器。

当前源码测试 103 项、控制测试 19 项通过；使用本地 Piper 实际合成 2 条现有 debug
回答成功，逐句核对源文字、动作、WAV 帧数和整段时长。试听目录为
`a_work/results/audio/tts_migration_debug_smoke_20261120_v2/`。
进一步提交 CPU 作业 `12603394`，从历史 A100 输出 `b_q1_20_gen_v7_lora` 生成
Wait-All 与 LoRA 并发策略各 60 条 debug 试听音频。冻结输入和代码位于
`a_work/results/code_snapshots/tts_debug_v7_lora_20261120_v1/`，输出位于
`a_work/results/audio/tts_debug_v7_lora_20261120_v1/`。作业 COMPLETED、退出 0，
120/120 成功；核对了 60 对相同 trace、211 句源文字及合成 WAV 拼接，全部一致。
该批次使用作业提交时的冻结导出代码。提交后补充了缺失来源时刻和意外合成异常的处理，
两处改动不改变正常输入的音频输出；最终源码增加了相应回归测试。

整段语音是离线顺序预览，句间加入固定静音，语音内时间不是检索和对话的真实墙钟延迟。
试听、发音质量、正式评测音频选择与 C 组人评尚未完成。

## TTS 与排队参数实验复核（2026-11-22）

本次在 `a-tts-synthesis`（父 `3c74cf6` + dirty）检查已有代码和结果，未提交或切换分支。
fetch 后集成分支仍是 `3c74cf6`。参数实验实现保留在 `a-dev-parameter-sweep` @ `206358a`，
这里仅记录已完成作业的只读验收，不修改阈值、模型或 B evaluator。

TTS 作业 `12603394` 为 CPU、COMPLETED、退出 0，耗时 9 分 46 秒。
再次核对 `tts_debug_v7_lora_20261120_v1`：120 条整段音频、211 条单句音频，
60 对相同 trace，Wait-All 与 LoRA 模型拆题并发策略各 60 条；源日志 hash、分句文字、
动作顺序、转录、WAV 格式和逐字节拼接全部通过。音频是 22050 Hz、单声道、16 位 PCM。
两策略整段音频中位数为 5.06 / 6.75 秒（含固定句间停顿），不代表问题结束至答完时间。
去掉额外句间停顿后，各运行实际音频时长/历史 rate 估算时长之比的中位数分别为
0.907 / 0.903；仅是这一音色、这一开发集的校准观察，不能据此统一乘系数改主实验时间。
本次重新执行 A 测试 103 项、控制测试 19 项，均退出 0；Slurm bash 语法与 diff 检查通过。
未进行人工听音质量验收，未验证实时播放、检索与合成的并发链路。

参数作业输入为 20 道 debug 题 × 三档延迟，每配置 10 个策略，共 600 条，
七组共 4200 条运行；不是 4200 道独立题。实际 GPU 均为 NVIDIA H100 80GB HBM3。
代码为 `3c74cf6` + 参数开发快照，21 个冻结文件 hash 验证一致；Qwen3-14B、
Qwen3-4B LoRA，输入来源 B `a2808f1`、evaluator `ea39057`。
快照：`a_work/results/code_snapshots/dev_thresholds_20261120_v1/`。
输出：`a_work/results/parameter_sweeps/dev_thresholds_20261120_v1/case_<N>/replay/`。
各组 `run_scores.jsonl` 均为 600 个唯一 trace-policy、status ok；validation_issues 均为空，
99 次 judge 调用均无报告错误。评分有未知项；status ok 不等于答案正确或已全部复核。

| 作业 | 配置（仅改变所列参数） | 耗时 | 实际状态 / 评分运行数 |
|---|---|---|---|
| 12602396_0 | baseline：Time 3s / Fixed 1s / Evidence 3s | 09:20 | COMPLETED，退出 0 / 600 |
| 12602396_1 | Time 1s | 08:05 | COMPLETED，退出 0 / 600 |
| 12602396_2 | Time 5s | 07:00 | COMPLETED，退出 0 / 600 |
| 12602396_3 | Fixed 3s | 06:45 | COMPLETED，退出 0 / 600 |
| 12602396_4 | Fixed 5s | 07:37 | COMPLETED，退出 0 / 600 |
| 12602396_5 | Evidence 1s | 06:38 | COMPLETED，退出 0 / 600 |
| 12602396_6 | Evidence 5s | 07:25 | COMPLETED，退出 0 / 600 |

Time-Only 的 1 / 3 / 5 秒配置：必要单元 EM 在可评分运行上分别为
49.02%（51/60）、64.91%（57/60）、64.91%（57/60）；
已记录有依据完整回答分别 14/60、27/60、27/60，完成状态未知分别 9、3、3 条。
long 场景第二批证据第 8 秒到达，三种阈值都没有已记录有依据完整回答；
从 3 秒改到 5 秒时，4 条能计算首事实时间的运行中位数由 5.55 秒变成 7.55 秒。
因此 5 秒在当前日程上多等两秒但没有获得新证据；不能仅用混合三档的时间中位数判断。

Fixed Progress 的 1 / 3 / 5 秒保持同样的必要单元分数（70.18%，57/60 可评）和
已记录完成数（40/60，3 条未知），主要变化是反馈开始时间。
1 秒在 short/long 各产生 20 条 Progress；3/5 秒只在 long 产生 20 条。

主方法 `evidence_aware+lora_real+concurrent` 的 1 / 3 / 5 秒 Progress 阈值均为
EM 91.84%（49/60 可评），已记录完成 41/60，11 条完成状态未知。
1 秒共 34 条 Progress，3/5 秒各 10 条；这不等于信息更多。
long 配对比较 1 秒与 3 秒，首事实在 1 秒配置晚 0.332 秒（14 对），
完整回答晚 0.006 秒（13 对）。short 配对完整回答中位差为晚 0.005 秒（13 对），
其中少数样本少说 Partial 而更早答完，不能把整体 TTCA 中位数下降理解为普遍改善。
3 秒与 5 秒没有观察到质量收益或动作数量差异。当前没有据此更改默认阈值。

baseline 主方法相对同轮 Wait-All 的逐 trace 提前量中位数（正值表示主方法更早）：

| 延迟 | 首条有依据事实（有效对数） | 有依据完整答完（有效对数） |
|---|---:|---:|
| immediate | −1.148 秒（13） | −1.148 秒（13） |
| short | +0.668 秒（10） | −1.378 秒（10） |
| long | +4.731 秒（10） | −0.483 秒（10） |

每档共 20 条，以上只涵盖双方时间均可评分的配对。不能拿这些数与历史 A100 直接比较速度。
当前主方法 94 条声明有 77 supported、6 unsupported、11 needs_review；待复核原因是
7 条未建立 gold 对应、4 条存在多个 gold 候选，整体 Structured UCR 保留 null。
EM 不等于整题准确率；主方法和 Wait-All 的可评分分母不同，不能直接宣称质量胜出。
参数作业仍用 rate TTS、无 ASR，而且快照未包含 `a-eval-refinement` 的证据路径修订。
后续如合并新规则或换 gold，应在相应分支对齐并重新开发验收，而不是把本轮当成新规则最终结果。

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
| C2 | Pairwise 人评，确认及时性、自然度、可信度、策略、题数和评分人数 | C | S1 | 经人确认的方案和人评结果 | 开发集问卷与 60 对匿名语音包已准备；正式方案、评分人数及人工结果未完成 |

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
