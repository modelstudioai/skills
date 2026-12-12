# 轮播图提示词指南

design-first：按 agent 能力动态创作。

> **不要复用固定模板。** 复用会变成"批量套壳"：每张人物都拿平板、背景全是浅蓝米白、卡片全是浏览器窗口。
> 正确做法：先 design，让文本模型按该 Agent 的能力/类目/用例逐条逐张写提示词，再 gen 出图。

## 产出流程

1. 功能提炼：从 Agent 名称/描述/所挂 Skill 用例里总结 **3 个核心功能点**
2. 提示词设计：每个功能点一张图；三张风格统一；提示词用**英文**并含风格词；中文标签纯中文
3. 打印出图命令，可直接贴给人看

## 一致性

差异体现在**条目之间**。同一条目的 3 张必须像同一套系列：共用一套风格 + 配色 + 背景 + 同一个固定角色。
张与张的差异只用**构图、角色动作、道具、卡片形态与内容**表达，不靠换色系或换风格。

## 0. 风格指南：默认按 agent 类型自动选，兜底 3d-clay

`publish.carousel.stylePreset` 默认 `"auto"`：先按该 Agent 的类型选风格，匹配不到合适类型就用 `3d-clay`。
`theme.style` 由代码强制写入所选预设文本；头像默认跟随同一条目预设。

**分级匹配**，优先级从高到低，同级内先精确后包含：

1. 上架表分类标签 `m.publishCategory`，如「代码开发」「创意设计」
2. 任务表类目 `m.category`，如「计算机类」「医学护理学类」
3. 标题 + 描述关键词，仅前两级均未命中时使用
4. 都没命中 → `3d-clay`

分级是为了让同一类型稳定收敛到同一种风格。实测 97 行：代码开发→low-poly(20) / 内容创作→paper-collage(21) / 学术研究→line-art-accent(18) / 办公效率→iso-diorama(17) / 创意设计→toy-figurine(16) / 生活服务→3d-clay(5)。

### 0.1 类型 → 风格

| Agent 类型 | 预设 | 视觉理由 |
|---|---|---|
| 代码开发、计算机类、电子信息类、电气类、机械类、工程、仿真、算法 | `low-poly` | 几何切面、冷峻干净，工程/技术语感 |
| 学术研究、法学类、法律、论文、文献、文档、条款、校对 | `line-art-accent` | 细线稿 + 单色强调，文档/学术/严谨气质 |
| 内容创作、新闻传播学类、媒体、视频、短剧、文案、图文 | `paper-collage` | 撕纸剪报 + 网点纹理，编辑/媒体感 |
| 创意设计、设计、海报、视觉、贴纸、表情包 | `toy-figurine` | 潮玩手办质感，颜值与"想要感"最强 |
| 办公效率、工商管理类、流程、表格、报表、审批、计划 | `iso-diorama` | 等距微缩工作台，流程/工具叙事最直观 |
| 数据、金融、分析、云、安全、运维、监控、定价、财务 | `glass-gradient` | 毛玻璃 + 蓝紫极光，最"AI/云"气质 |
| 语言文学类、文言、诗词、翻译、国学、古文、润色 | `ink-guochao` | 水墨笔触 + 宣纸质感，中文文化气质 |
| 教育学类、教育、培训、课程、教学、刷题、备考 | `felt-craft` | 毛毡手作，温暖亲和 |
| 医学护理学类、医疗、护理、健康、临床、病历 | `flat-illustration` | 纯色扁平、清晰克制，医疗感干净 |
| **其它 / 通用 / 找不到合适类型** | **`3d-clay`** | 默认：3D 卡通黏土/皮克斯风，亲和通用 |

### 0.2 全部预设

除上表默认映射外，以下预设可手动指定。

