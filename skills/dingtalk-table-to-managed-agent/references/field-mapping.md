# 字段映射（默认 = 上架表示例；用户自己的表按名称自动适配）

`scripts/discover.js` 会读两张表的真实字段，按**列名**匹配（忽略空格/括号/大小写/下划线/连字符），
所以用户换成自己的表时，只要列名语义相近就能自动对上；对不上的列**不会被回填**（不会瞎猜）。

## 1. 任务表（读）—— 默认列名与别名

| 语义 | 默认列名 | 别名 |
|---|---|---|
| 标题 | `标题` | |
| 英文名（skill 名） | `英文名` | `Skill英文名`, `英文名/Skill名` |
| 描述 | `描述信息` | `描述` |
| 类目 | `类目` | |
| 开放协议 | `开放协议` | `协议` |
| 来源 | `来源` | |
| 原链接 | `原链接` | `链接` |
| Skill 压缩包 | `Skill压缩包` | `压缩包`, `Skill附件`, `附件` |
| 验证通过 | `验证通过` | |
| 已上线 | `已上线` | |
| 作者 | `作者` | |

**任务 ≠ 一行一 Agent**：若任务表里有多行共同构成一个 Agent，或某列写明了 Agent 名，用 `task.groupField` / `task.groups` / `task.groupByTitle` 归组，
归组后该组的多个 Skill 会挂到**同一个 Agent**上，并在上架表 `关联Skill` 写多个值；详见 SKILL.md「任务 → Agent 映射」。

用途：`标题/描述/类目/英文名` 生成 Agent 与上架行；`Skill压缩包` 是需要上传时的 skill 来源；
`验证通过/已上线` 可在测完后回填（可选，见 SKILL.md 第 7 步）。

## 2. 上架表（写）—— 默认列的语义、取值来源与写法

| 列名 | 取值 | 写法/说明 |
|---|---|---|
| `标题` | Agent 显示名 | 文本，primaryDoc |
| `关联Skill` | `<skill名>@<版本>`，可写多个 | 多选：一个 Agent 挂多个 Skill 时就写多个值，如 `["a@1.0","b@1.0"]`；传 name 即可（不存在会自动新增选项） |
| `版本` | 默认 `1.0` | 文本 |
| `来源type` | `official` | 单选 |
| `上架状态` | `待上架` | 单选 |
| `项目空间` | 工作空间 ID（如 `llm-xxx`） | 从示例行读取真实值 |
| `项目开发地址` | `https://bailian.console.aliyun.com/cn-beijing/managed-agent/agents/<agentId>?workspace=<数字>&version=1` | url 字段 `{link,text}` |
| `template_id（agent_id）` | 真实 agent id | 文本 |
| `管控账号uid` | 从示例行读取（**不要写死、不要外传**，属于账号标识） | 文本 |
| `供应商provider` | `阿里云百炼` | 文本 |
| `系统提示词` | Agent 的 instructions 全文 | richText `{markdown}` |
| `描述description` | 任务表「描述信息」 | 文本 |
| `关联工具能力` | `["Managed Agent","Skill"]` | 多选 |
| `模型选择` | `性能`，与 `--model performance` 对应 | 单选，按选项名匹配 |
| `内置工具` | `["bash","read","write","edit","glob","grep"]` | 多选，与创建 Agent 时的 `--tool` 保持一致 |
| `分类标签` | 任务表「类目」→ 标签 | 单选，映射见 `config.example.json` 的 `categoryMap` / `genericCategoryMap` |
| `呈现位` | `列表` / `首页` | 单选 |
| `描述description` | Agent 能力简介 | **限长**（上架平台限制，实测 ≤50 字）：生成时按 `publish.descMaxChars`（默认 50）自动精简；存量数据按同一规则手工精简 |
| `快速开始ability_prompts` | `[{icon,name,prompt},…]` JSON 字符串 | **3~5 条示例提问**：`prompt` = 提问正文（Skill 用例原文，或依能力描述拟定）；`name` = 提问首分句（≤12 字）。禁用泛化分类式条目（典型任务/流程说明/质量检查）。**须为中文**：值内英文自动转等义中文；JSON 键名 `icon/name/prompt` 不变 |
| `Quick Start（快速开始案例）` | 由上面 prompts 拼的 markdown | richText。**3~5 条示例提问且为中文**：生成时检测到英文自动等义中文化（`publish.zhText.enabled` 默认开，链接原样保留）；存量用 `node scripts/zh_text.js scan` / `fix --commit` |
| `资源包credit_pack` | 从示例行读取的 JSON | 文本 |
| `付费资源包` | 从示例行读取 | 文本 |
| `metadata` | `{version,type,provider,contact_url,card_unactive_text,ability_prompts}` JSON | 文本，**不含图片 URL** |
| `上架备注` | skill 来源/模型/测试证据/成本口径/示例来源 | 文本，多行 |
| `成本测算（元）` | 该次测试会话的真实 token 换算 | 文本；口径写进备注 |
| `Playground在线体验链接` | `https://agent.console.aliyun.com/playground?agent-playground_v=0.0.46` | url 字段 |

