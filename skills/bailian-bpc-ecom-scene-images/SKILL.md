---
name: bailian-bpc-ecom-scene-images
description: 用百炼 CLI 把白底商品图批量做成投放位营销图（主图、详情页、社媒种草、促销海报），商品主体细节锁定不变，可选指定模特双参考图让系列图同一张脸。当用户手上有商品图要一次出多张场景图、要求换场景但商品一个细节都不许改、需要模特穿搭或跨图同一模特、并要求逐图审计与留白 gate 验收后再交付时使用。覆盖主体锚抽取、场景清单闸门、bl image edit 批量生成、bl vision describe 审计加像素复核、定向重渲与归档全流程，产出 N 张场景图与一套可复用制作档案。不用于：让模型在图里画文案与价格、多 SKU 批量调度、透明底抠图、场景图转视频、非百炼的图片生成服务。
metadata:
  short-description: 商品图批量做投放位营销图（主体锁定＋指定模特）
---

# 用百炼 CLI 把商品图（可选＋指定模特图）批量做成投放位营销图

> 适用版本：bailian-cli ≥ 2.9.0（源案例端到端实测于 2.9.0；本包提炼时于 2026-11-30 在 2.13.0 复核下列全部引用 flag 仍在 `bl image edit --help` / `bl vision describe --help` 中）
> 模型：编辑 qwen-image-3.0（`bl image edit` 默认）｜ 审计 qwen3-vl-plus（`bl vision describe` 默认）
> 验证日期：2026-11-16（源案例端到端实测：4 个投放位场景，两纯商品两模特，含指定模特双参考图分支）。本包是"文档 → skill"蒸馏产物，未重跑计费链路；计费资源投放前按文末「下一步与延伸」重放一次。
> 地域与计价：源案例实测于中国大陆站，价格取官方价目镜像（2026-11-16）；其他站点价格与模型可用性以控制台计价页、下单时服务端提示为准。
> **复核档位**：源案例端到端（2026-11-16，2.9.0）；本包于 2026-11-30（bailian-cli 2.13.0，config `default`，region cn-beijing，鉴权 API Key）完成 help 存在性 + `--dry-run` 参数面探活 + 两个脚本本地实跑；**生成与审计的真实计费链路本轮未复跑**。

## 一、场景与结果

**为谁**：手里有白底商品图、要出主图/详情页/种草/海报等多张场景营销图的电商运营与设计同学。不想为每个场景重拍或外包设计，希望一条链路让模型换场景（含模特穿搭），但**商品主体一个细节都不许变**，并且每张图过验收才交付。

**两种输入模式（源案例均已实测）**：

- **只给商品图**：纯商品场景直接换背景；模特场景由模型自由生成模特，不锁定长相——同一批次两张图的模特不保证是同一张脸。
- **同时给商品图＋模特参考图**：模特场景锁定这位模特的脸（双参考图 `--image 商品 --image 模特`），系列图可辨认为同一人；纯商品场景不受影响，仍只传商品图。做法见步骤 3 附节。

**做完你会得到**：N 张主体锁定的场景图 + 一套可复用制作档案。以源案例实测的运动鞋为例（示例值，以实际返回为准）：

```text
./outputs/
├── scenes/s1-main.png      主图场景图（1:1，纯商品）
├── scenes/m2-detail.png    详情页氛围图（3:4，模特穿搭）
├── scenes/m3-social.png    社媒种草图（3:4，模特慢跑，左侧天空竖区留白）
├── scenes/s4-poster.png    促销海报底图（3:4，纯商品，底部留白）
├── anchor.md               主体锚（逐项写死的外观描述，全场景共用）
├── scenes/*.txt            每场景 prompt（锚 + 场景 + 构图 + 约束）
└── audit.md                逐图审计表
```

`audit.md` 的固定八列（源案例实测产物节选，示例值）：

