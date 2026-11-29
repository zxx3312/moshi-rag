# 新旧 gold 结构调整简表

比较对象：新版 [gold_sft.jsonl](gold_sft.jsonl) 与 B 组原 `b_work/step4/gold_sft.jsonl`，不是与原始模型拆题比较。300 个 sample_id 完全对应，train/dev 保持 243/57。定位 `B06-22` 表示 batch 6 第 22 题，点击可看完整题目、答案与证据。

## 结论

- **结构变化 30 题**：train 27 / dev 3。判断依据为单元数、necessary、depends_on；同义 description 不计。
- 结构未变不等于标签未变：查询顺序、答案形式及支持集合仍可能调整，见后两表。
- 最终采用逐题人工 Note：合理时跟拆题器对齐；需要保留中间事实时保留旧多单元。并非所有题都改为 single。

## 1. 单元数量、必要标记或依赖变化（完整清单）

| 定位 | 划分 | 题目主题 | 旧 → 新 | 调整方式 |
|---|---|---|---|---|
| [B01-01](../review_batches/batch_01/batch_01.md) | train | 导演国籍：The Enigma Of The Folies-Bergere / Deep Soul | 5→3；bridge_comparison→comparison | 5→3：每部电影的“导演身份＋国籍”合为一单元，再比较；国籍值迁移，身份与国籍证据联合。 |
| [B01-19](../review_batches/batch_01/batch_01.md) | train | 导演国籍：Opium / Monna Vanna | 5→3；bridge_comparison→comparison | 5→3：每部电影的“导演身份＋国籍”合为一单元，再比较；国籍值迁移，身份与国籍证据联合。 |
| [B02-03](../review_batches/batch_02/batch_02.md) | train | 导演国籍：Jack’s the Boy / Autumn Sun | 5→3；bridge_comparison→comparison | 5→3：每部电影的“导演身份＋国籍”合为一单元，再比较；国籍值迁移，身份与国籍证据联合。 |
| [B02-12](../review_batches/batch_02/batch_02.md) | train | 导演国籍：Secret Obsession / Descente aux enfers | 5→3；bridge_comparison→comparison | 5→3：每部电影的“导演身份＋国籍”合为一单元，再比较；国籍值迁移，身份与国籍证据联合。 |
| [B03-12](../review_batches/batch_03/batch_03.md) | train | 导演国籍：A Woman’s War / The New Klondike | 5→3；bridge_comparison→comparison | 5→3：每部电影的“导演身份＋国籍”合为一单元，再比较；国籍值迁移，身份与国籍证据联合。 |
| [B03-21](../review_batches/batch_03/batch_03.md) | train | 导演国籍：One on One / Ready Money | 5→3；bridge_comparison→comparison | 5→3：每部电影的“导演身份＋国籍”合为一单元，再比较；国籍值迁移，身份与国籍证据联合。 |
| [B04-08](../review_batches/batch_04/batch_04.md) | train | 导演国籍：A Doll’s House / Circles | 5→3；bridge_comparison→comparison | 5→3：每部电影的“导演身份＋国籍”合为一单元，再比较；国籍值迁移，身份与国籍证据联合。 |
| [B04-14](../review_batches/batch_04/batch_04.md) | train | 导演国籍：She Fell Among Thieves / Ernest Rides Again | 5→3；bridge_comparison→comparison | 5→3：每部电影的“导演身份＋国籍”合为一单元，再比较；国籍值迁移，身份与国籍证据联合。 |
| [B04-25](../review_batches/batch_04/batch_04.md) | train | 导演国籍：Itty Bitty Titty Committee / Desperate Journey | 5→3；bridge_comparison→comparison | 5→3：每部电影的“导演身份＋国籍”合为一单元，再比较；国籍值迁移，身份与国籍证据联合。 |
| [B05-06](../review_batches/batch_05/batch_05.md) | train | 电影演员的八次奥斯卡提名 | 2→1；bridge→single | 演员候选→提名筛选，合成一个单元；演员关系和八次提名证据联合支持。 |
| [B05-12](../review_batches/batch_05/batch_05.md) | train | 两种犬种属于哪种动物 | 3→1；comparison→single | 两方类别＋共同结论合为 single；两方证据仍都必需。 |
| [B05-24](../review_batches/batch_05/batch_05.md) | train | Teen Wolf 播出频道 | 2→1；bridge→single | 题干已点名 Teen Wolf，去掉重复识别；直接查频道。 |
| [B05-25](../review_batches/batch_05/batch_05.md) | train | Popular Mechanics / Sojourners 刊物类别 | 3→2；comparison→multipart | 保留 multipart，分别回答两份刊物的类别，两个单元都为 necessary；Popular Mechanics 去掉 d7s0 的弱替代证据 |
| [B05-27](../review_batches/batch_05/batch_05.md) | train | May Sinclair 作品数量 | 2→1；bridge→single | 题干已给出人物及笔名，去掉重复识别；直接查作品数量。 |
| [B06-04](../review_batches/batch_06/batch_06.md) | train | Lauri Ylönen / Kim Jong-hyun 职业 | 3→2；comparison→multipart | 删除共同结论 u3；两人的职业分别设为必要答案，分别取证。 |
| [B06-07](../review_batches/batch_06/batch_06.md) | train | Chad Michaels 模仿的歌手 | 2→1；bridge→single | 题干已点名人物，删除选秀身份识别；直接查模仿对象。 |
| [B06-09](../review_batches/batch_06/batch_06.md) | train | Pylon / Bullet for My Valentine 类别 | 3→1；comparison→single | 两方类别＋共同结论合为 single；联合两方支持，不由一方推另一方。 |
| [B06-22](../review_batches/batch_06/batch_06.md) | train | Rachel Carson / Walter Mosley 国籍 | 3→2；comparison→multipart | 删除共同结论；两个国籍均 necessary=true，两方都有支持才完整。 |
| [B06-28](../review_batches/batch_06/batch_06.md) | train | John William Minton 参演影片的导演 | 3→2；bridge→bridge | 将本名→艺名→影片压为影片识别单元，再查导演；首单元合并身份和演员表证据。 |
| [B06-29](../review_batches/batch_06/batch_06.md) | train | Lindsay Anderson / Aaron Kozak 共同点 | 3→1；comparison→single | 两方职业＋共同结论合为 single，答案 filmmaker，联合两方职业证据。 |
| [B07-17](../review_batches/batch_07/batch_07.md) | train | Bushey 音乐学校及所在地区 | 2→2；bridge→multipart | u1 从非必要改为必要；同时回答学校与地区，保留 u2 对 u1 的依赖。 |
| [B07-18](../review_batches/batch_07/batch_07.md) | train | Cherokee Lake 所拦河流 | 2→1；bridge→single | 按人工 Note 将流向作为题干限定，删去单独验证步骤；直接查水库所拦河流。 |
| [B07-20](../review_batches/batch_07/batch_07.md) | train | Outlander / A Breath of Snow 作者 | 2→1；bridge→single | 作者识别＋身份验证合为 single；书籍作者及美国作家身份联合支持。 |
| [B07-28](../review_batches/batch_07/batch_07.md) | train | Adult Swim 真人剧与 Kristen Schaal | 2→3；bridge→bridge | 旧串行两步改为两方条件＋交集结论；u1/u2 均非必要，u3 必要且依赖二者。 |
| [B08-02](../review_batches/batch_08/batch_08.md) | train | Dichondra / Peperomia 类别 | 3→2；comparison→multipart | 删除共同结论；两个对象的类别均为必要答案，分别取证。 |
| [B08-20](../review_batches/batch_08/batch_08.md) | train | MTR 所在城市 | 2→1；bridge→single | 题干已给出 MTR，删除车站→铁路识别；直接查城市。 |
| [B08-27](../review_batches/batch_08/batch_08.md) | train | TVPlayer 免费频道＋遥控游戏设备 | 2→1；bridge→single | 候选设备→功能筛选合为 single；两项功能证据联合支持。 |
| [B09-25](../review_batches/batch_09/batch_09.md) | dev | Uday Tikekar 的孩子 | 2→1；bridge→single | 删除配偶→孩子链；使用直接父女关系证据，避免由配偶的孩子推定父亲。 |
| [B10-12](../review_batches/batch_10/batch_10.md) | dev | 美国首位本土圣人的出生年 | 2→1；bridge→single | 合为 single；d3s0 同时给出身份与出生年，不再依赖电影介绍。 |
| [B10-14](../review_batches/batch_10/batch_10.md) | dev | Chino Moreno / Needtobreathe 国籍 | 3→2；comparison→multipart | 删除共同结论；两方国籍分别 necessary=true，两方均须有证据。 |