| 预设 | 效果 | 最适合 |
|---|---|---|
| `3d-clay` | 3D 卡通 claymorphism 黏土 / 皮克斯风，圆润可爱 | 通用、亲和力强 |
| `3d-render` | 高端 3D 渲染 C4D / Octane 质感：光滑写实材质、影棚光、景深 | 需"高级/专业"观感、硬件设备类 |
| `flat-illustration` | 扁平化插画：纯色块、无渐变无 3D 光影、几何简化 | 强识别度、印刷感、医疗/信息图 |
| `iso-diorama` | 3D 等距微缩场景：斜 45° 小场景与微缩道具 | 流程/工具类：调试、ETL、审批流 |
| `toy-figurine` | 盲盒手办风：潮玩质感 + 亚克力底座 | 通用；收藏感强、转化好 |
| `glass-gradient` | 玻璃拟态渐变：毛玻璃卡片 + 蓝紫极光 | 数据/云/安全类 |
| `felt-craft` | 毛毡手工艺：绒线纤维 + 缝线 | 教育/生活/儿童类 |
| `low-poly` | 低多边形：几何切面、冷峻干净 | 开发/工程类 |
| `line-art-accent` | 线稿 + 单色强调：细线稿 + 一个强调色 | 文档/法务/学术类，信息密度高 |
| `paper-collage` | 纸质拼贴：撕纸剪报 + 网点纹理 | 内容/媒体创意类 |
| `ink-guochao` | 国潮水墨：笔触 + 宣纸质感 | 国学/文言文/诗词类 |
| `anime-cel` | 赛璐璐动画：平涂 + 硬边阴影 | 娱乐/游戏/创作类 |
| `pixel-8bit` | 像素风：8-bit 像素块 | 游戏类；企业页慎用 |

> 一致性提醒：上架页是**一屏并排看很多 Agent**，风格种类越少目录观感越统一。
> 自动映射收敛到 6 类。想全表统一，把 `stylePreset` 写死成某个预设名，如 `"3d-clay"`。

### 0.3 配置

```jsonc
// pipeline.config.json
"publish": {
  "carousel": {
    "stylePreset": "auto",              // auto=按类型选，默认 | 或写具体预设名=全表统一
    "styleByCategory": {}               // 可选：覆盖/追加 类型→风格，如 { "法学": "glass-gradient" }


    "styleBySlug": {},                  // 可选：单个条目指定风格，如 { "discharge-summary-writer": "3d-clay" }（优先级最高）
    // "styleBlock": "..."              // 完全自定义风格：英文描述，优先级最高
  },
  "avatar": { "stylePreset": "" }        // 留空＝跟随轮播图同条目预设
}
```

换风格后要重出图：`design --force` + `gen --force`。`design` 输出会打印本条用了哪个预设。

## 1. 两道流程

```bash
node scripts/carousel.js design --only <slug> [--force]   # ① 写提示词：零生图成本，可反复重做
node scripts/carousel.js plan   --only <slug>             #    复核将要使用的提示词
node scripts/carousel.js gen    --only <slug> --slide 1    # ② 出图：单张约 1~2 分钟
node scripts/carousel.js attach --only <slug> --commit     # ③ 回填附件列
```

- `design` 调 `bl text chat`，默认 `qwen3.8-max`、temperature 0.95，产出 `work/carousel-design.json`
- `gen` **优先使用 design 的 `prompt`**；缺失时回退内置兜底模板并打印告警
- `design` 末尾自检三项：**条目内一致性**（N 张是否共用同一 theme 前缀）+ **跨条目差异化**（配色/角色/卡片形态是否雷同）+ 条目内卡片形态是否单一

### 1.1 一致性如何保证

条目级 `theme` 的 `style`/`palette`/`background`/`character` 由代码拼成**统一前缀**，贴在每张提示词最前面
即 `slide.prompt = sharedLead(theme) + slide.body`。同一条目 N 张提示词**开头完全相同**，实测前 259 字一致，
模型只负责写"该张独有"的构图/动作/道具/卡片部分。
旧格式设计没有 theme，重新生成：`design --force`，然后 `gen` 重新出图。

## 2. 强制约束

固化在 `scripts/design_prompts.js` 的系统提示词里。