```markdown
| 场景 | 主体锚逐项 | 大字逐字 | 小字 | 水印 | 人体结构 | 构图与留白（实测） | 结论 |
| s1-main | 一致 | HELLO, I'M 在 | 不低于源图 | 已去除 | 不适用 | 居中占幅约65–70% ≥60%（vision 估计） | 通过 |
| m3-social | 一致 | 逐字在 | 距离不可辨认、位置配色在 | 已去除 | 数量守恒✔ 附着✔（vision+裁剪双确认） | 左30%宽×顶45%高矩形 0 非天空采样（像素） | 通过 |
```

八列中"大字逐字"按品类落地：**有文字**的逐字比对；**只有标识/单字符**的写"可辨认字符逐字"（如实测耳机的「R」＋三条斜线标识）；**无文字**品类写"不适用"。别为凑列名硬编内容。

**本案例不覆盖**：让模型画文案/价格文字（留白区一律后期在设计工具叠加）；多 SKU 批量调度；透明底/抠图（qwen-image-2.1 系列能力，源案例未实测）；场景图转视频。跨图同一模特**已实测但有边界**：单模特双图（一正脸一侧脸），比对为 vision 主观核对、非生物识别级身份验证，跨场景/角度/换模型的稳定性未验。

## 二、这篇案例怎么用

**路径 A：自己跑终端。** 从「三、前置准备」开始照敲，共 5 步，一轮约 5 分钟（不含重试）。锚模板、场景清单、约束块、审计模板都在 [references/prompt-templates.md](references/prompt-templates.md)，填空即用。

**路径 B：交给宿主 agent（推荐）。** 复制下面整段 prompt 发给已装百炼 CLI skill 的宿主 agent 即可执行。prompt 自包含（任务 + 护栏 + 执行方式 + 产物结构都在里面），不依赖本文档存在；建议附上本案例正文拿报错处置与模板，不附也能跑。

```text
请帮我把商品图批量做成投放位营销图：商品主体严格不变，部分场景要模特穿搭；
若我另给模特参考图，模特场景须锁定该模特的脸。

任务目标：读取 <商品图路径> 与可选的 <模特参考图路径>（占位符，执行前先向我确认），
按"抽主体锚 → 场景清单闸门 → 批量 bl image edit → 逐图审计 + 留白像素复核 → 交付"
产出 N 张场景图与制作档案。给了模特参考图则模特场景走双参考图法：
--image 商品 --image 模特，prompt 开头显式声明两图角色＋面部特征锚，约束块加
防参考图服装泄漏句与水印逐处去除句，验收加面部三方裁剪比对（本地拼成单图后送
bl vision describe——该命令不支持重复 --image；结论分可辨认为同一人 / 相似但存疑 / 明显不同人
三档，角度表情差异计入置信度、不算身份矛盾）；
纯商品场景仍只传商品图。

护栏（必须遵守）：
1. 执行前确认图片路径并目视检查：含凭证/隐私/他人肖像的先报告剔除；观察源图是否带水印。
2. 计费提醒一次：N 次 image edit（按张计费）+ 每图至少 1 次 vision describe 审计（按 token）。
3. 场景清单闸门：按投放位提清单，每场景写明是否含模特、构图硬要求（主体占比或留白比例与
   位置），连同预计费用报我确认后才批量生成。留白 gate 优先设计横向区域（左/右竖区、
   底部横带）；纵向尺寸/位置约束实测不被模型执行，若坚持纵向留白须先告知我此风险。
4. 每次 bl image edit 必须带 --watermark false --prompt-extend false（两项 CLI 默认均为 true）。
5. 留白区只描述为纯净表面，绝不在 prompt 里提"留白放价格/文案"等用途——提了模型会把乱码
   价格画进去（实测）；negative-prompt 加"价格, 数字"。
6. 模特场景 prompt 必须加三句：服装与背景不得出现文字/字母/号码/刺绣图案/品牌标识；模特面部
   与四肢结构正常、手指数量正确；商品件数与主体锚一致（如一双鞋＝穿着态共两只），每件商品与
   身体的连接唯一、连续、解剖学合理，不得出现多余副本或悬空副本。negative-prompt 追加
   "多余手指, 肢体畸形, 多余的商品副本, 悬空的商品"（按品类实例化，鞋类写"多余的鞋, 悬空鞋"）。
7. 审计＝bl vision describe 对照主体锚逐项核对，审计 prompt 里必须把商品自带文字逐字列成
   白名单（否则模型把商品布标误报成违规，实测）；白名单之外不给审计模型自由裁量空间
   （实测它把服装刺绣徽标自行判为"常规徽标不违规"）。审计项从主体锚推导、不按品类硬编码。
   审计表回传给我人工抽验源图对照；模特场景另做高危区放大裁剪独立复核（附着部位＋手部，多区并列时
   先本地拼成单图再送 vision）——vision 整图审计漏检过"2 腿 3 鞋"（实测），数量与附着项不可只信整图结论。
8. 留白 gate 以像素复核为准（纯色/天空区域按通道差分类，gate 矩形内逐采样），vision 的构图
   占比结论只作参考——实测多次误报"留白达标"。宿主无 Python/Pillow 时降级为我目验并在审计表注明。
9. 被拒图：回传审计结论原文，经我确认再改 prompt 重渲，单图重试不超过 2 次（每次计费），
   超上限须我特批。
10. 任一步报错：原样回传并停下，不自行改参数重跑，等我决定。
11. 全部完成后问我是否清理中间产物。

产物结构（锁定，不得自拟）：scenes/<场景id>.png、anchor.md、scenes/<场景id>.txt、
audit.md（固定八列：场景/主体锚逐项/大字逐字/小字/水印/人体结构/构图与留白（实测）/结论）。
终稿回复附 audit.md 全表与全部文件路径。

我的输入：______（请填商品图路径，可选模特参考图路径）
```