## 2. 单元数和依赖图相同，但查找顺序改变（10 题）

| 定位 | 题目主题 | 怎么调整 |
|---|---|---|
| [B03-02](../review_batches/batch_03/batch_03.md) | The Dilemma / Let’s Be Famous | 交换两部电影的 u1/u2；答案和支持证据随对象交换。 |
| [B06-25](../review_batches/batch_06/batch_06.md) | Matt Hume 训练的 UFC 选手 | 旧：教练训练名单→按国籍/级别筛选；新：先国籍/级别→验证教练关系。 |
| [B07-25](../review_batches/batch_07/batch_07.md) | Riverside Church / 1 Wall Street | 交换 u1/u2 对象，yes/no 与证据同步交换。 |
| [B08-09](../review_batches/batch_08/batch_08.md) | Pixies 与 Pierre Bouvier 的童年 | 旧先乐队成立年、新先人物生日；交换事实答案与证据，结论不变。 |
| [B08-12](../review_batches/batch_08/batch_08.md) | The Founder 中出生于指定日期的演员 | 旧先生日找人→验证参演；新先列演员候选→生日筛选，不能提前只填 Nick Offerman。 |
| [B08-14](../review_batches/batch_08/batch_08.md) | These Happy Golden Years 作者 | 旧先书名找作者→身份验证；新先身份找作者→验证作品，证据对应交换。 |
| [B08-26](../review_batches/batch_08/batch_08.md) | Barbara Linares / Aerie 母公司 | 旧模特→品牌→母公司；新先识别 Aerie 母公司→验证模特关系，最终仍答公司。 |
| [B08-29](../review_batches/batch_08/batch_08.md) | Cheryl Cole 离婚对象 | 旧先离婚对象→职业验证；新先职业身份→离婚关系，证据对应交换。 |
| [B09-02](../review_batches/batch_09/batch_09.md) | Rani Velu Nachiyar 之前/之后的女王 | 旧先早晚关系→1857 身份；新先1857 身份→早晚关系，末单元明确输出女王姓名。 |
| [B10-30](../review_batches/batch_10/batch_10.md) | Tiny Dancers 支持的 The Verve 歌手 | 旧先乐队歌手→支持关系；新先支持过的艺人集合→筛选 The Verve 歌手。 |