| # | 约束 | 反面案例 |
|---|---|---|
| 0 | **整体风格统一为 3D 卡通（claymorphism 黏土 / 皮克斯风）**：圆润可爱、大头身比、柔和体积光、圆角、明快干净；**禁止**写实人物/暗黑写实插画/摄影感/赛博朋克重色调 | 一版设计出了"深色写实运维工程师 + 电路墙"，风格跑偏 |
| 0.5 | **先提炼 3 个核心功能点**：依据 Agent 名称/描述/所挂 Skill 的用例归纳 3 个功能，一功能一张图；挂载多个 Skill 时功能点要体现"多能力协同" | 3 张图讲同一件事 / 漏掉主要能力 |
| 0.6 | **提示词用英文**：detailed English prompt，含风格词与配色；图内要渲染的中文标题用引号原样写出（`the big Chinese title "一键成图"`） | 中文长句提示词风格漂移、细节丢失 |
| 1 | **条目内统一、条目间区分**：同一 Agent 的 N 张共用一套风格/配色/背景/固定角色，呈现为同一系列；张内差异仅通过**构图、动作姿态、道具、卡片形态与内容**体现；**不同条目**之间才更换配色与角色 | 同一 agent 的 3 张各自一套色系，看起来不像一组 |
| 2 | **左侧只放卡通角色，同一条目固定为同一个角色**：身份/发型/服装配色一致，姿态表情与道具按张变化；身份要贴合能力场景；可用人物 / 拟人小动物 / 卡通机器人 | 全部是同一个女孩在拿平板 |
| 3 | **严禁每张都拿平板或手机**，最多出现一次；其余用能力相关道具：放大镜、示波器、显微镜、听诊器、法槌与合同、试管、画板、键盘、白板、书籍、咖啡、齿轮、档案盒、教案、报表、扳手… | 之前 9 张里 9 个平板 |
| 4 | **右侧只放"功能介绍"卡片**，形态随该张内容变化；同一条目内也不该 N 张同形态：代码编辑器、终端、流程图/故障树、数据看板、图表、文稿排版页、检索结果列表、时间线、对比表格、思维导图、文档批注… | 全是浏览器窗口 |
| 5 | **配色以条目为单位定一套**，仍保持卡通明快：深空蓝、薄荷绿奶油白、暖橙奶油黄、蓝紫科技、清新学术蓝白、紫粉创意、医疗青白…；同一条目 N 张共用这套色系，**条目之间才换色系** | 同一 agent 三张分别蓝/绿/橙，配色跳脱 |
| 6 | **文字**：中文主标题大字，即标签，≤8 字清晰无乱码；可一行副标题；卡片内用图形化 + 简短中文关键词，避免密集小字 | 密集英文列表 → 全乱码（"Nu3OirvJomaption"） |

## 3. 提示词写法（英文）

**条目级**先定 `functions` 三个核心功能点，再定 `theme`：`style` / `palette` / `background` / `character`，英文。
`theme` 由代码拼成**统一前缀**贴到每张前面，保证三张同风格同配色同角色。

**每张的 `body`**：英文，约 60~110 词，只写该张独有内容。

1. 构图，同条目内换机位/视角也算差异
2. 角色动作、姿态、表情：保持同一角色，与其它两张不同
3. 该张道具：避免重复平板/手机，最多一张出现平板
4. 右侧卡片形态与卡片内部内容，以图形化表达为主
5. **图内只有一个大号中文主标题**：写成 `the big Chinese title "标签"`；代码会再补一句把文字钉死

最终出图提示词 = `sharedLead(theme) + body + slideTextClause(tag)`，全英文加引号内的中文标题。

`design` 输出的 JSON 结构：

```jsonc
{
  "functions": ["功能一", "功能二", "功能三"],
  "theme": {
    "style": "English: 3D cartoon claymorphism, Pixar-like, soft matte clay, bright",
    "palette": "English: unified palette (main/accent/background + mood)",
    "background": "English: background & texture (shared by all three)",
    "character": "English: fixed character — identity, hair, outfit colors, body type"
  },
  "slides": [
    { "tag": "中文标签(≤8字，纯中文)", "func": "对应功能点",
      "pose": "该张动作表情", "props": "该张道具",
      "cardStyle": "右侧卡片形态", "cardContent": "卡片内容",
      "body": "English scene description (60~110 words)",
      "prompt": "sharedLead(theme) + body + slideTextClause（实际出图用）" }
  ]
}
```

`design` / `plan` 按可交付格式打印：**## 核心功能 → ## 介绍图方案：整体风格设定 + 统一配色 + 背景质感 + 固定角色）→ 每张（标签 / 动作道具 / 英文提示词 / 生成命令）**。

## 4. 实测样例

旧格式样例，中文提示词，仅作画面参照；新格式见第 3 节。

**A. 技术调试类 Agent / 标签「根因定位」**　蓝紫卡通、卡通工程师侦探