**给加载本 skill 的执行 agent：以上护栏是正文硬约束**，不是可选建议。额外两条同样强制：审计与生成一律从主体锚推导项次（换品类不改流程，只改锚与实例化词）；`audit.md` 的"构图与留白（实测）"列必须写明判定手段（像素 / vision / 目验估计），不得只写结论。

**包内资源**：[references/prompt-templates.md](references/prompt-templates.md)（锚模板、四场景清单、约束块三件套、审计与裁剪复核模板、品类实例化映射）、[references/error-catalog.md](references/error-catalog.md)（实测报错与坑位库、改参与停手分界）、[references/params-and-costs.md](references/params-and-costs.md)（参数取值来源、计价口径、证据边界）、[scripts/whitespace_gate.py](scripts/whitespace_gate.py)（留白 gate 像素复核，**需要执行**）、[scripts/compose_crops.py](scripts/compose_crops.py)（多图核对前本地拼成单图，**需要执行**）、[scripts/requirements.txt](scripts/requirements.txt)（两个脚本共用的可选依赖清单）。

## 百炼 CLI 依赖

- 起步先确认命令面：`bl --version`。
- 找不到 `bl`：请阅读官方安装指引 https://bailian.aliyun.com/cli/install.md ，按当前操作系统与 Node.js 环境安装阿里云百炼 CLI，装完重新运行 `bl --version` 确认后再继续。
- 本案例要求 bailian-cli ≥ 2.9.0（源案例 2.9.0 端到端实测；本包引用 flag 于 2.13.0 复核 help）。已安装且版本满足就继续；不满足先升级再执行；升级后主流程未复测的，如实写进文件头复核档位。
- 鉴权：生成与审计命令（`bl image edit`、`bl vision describe`）走 **API Key**，`bl auth status` 本身无需鉴权；**`bl usage` 全系走 Console**（纯 API Key 环境实测 `exit 3`，见⑦）。未安装或鉴权失败时**停手**把原文回传给用户，不要改用其他生图服务兜底。

## 三、前置准备