## 3. 不是结构变化，但需要注意的标注调整

| 定位 | 调整 |
|---|---|
| [B05-30](../review_batches/batch_05/batch_05.md) | 三步链仍在，但“集数→季→DVD日期”改为“符合剧情的季→DVD盒装→日期”；季单元需剧情与季归属联合证据。 |
| [B06-13](../review_batches/batch_06/batch_06.md) | yes/no 筛选改为两方常用名（并交换对象顺序）；不能复制旧布尔值。 |
| [B06-18](../review_batches/batch_06/batch_06.md) | 保留旧两步结构，但去掉题干未给出的 Mumbai 125 KM 提示；用 context 验证2014翻拍条件。 |
| [B07-22](../review_batches/batch_07/batch_07.md) | 事实单元由角色数量 7/1 改为角色列表，结论仍比较职业多样性。 |
| [B08-25](../review_batches/batch_08/batch_08.md) | 幕数 three/two 改成“是否三幕”的 yes/no；支持证据保留。 |
| [B08-01](../review_batches/batch_08/batch_08.md) | 结构不变；按用户确认，将 d2s2+d4s0 从预设路径改为联合 support_sets。 |
| [B09-29](../review_batches/batch_09/batch_09.md) | 日期口径改为影片年份 1974/2008，不把 Emilio 美国上映日期2016-11-04混为同一答案。 |
| [B10-07](../review_batches/batch_10/batch_10.md) | 先列主演候选集合，再按生日筛选；不在筛选前只写 Edie Adams。 |
| [B10-24](../review_batches/batch_10/batch_10.md) | 保留原问题；两步中的命名关系明确为“以该人物写的宣言命名”，而非以人物姓名命名。 |

另有 **6 个单元改为 null 答案**，结构本身未变：[B02-17](../review_batches/batch_02/batch_02.md)、[B03-06](../review_batches/batch_03/batch_03.md)、[B05-07](../review_batches/batch_05/batch_05.md)、[B05-11](../review_batches/batch_05/batch_05.md)、[B05-13](../review_batches/batch_05/batch_05.md)、[B06-15](../review_batches/batch_06/batch_06.md)。对应 context 不能支持原答案；监督中保持 UNRESOLVED，而不是直接沿用旧值。

结构不变的所有同义措辞、证据路径修订不在此逐项展开。本报告只解释已构建的新 gold，不修改数据。

## 对训练的含义

- 合并单元：旧多跳证据经常需要一起到达，可能减少中间部分回答机会。
- 两个必要答案：两方分别取证，不默认共同类别/国籍；均支持才完整。
- 顺序改变：答案和证据按语义映射，不能按 u1/u2 编号照搬；逐时刻标签需重算。

核对：300 个唯一题目 ID、原 243/57 划分及全部当前 batch 单元与新版 gold 一致。

来源 SHA256：新 `150d64dc9ef31c21cc4eef4a03f6ada86df6bb9836bec1c3e55cbf6b7cb67197`；旧 `d59ee38833a591899336c7e2a0badb13a8eb2677689f021eadcbc141b20e03c3`。