> 3D卡通claymorphism黏土质感皮克斯风，16:9横版Banner，明快蓝紫科技配色，圆润干净，禁止写实摄影。背景为柔和渐变深蓝到浅紫的圆形实验室，漂浮半透明圆角代码块、柔光气泡和细小星点。左侧只放一位圆头大眼的卡通工程师侦探，短发，穿蓝色工装背带裤和白色圆领衫，戴黄色护目镜，站姿微侧身，表情专注自信，右手高举黏土质感放大镜，左手食指指向右侧卡片，脚边有呆萌小甲虫道具和一枚发光齿轮。右侧只放一张悬浮圆角故障树流程卡片…配少量中文关键词：假设、隔离、根因，不要密集小字。画面上方居中留白处放大号中文标题「根因定位」，标题清晰无乱码，下方一行短副标题「先找原因再修复」。整体柔和体积光，高饱和但不刺眼，圆润可爱，构图左人右卡，无水印。

**B. 文献检索类 Agent / 标签「结果去重」**　薄荷绿+奶油黄、圆胖卡通整理机器人

> 左侧：圆胖的白色+薄荷绿卡通整理机器人，推着装满论文托盘的小车，旁边有印章与回收箱 → 右侧：去重对比合并看板（两篇论文 → 箭头 → 合并后的汇总表，绿色对勾）。中文「结果去重」+「相似条目自动合并」。

**C. 学术写作类 Agent / 标签「摘要润色」**　薄荷绿奶油白、卡通科研编辑

> 左侧：青色短发青年女性科研编辑，站姿，一手持打印摘要一手拿红蓝铅笔 → 右侧：期刊式文稿排版页卡片（标题、摘要段落、修改痕迹高亮）。

同一条目的其余两张亦各不相同：技术调试类条目的另两张分别为「卡通数据分析员坐姿 + 显微镜与证据卡」与「卡通运维工程师 + 对比验证看板」。

## 4.5 头像：电影感写实人像

头像与轮播图风格不同：轮播图是插画风，头像是**写实电影感人像**。模板固化在 `design_prompts.js` 的 `AVATAR_SYSTEM`：

```
A [gender] figure seen from behind, turning to reveal about one-third of their profile; [hairstyle description];
wearing [accessories/clothing details]; [skin tone] skin; dramatic [color] studio lighting creating strong rim
lighting along the contours of the face and shoulders; a [background color] gradient background (darker at the top,
lighter at the bottom) with subtle [background texture]; horizontal motion-blur lines extending toward the right
side of the frame, creating a sense of speed and a long-exposure time-lapse effect; cinematic portrait photography;
shot on medium-format camera; shallow depth of field; high contrast; fashion magazine style; highly detailed skin
texture; 8K resolution
```

模型只负责把 7 个 `[]` 占位符换成英文内容，且**必须贴合该 Agent 的能力**：

| 占位符 | 填什么 |
|---|---|
| `[gender]` | male / female / androgynous |
| `[hairstyle description]` | 发型，贴合 Agent 气质 |
| `[accessories/clothing details]` | 服饰配饰，与能力相关 |
| `[skin tone]` | warm beige / deep brown / fair porcelain |
| `[color]` | 轮廓光颜色：cyan / violet / coral / amber |
| `[background color]` | 渐变底色：deep indigo / soft charcoal |
| `[background texture]` | 背景纹理：fine grain / subtle circuit lines |

产出 JSON 字段：`gender` / `hairstyle` / `outfit` / `skin` / `lightingColor` / `bgColor` / `bgTexture` / `prompt`。

### 两个适配点

- **Midjourney 参数**：模板末尾的 `--ar 1:1 --style raw --v 6.1` 本 CLI 不支持。脚本会剥掉这些参数，尺寸由 `--size 1:1` 控制。
- **图内无文字**：模板不含文字约束，代码会补 `No text, letters, numbers, watermark or logo anywhere in the image.`，负向词也带 `文字/乱码/卡通/3D渲染`。

### 人像参考图

`publish.avatar.refImage` 填参考图 URL 或本地路径，两种用法：

| refMode | 行为 | 适用 |
|---|---|---|
| `prompt`（默认） | 参考图只作风格标杆，不喂给模型；每个人像由模板生成 | 6 格情绪板这类拼图参考，避免模型照抄成网格 |
| `edit` | 走 `bl image edit --image <ref>`，作为 img2img 底图 | 单人人像参考图，想要更贴近参考的构图/光线 |