- **CLI 与鉴权**：起步检查、安装路径与鉴权分面见上「百炼 CLI 依赖」节；当前 config 与鉴权状态用 `bl auth status` 确认。
- **多 config / 站点预检**：`bl auth status --output json` 不止看 `authenticated`，还要看 `config`（用哪个 profile）、`api_key.base_url`（决定 region 与计价口径）、`console` 是否存在。多 profile 环境下先确认目标 config 的额度与计费模式——本案例曾在 intl profile 上因免费额度耗尽而整轮 403 停摆；`bl usage freetier --off --model <名>`（或 `--all --yes`，改的是"额度用尽即停"的保护）一类改状态操作**必须经用户确认**，agent 不得自行加 `--yes`。
- **命令面检查**：`bl image edit --help`，确认 `--watermark`、`--prompt-extend`、`--size`、`--negative-prompt`、`--image`（可重复）存在。缺任一 flag 说明 CLI 版本偏旧，先升级再往下走。
- **输入材料**：一张商品图（png / jpg / webp 实测均可直接传 `--image`，无需预转码；主体清晰、光照均匀），可选一张模特参考图（要系列图同一张脸时用）。**源图小字清晰度是保真上限**：源图里糊的字，模型不会变清晰（实测维持源图水平）。源图带水印可以——约束块里的去水印句实测有效，但要先观察、并在审计里逐处核对；模特参考图的水印与叠加字须逐处列明进约束块。
- **像素复核环境**：[scripts/whitespace_gate.py](scripts/whitespace_gate.py) 需要 `python3` ≥ 3.8 与 Pillow，安装 `python3 -m pip install -r scripts/requirements.txt`。环境缺失时降级为人工目验，并在 `audit.md` 对应单元格写"目验估计"而不是省略。
- **报错分界先背三条**（原文与处置见 [references/error-catalog.md](references/error-catalog.md) 第 12–16 条）：额度耗尽 `insufficient_quota` → 停手问人；`ECONNRESET` → 同参数重试 ≤1 次计入预算；查用量类命令 `exit 3` → 鉴权面是 Console，改走替代路径。
- **失败是否计费**：**未实测**——网络中断（`ECONNRESET`）与服务端拒绝（额度耗尽 403）的调用是否已产生费用，本案例没有对账记录。纪律：按"可能已计费"处理，重试次数计入预算并逐次记进 `audit.md`，确切以控制台账单为准；不要假设失败免费而反复重试。
- **耗时与费用预算**：单张编辑约 30–40 秒（实测），审计秒级，一轮 4 场景 5 分钟内（不含重试）。qwen-image-3.0 编辑 ≈ 0.2 元/张（输入 0.02 + 输出 0.18，1K/2K 同价，模特场景与双参考图不加价）；4 场景一轮 ≈ 0.8 元，被拒重渲另加。审计 qwen3-vl-plus 按 token 计，实测单图约 2.9k tokens（含图像 token），量级远低于编辑本身。价格为官方价目镜像（2026-11-16），**确切金额以下单时的服务端提示与控制台账单为准**。

## 四、方案概览

- 步骤 1：抽主体锚并人工定稿 → `bl vision describe`
- 步骤 2：场景清单闸门（投放位 × 是否模特 × 构图硬要求 × 费用）→ 人工确认，无计费
- 步骤 3：批量生成 → `bl image edit`（每场景一次调用）
- 步骤 4：逐图审计 + 留白像素复核与定向重渲 → `bl vision describe` + `scripts/whitespace_gate.py` + 人工抽验
- 步骤 5：交付与归档 → 闸门确认后落档案

> 动手前分支：① 源图带水印 → 约束块保留去水印句（实测可去除）；② 要跨图同一模特 → 走步骤 3 附节"指定模特双参考图"（已实测，模特参考图带水印/叠加字的先逐处列明进约束块）；③ 要透明底商品图 → 本案例不覆盖。

## 五、分步操作

### 步骤 1：抽主体锚并人工定稿

一切保真都从"把商品逐项写死"开始。锚同时是审计的推导源：件数（一双＝2 只）与穿戴方式都从这里来。