### 成本口径

```
成本 = (输入 tokens × 12 + 输出 tokens × 36) / 1e6      # qwen3.8-max/性能档公开价，单位：元
```

数据来自 `GET /sessions?agent_id=<id>` 的 `usage`。**必须先确认会话已结束**（`status=idle`），
否则拿到的是中途快照（本项目有两条超长会话，快照 ¥8.86 实际为 ¥24.24）。`pipeline.js costs` 专门做这件事。

### 图片类列：三条不同规矩

| 列 | 默认 | 谁做 |
|---|---|---|
| `介绍轮播图1/2/3效果`，attachment 列 | **默认生成** | agent：`carousel.js design` 按能力写提示词 → 出图 → 上传附件 |
| `轮播图1/2/3描述`（**text**） | **默认写入** | agent：随图写入该张图的标签 |
| `头像`，attachment 列 | **默认生成** | agent：`avatar.js design` 写提示词（形象贴合该 Agent，与轮播图同一角色）→ 出 1 张 1:1 方图 → 上传 |
| `选中态卡图` / `半选中态卡图` / `未选中态卡图` / **`介绍轮播图1/2/3`（url 列，需永久图床）** / `轮播图intros` | **不回填**（待用户上传） | **必须先问用户**：用户自己上传/ agent 生图 / 不回填 |
| `效果演示（图片/视频/ppt）` | **默认回填** | agent：导出真实会话报告（md/json）或截图后作为附件上传 |

> 关键区别：**轮播图的「效果」与「头像」是附件列→默认生成；「介绍轮播图N」与「轮播图intros」需要永久 URL→不自动填**（实测附件 URL 2h 过期、资源接口需鉴权，见 [pitfalls.md](pitfalls.md) 问题 10）
> （url 列需要稳定图床，而生图只给 48 小时临时 URL，写进去会失效）。

```jsonc
"publish": {
  "imageFieldsAsked": false,                                                        // 未问过 → run 拒绝回填（仅针对图片素材列）
  "imageFields": "user",                                                            // user | agent | skip（只针对上面的"图片素材列"；头像不在此列）
  "avatar": { "enabled": true, "auto": true, "mode": "attachment", "column": "", "size": "1:1" },   // 头像默认生成；column 留空=按列名「头像」自动定位，表里没有就跳过
  "effectDemo": { "mode": "report", "formats": ["md"], "field": "效果演示" },      // report | report+screenshot | screenshot | user | skip
  "carousel": { "enabled": true, "auto": true, "mode": "attachment", "slides": 3, "parallel": 3 }
}
```

---

### 「效果演示」列怎么做（默认 md 报告）

原则：这一列应为**真实会话跑出来的结果**，不是设计稿或示意图。

| 方式 | 怎么做 | 适用 |
|---|---|---|
| **md 报告** | `session_report.js build` 导出 `reports/<slug>.md`，再由 `run` 自动 `attach --commit` 上传 | 文本/分析/写作类 skill |
| **md + json** | `effectDemo.formats = ["md","json"]`；json 含 usage/工具轨迹，便于留证与程序化处理 | 需要留证 |
| **截图** | `effectDemo.mode = "screenshot"`；由环境里的浏览器/截图能力打开 Playground 会话页截图，再 `attach --file <png> --commit` | 有可视化产出（PPT/图表/海报） |

`pipeline.js run` 在写行后会**自动**执行 md/json 报告的导出与上传；命令被人为中断时可单独重跑：

```bash
node scripts/session_report.js build  --only <slug>
node scripts/session_report.js attach --only <slug> --commit
```

附件写入的 API 流程，脚本已封装：

```
prepare_attachment_upload(baseId, fileName, size, mimeType)  → { uploadUrl, fileToken }
   ↓ PUT uploadUrl   （Header 的 Content-Type 必须与 mimeType 完全一致）
update_records(cells: { 效果演示: [{ fileToken }] })   ← 整体覆盖该字段，已有附件要一起回传
```

attachment 字段写入为**整体覆盖**；该行已有附件时，须将读出的对象数组一并写回。