```bash
node scripts/avatar.js design --only <slug> [--force]   # 写提示词
node scripts/avatar.js plan   --only <slug>             # 复核
node scripts/avatar.js gen    --only <slug> [--force]   # 出图：1:1、2048×2048
node scripts/avatar.js attach --only <slug> --commit    # 回填「头像」列
```

换模板或换参考图后要重出：`design --force` + `gen --force`。

## 5. 兜底模板

仅当某条没做 design 时使用。

`scripts/carousel.js` 内置通用模板：左人物 + 右卡片 + 中文大字。但**它只是防崩兜底**：出图前请务必先 `design`。
兜底模板的可覆盖项：`styleBlock` / `leftBlock` / `extraPrompt` / `tags` / `scenes` / `subtitles` / `chips`；`chips` 仅在显式给出中文标签时绘制。

## 6. 参数（默认值）

| 参数 | 默认 | 说明 |
|---|---|---|
| `--model` | `qwen-image-3.0` | 中文文字渲染最稳 |
| `--size` | `16:9` | 约 2688×1536，与平台参考图同比例 |
| `--watermark` | `false` | 上架物料不要水印 |
| `consistency` | `none` | 同一条目靠**统一提示词前缀**保证配色/风格一致；若出图仍偏色，可改 `seed`（同一条目 N 张用同一个 seed）加强，`img2img` 仅特殊场景备用 |
| `designModel` | `qwen3.8-max` | 写提示词用的文本模型 |
| `designTemperature` | `0.95` | 提高多样性，避免几条方案雷同 |
| 提示词语言 | 英文 | 强制英文（含风格词）；图内中文标题用引号钉死，负向词里带 `乱码/文字` 类词避免多余文字 |

## 7. 默认开关与回填规则

**默认就生成**：`publish.carousel.enabled = true`、`auto = true` → `pipeline.js run` 回填完会自动接着 design → gen → attach。
想关掉：`enabled = false`，或本次 pipeline 加 `--no-carousel`；`auto = false` 则只手动跑。
**计费**：按量计费、单张约 1~2 分钟 —— 批量前把「条数 × 张数」告知用户。

**并行策略**：一次把同一条目的 N 张同时生成（每次 `bl` 只调 1 张 → N 个进程并行）。

**为什么"多进程"也会限流？** 限流额度是**按账号 / 工作空间 + 模型**的 QPM/TPM 算的，
与"用几个进程"无关：1 个进程连发 3 个请求、或 3 个进程各发 1 个，服务端看到的都是"同一账号同时来了 3 个请求"。
多进程只是让请求**同时到达**，不会让配额翻倍。

- 默认 `parallel = 3`；`--parallel N`（≤8）可覆盖。实测 3 张并行 ≈ **1.5~2.5 分钟**；串行 ≈4.5 分钟
- 并发 3 时**第 3 个请求常被突发限流**，见 `error-code#rate-limit` → 脚本**自动退避重试** 20s / 45s 后即可成功；
  实测一次：`⏳ slide3 触发限流，20s 后重试` → `✅ 71s`，3 张总耗时 1分34秒
- 并发 ≥4 更容易连续限流；建议保持 3，或按账号额度降到 2
- `bl quota list` 只列出**文本模型**的 QPM/TPM，图像模型不在其中，所以图像模型的并发上限以"实测 + 重试"为准

回填范围：只用附件列。

| 列 | 处理 |
|---|---|
| `介绍轮播图1/2/3效果`（attachment） | ✅ 上传生成的图片（覆盖写，重生成后重跑 attach --commit 即更新） |
| `轮播图1/2/3描述`（text） | ✅ 写入该张图的标签 |
| `介绍轮播图1/2/3`（url） | ⛔ 不回填：生图只给 48h 临时 URL，写进去会失效 |
| `轮播图intros`（text，含 img+tag） | ⛔ 同上，需要稳定 CDN 链接 |

## 8. 已知现象

- **模型会自带小字/角标**（如右上「DATAOPS」「DocuSort」「准确率 99.9%」）：不想要就在 prompt 里加"不要品牌角标、不要额外数据徽标"。
- **长英文单词偶有乱码**（如 `NullPoniter`）：中文关键字最可靠，英文字段宜尽量少用。
- **单张出图 1~2 分钟**：建议 `--slide N` 逐张出，避免长命令被中断；脚本每张落盘即记状态，中断可续跑。
- 单张 PNG ≈ 2.6~3.4MB（2688×1536）。