```bash
bl vision describe --image source.png --prompt "逐项抽取商品外观：品类、配色材质、结构部件、文字布标（大字逐字、小字只写位置与颜色不猜内容）、鞋底、摆放角度。只输出清单。"
```

把返回整理成 `anchor.md`，**人工过目定稿**——vision 可能把糊字"认"成貌似合理的词，小字一律只写位置与颜色。实测定稿锚（运动鞋例）与逐条纪律见 [references/prompt-templates.md](references/prompt-templates.md) 第 1 节；要点：大字逐字、小字写位置不猜内容、纯商品场景摆放角度写死。

**模特穿搭场景换锚末句**：把"双鞋保持……摆放角度与相对位置"换成"鞋的配色、文字、结构、比例与参考图完全一致，穿着角度随姿态自然呈现"（实测：穿着态锁摆放角度会与人体姿态冲突）。此后所有场景 prompt **逐字复用**这段锚，只换场景与构图两行。

> ⚠️ **预期信号**：命令返回一段纯文本清单即成功；返回鉴权/限流/网络类错误原文即停手回传（出处：命令面契约，非本案例实测项）。

### 步骤 2：场景清单闸门（人工确认，不计费）

场景不按"好看"选，按**投放位**选——每个位子的构图硬要求就是验收项。源案例默认四场景清单（两纯商品两模特）、每场景 prompt 组装公式与实测措辞见 [references/prompt-templates.md](references/prompt-templates.md) 第 2、4 节。

四条硬性写法（1–3 为源案例实测结论，4 为使用者实战反馈；措辞模板见 prompt-templates 第 3、4 节，坑位实测数据见 [references/error-catalog.md](references/error-catalog.md)）：

1. **留白 gate 优先横向区域**（左/右竖区、底部横带）；纵向"顶部 ≥30% 纯净天空"三种措辞实测全失败。
2. 留白行**只描述表面、绝不描述用途**——写"可后期叠加价格"就会画出乱码价格。
3. 模特场景追加三句约束，并把 negative-prompt 按品类实例化（prompt-templates 第 3、8 节）。
4. **可见性/遮挡类约束同样不保证被执行**（实战反馈 2026-11-30，单次观察）："双脚与鞋清晰无遮挡""主体不被头发遮挡"这类否定式描述，模型可能一边写一边违反；改用**正向可核对措辞**（"正面朝向镜头、双耳罩外露"），并在闸门里向用户声明该风险。

**闸门要向用户披露的风险清单**（写进确认话术，不要等成图再解释）：纵向留白不被执行（已实测三种措辞全失败）、遮挡/可见性类约束不保证（单次观察）、源图小字清晰度是保真上限。

**闸门**：清单（场景 id / 投放位 / 是否模特 / 构图硬要求 / `--size`）连同预计费用（N × 0.2 元 + 审计 token）报用户确认后才进步骤 3。

### 步骤 3：批量生成

每场景一次调用（`--n` 是**同 prompt 多变体**，不是多场景，别用它凑）。

```bash
bl image edit --image source.png --prompt "$(cat scenes/s1-main.txt)" --size 1:1 \
  --watermark false --prompt-extend false \
  --negative-prompt "水印, 字幕, 额外文字, 价格, 数字, 商品变形, 颜色改变" \
  --out-dir scenes --out-prefix s1-main --output json
```

批量循环用 `for + case` 写，**不依赖词分割与数组下标**（zsh/bash 通吃，实测 zsh 下四个场景全过）：

```bash
for name in s1-main m2-detail m3-social s4-poster; do
  case "$name" in
    s1-main)   ratio=1:1; neg="水印, 字幕, 额外文字, 价格, 数字, 商品变形, 颜色改变";;
    m2-detail|m3-social) ratio=3:4; neg="水印, 字幕, 额外文字, 价格, 数字, 商品变形, 颜色改变, 多余手指, 肢体畸形, 多余的鞋, 多余的腿, 悬空鞋";;
    *)         ratio=3:4; neg="水印, 字幕, 额外文字, 价格, 数字, 商品变形, 颜色改变";;
  esac
  bl image edit --image source.png --prompt "$(cat scenes/$name.txt)" --size "$ratio" \
    --watermark false --prompt-extend false --negative-prompt "$neg" \
    --out-dir scenes --out-prefix "$name" --output json > "$name.json" 2>&1
  echo "$name ($ratio) exit=$?"
done
```

**预期输出**（节选，示例值，以实际返回为准）：

```json
{ "saved": [ "scenes/s1-main.png" ], "total": 1 }
```

`--watermark false` 防成片烧"AI 生成"水印，`--prompt-extend false` 防 CLI 默认改写 prompt 把主体锚转述漂移（两项 CLI 默认均为 true，本案例必关；源案例为直接关闭后跑通，未做开/关对照）。

试参数拼装用全局 `--dry-run`：只回显将要发送的 `request` 就退出，不发起生成（实测于 2026-11-30，bailian-cli 2.13.0，上面的 `for + case` 四个场景全部 exit 0）。注意它**仍会把本地图上传为临时 `oss://` URL**，含凭证或他人肖像的图不要用它试参数。

> ⚠️ **常见报错**（出处：源案例实测）
> `cat: s1-main 1:1.txt: No such file or directory` / `cat: .txt: No such file or directory` —— zsh 不做词分割、zsh 数组 1 起始而 bash 0 起始。处置：改用上面的 `for + case`（不拆词、不用数组下标），这是**改脚本**不是改模型参数。完整报错库见 [references/error-catalog.md](references/error-catalog.md)。

### 步骤 3 附节：指定模特双参考图（跨图同一模特，已实测）

投放要求系列图同一张脸时，用 `--image` 可重复特性传入商品＋模特两张参考图（help 标注 repeatable for multi-image merge）。源案例实测 4 张一次过：正脸判"可辨认为同一人（高置信）"、3/4 侧脸判"可辨认为同一人（中高置信）"。

五件事（逐项模板见 [references/prompt-templates.md](references/prompt-templates.md) 第 6、7 节）：① 对模特参考图抽**面部特征锚**并逐处列明其水印与叠加字；② prompt 开头**显式声明两图角色**（"第一张是商品，第二张是模特，画面模特必须是第二张图中的同一人"+面部特征锚全文）；③ 加**防参考图服装泄漏**句并追加对应 negative 词；④ 参考图水印**逐处**写进去除句；⑤ 验收加**面部三方裁剪比对**（`compose_crops.py` 拼成单图后送一次 vision），三档结论、角度表情差异计入置信度不算身份矛盾。

```bash
bl image edit --image source.png --image model-ref.jpg --prompt "$(cat scenes/m2-detail.txt)" --size 3:4 \
  --watermark false --prompt-extend false \
  --negative-prompt "水印, 字幕, 额外文字, 价格, 数字, 商品变形, 颜色改变, 多余手指, 肢体畸形, 多余的鞋, 多余的腿, 悬空鞋, 五指鞋, 分趾鞋" \
  --out-dir scenes --out-prefix m2-detail --output json
```

发型允许按场景变化（披发→马尾），发色与面部特征锁死。其余审计项与主流程完全一致。**证据边界**：单模特双图实测、vision 主观比对（非生物识别级），更多场景/角度/换模型的稳定性未验——投放前先单图试。

### 步骤 4：逐图审计 + 留白像素复核与定向重渲

审计 prompt 从主体锚推导，不按品类硬编码：先由锚导出**期望数量清单**与**附着关系清单**，再逐项核对。模板见 [references/prompt-templates.md](references/prompt-templates.md) 第 5 节。

```bash
bl vision describe --image scenes/m2-detail.png --prompt "核对这张模特穿搭商品营销图。商品自带文字白名单（属商品本体，不算违规）：<逐字来自锚>。核对项：1) 数量守恒与附着关系（重点）：商品总数是否等于锚定期望数？逐件写位置与朝向；每条腿的裤脚是否与唯一一只鞋自然衔接、脚踝对齐？有无多余副本、悬空副本、一件商品被两个身体部位共享？2) 额外文字：除白名单外是否出现水印、字幕、价格、数字或任何额外文字？包括服装上的字母/号码/刺绣图案/品牌标识（仔细检查胸口）与背景招牌纸张上的字；如有逐处列出位置与内容，虚化不可辨认的也列出并注明，不得自行放宽口径。3) 商品一致性：品类/布标/横带/厚底逐项核对；大字若可辨认是否逐字一致？因距离/角度不可辨认的注明「距离不可辨认」、不判乱码，只有笔画明显错乱才判乱码。4) 人体结构：面部、手指数量、四肢、姿态是否正常？5) 构图：<本场景构图硬要求>？只输出核对结论表。"
```

留白 gate **必须像素复核**（vision 构图结论只作参考）——脚本需要执行：

```bash
python3 scripts/whitespace_gate.py scenes/m3-social.png \
  --classifier sky --x0 0 --y0 0 --x1 0.30 --y1 0.45
```

退出码 0 = gate 内 0 个非纯净采样点（通过），1 = 不达标，2 = 参数错误，3 = 依赖缺失或图片读失败。底部横带换 `--classifier dark` 并改矩形坐标；分类器阈值针对源案例背景，换背景色先用 `--probe` 采样定阈值。

**预期输出**（示例形态，结论条目以实际返回为准）：vision 按核对项返回 1)–5) 的结论清单，逐条可对应回主体锚——源案例这四行的实测结论已录入 `audit.md`（见①的表）；像素脚本打印形如`非纯净采样点：0 / 4050` ＋ `判定：通过`（本包在 2026-11-30 用合成图复核过四条退出码；源案例 m3 左竖区实测为 0 / 34,710）。

多图核对**先本地拼成单图**再送 vision（`bl vision describe --image` 实测**不可**重复指定，`exit 2`）：

```bash
python3 scripts/compose_crops.py crops/face-ref.png crops/face-m2.png crops/face-m3.png \
  --box 30,10,70,55 --out crops/face-montage.png
bl vision describe --image crops/face-montage.png --prompt "图从左到右依次是：模特参考图、成图 m2 面部、成图 m3 面部。逐项比对脸型/肤色/眉/眼/鼻/唇/发，按位置逐张给出结论：可辨认为同一人 / 相似但存疑 / 明显不同人；角度、表情、造型差异如实注明并计入置信度，不当作身份矛盾。"
```

脚本退出码：0 已写出（并打印左右顺序说明）、2 参数错误、3 依赖缺失或读图失败。想直接给 `bl vision describe` 传多个 `--image` 会 `exit 2`（实测原文见 [references/error-catalog.md](references/error-catalog.md) 第 15 条）。面部三方比对与"附着部位＋手部"两区并列核对都走这条；换品类时 `--box` 按锚的附着位置重定。

人工抽验两块：**商品保真**（源图与成图并排看小字与鞋底形状）、**高危区放大裁剪独立复核**（模特场景必做）——裁剪区从锚推导＝商品附着部位（鞋→脚/腿，包→肩/手，耳饰→耳侧）＋手部这个通用高危区，另加审计提到的可疑区（如胸口徽标）；用裁剪图单独送 vision 核对数量与衔接，不依赖整图结论。

把每图结论填进 `audit.md` 固定八列，标注判定手段（像素 / vision / 目验）。**被拒图**：回传审计原文 → 用户确认 → 改 prompt 定向重渲（单图 ≤2 次，超上限特批）。三条最贵的坑（留白乱码字、vision 占比误报、"2 腿 3 鞋"漏检）实测数据与修复口径在 [references/error-catalog.md](references/error-catalog.md)。

### 步骤 5：交付与归档

**闸门**：向用户展示 `audit.md` 全表 + 全部成图，确认后才算交付。档案按①的树落盘。留白区的文案/价格**后期在设计工具叠加**，不让模型画字——种草图文案放左侧天空竖区（竖排或窄栏横排），海报价格放底部横带。任何一张不满意可单图重渲再归档（0.2 元/张级），远低于整轮重跑。最后问用户是否清理中间产物（`*.json`、被拒样本）。

## 六、参数取值来源

| 参数 | 示例值 | 从哪拿 |
|---|---|---|
| `--model`（edit） | 省略＝qwen-image-3.0 | `bl image edit --help` 默认值；pro 见⑦ |
| `--size` | `1:1` / `3:4` | 投放位决定（步骤 2 清单）；help 支持比例或像素（`2048*2048`） |
| `--watermark` / `--prompt-extend` | 均 `false` | CLI 默认 true，本案例必关（步骤 3 预防性护栏） |
| `--negative-prompt` | 基础七项；模特场景追加人体与副本项 | 实测清单，按品类实例化见 references 第 8 节；留白场景必含"价格, 数字" |
| `--image`（**`bl image edit`**，可重复） | 商品图；指定模特时追加模特参考图 | help 标注 repeatable；`--dry-run` 回显 payload 内 2 个 image 项（2026-11-30） |
| `--image`（**`bl vision describe`**，**不可**重复） | 一次一张 | 实测 `exit 2`：参数 --image 不能重复指定；多图改走 `scripts/compose_crops.py`（步骤 4） |
| `--n` | 省略＝1 | 同 prompt 变体数（max 6）；多场景＝多次调用 |
| `--seed` | 固定复现时填整数 | `bl image edit --help`；A/B 选图用 |
| `--out-dir` / `--out-prefix` | `scenes` / 场景 id | 自定，与 `audit.md` 场景 id 对齐 |
| `--dry-run` | 试参数拼装用 | 全局 flag，回显请求不生成；本地图仍会上传临时 URL（2026-11-30 实测 2.13.0） |
| vision `--model` | 省略＝qwen3-vl-plus | `bl vision describe --help` 默认值 |
| 主体锚 | `anchor.md` 全文 | 步骤 1 vision 抽取 + 人工定稿，全场景逐字复用 |
| 留白 gate 矩形与阈值 | 左 30% 宽 × 顶 45% 高；天空 B−R>30 且 B−G>15 | 步骤 4 脚本参数；换背景先 `--probe` 采样 |

完整参数表（含 pro 口径、审计 token 量级、证据边界）见 [references/params-and-costs.md](references/params-and-costs.md)。

## 七、下一步与延伸

1. **查这次花了多少**：`bl usage stats` 看调用量——**它走 Console 鉴权**，纯 API Key 环境实测 `exit 3`（`Console session is not logged in or has expired.`），需先由用户执行 `bl auth login --console`（契约豁免：改状态的登录动作，本包未发起）；不想登录就走控制台用量页，或按 张数 × 单价 对账（精确以账单为准）。
2. **换模型对比保真**：`--model qwen-image-3.0-pro`（源案例记录 2K 输出 0.5 元/张）同锚同场景重跑一轮，对比小字与鞋底纹路保真度；`wan2.7-image` 等也在 help 示例里，切模型前先单图试（未实测）。
3. **同场景出 A/B 两版**：`--n 2` 或固定 `--seed` 复现，供投放侧选图——锚与约束不动，只变种子。
4. **多 SKU 扩展**：每个 SKU 一份 `anchor.md` + 一套场景 txt，外层循环套用步骤 3/4；场景清单闸门按 SKU 批次过，费用按批报。
5. **本包重放（按场景决定，非提交前置条件）**：已有实测记录可复用——文件头已注明本轮复核范围与待验证项。投放计费资源前建议换干净会话只贴②的 prompt 裸跑一遍、再附正文跑一遍，把不一致处回写正文并更新文件头验证日期；演练/实测用过的 workaround 须与正文口径一致。
