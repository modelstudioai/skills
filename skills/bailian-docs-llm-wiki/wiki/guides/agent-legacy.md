# agent legacy

`agent legacy` 是百炼「历史文档」分支，收录旧版 Flow Agent 相关能力，核心是**智能体应用（Agent 1.0）**及其配套的 **Prompt 模板 / Prompt 反馈优化**工具链。Agent 1.0 以零代码方式把大模型与知识库（RAG）、插件连接，由模型自主规划并调用工具；该形态仅在**旧版百炼控制台**提供创建入口。本页汇总开发者需要关注的模型与参数、调用方式、以及各类容量与地域限制。

## 文档范围与入口

历史文档目录当前仅包含 Flow Agent（旧版）一个子分支，参见 [历史文档](../../raw/application-user-guide/agent-legacy.md) 与 [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md)，其下四篇正文为：

| 文档 | 内容 |
| --- | --- |
| 智能体应用（Agent 1.0） | 工作原理、模型/提示词/RAG/插件配置、发布与 API 调用、版本管理、计费 |
| Prompt模板概述 | 预置与自定义模板的区别、控制台与 API 使用流程 |
| 自定义Prompt模板 | 文本/图片生成模板创建、ICIO / CRISPE / RASCEF 框架 |
| Prompt反馈优化 | 基于输入输出样例的多轮自动优化（优化包） |

控制台入口：

- Agent 1.0 应用：旧版控制台 `bailian-legacy.console.aliyun.com` → **应用管理** → **创建应用** → **智能体应用**。新版控制台在**创建智能体**弹窗底部提供**旧版 Agent 创建入口**跳转。
- Prompt 相关工具：**工具 > 提示词管理**（`bailian.console.aliyun.com/flow-agent/prompt-manage`）。

## 支持的模型与核心能力

**模型**：千问系列（如 `千问-Plus`、`通义千问-Plus-Latest 128K`）及自定义部署模型；下拉框中点击**更多模型**扩展选择。反馈优化任务的推理模型推荐 `千问-Max`。

**能力组件**（详见 [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)）：

- **知识库（RAG）**：检索私有知识库作为生成依据，降低幻觉；检索文本占用上下文窗口。
- **插件**：官方预置工具（代码执行、图像生成、天气查询、联网搜索等）+ 自定义插件。
- **系统提示词**：定义角色、输出格式、约束条件，并显式引导工具使用时机。
- **交互**：多轮文本对话，支持上传文档/图片/视频/音频作为附件。

**Prompt 工程框架**（自定义模板的「基于 Prompt 工程创建」模式）：

| 框架 | 字段 | 适用场景 |
| --- | --- | --- |
| ICIO | Instruction / Context / Input Data / Output Indicator | 明确单步任务：数据分析、内容生成、摘要 |
| CRISPE | Capacity and Role / Insight / Statement / Personality / Experiment | 角色扮演类交互：客服、创意写作、面试模拟 |
| RASCEF | Role / Action / Script / Content / Example / Format | 多步骤复杂流程：项目规划、战略分析 |

## 关键参数

### 模型参数（模型下拉框右侧设置图标）

| 参数 | 说明 |
| --- | --- |
| 最长回复长度 | 生成内容长度上限，不含提示词；上限随模型不同 |
| 携带的上下文轮数 | 输入模型的最大历史对话轮数，越大相关性越强 |
| 温度系数 | 随机性控制，取值范围 `[0, 2)` |
| 推理模式 | 是否开启思考；不支持推理的模型该项不可配置 |

### 容量与格式限制

| 项 | 限制 |
| --- | --- |
| 应用版本 | 版本 ID 自 V1.0 递增，每应用最多保留 10 个，超出覆盖最早版本 |
| 自定义插件超时 | 5 秒 |
| 提示词输入框（由模板创建应用） | 最多 6144 字符 |
| 模板名称 / 优化任务名称 | 最多 20 字符 |
| Prompt 工程框架各输入项 | 每项 0/2000 字符，带 `*` 为必填 |
| 反馈优化初始 Prompt | 必填，最多 6000 字符 |
| 样例数据 | `.xlsx`/`.xls`，≤20 MB，≤100 条；建议 5~10 条且覆盖每种场景 |
| 评测数据 | 必填，≤100 条；建议 ≥20 条，越多效果越好 |

## 使用方式

### 1. 创建并发布智能体

1. 旧版控制台创建智能体应用 → 选择模型 → 配置系统提示词、知识库、插件。
2. 左侧对话框测试（界面会显示字数与输入/输出 token 统计）。
3. 右上角**发布** → 确认版本信息 → **确认发布**。**发布是 API 调用与集成的前提**。
4. **发布渠道 > 调用方式 > API**：点击**API 调试**在线调试，或点击**API KEY**获取密钥；调用时将 `YOUR_API_KEY` 替换为实际百炼 API Key。
5. 也可发布到钉钉、微信公众号等第三方平台，或作为组件集成。

RAM 账号创建的应用，发布前需具备服务关联角色权限 `ram:CreateServiceLinkedRole`。

### 2. 版本管理与应用复制

- **应用配置 > 版本管理**：时间线展示当前草稿、线上版本（带「最新」标签）与历史版本；可编辑版本描述，或**覆盖当前草稿**回滚（会覆盖现有草稿，需二次确认）。
- **应用管理 > 更多 > 复制应用/删除应用**：适用于 A/B 提示词或模型、按受众定制、重大变更前备份。

### 3. Prompt 模板（API 流程）

标准流程为「创建模板 → 按 ID 拉取 → 填充变量 → 发送给模型」，参见 [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md)：

1. 获取 `workspaceId`（业务空间 ID）。
2. `CreatePromptTemplate` 创建自定义模板；`ListPromptTemplates`（`type=System`）列出全部预置模板及变量。
3. `GetPromptTemplate` 传入 `workspaceId` + `promptTemplateId`，返回 `variables`、`content`、`name` 等字段。
4. 业务代码用实际值替换 `${var}` 占位符后送入模型。

`GetPromptTemplate` 响应示例（节选）：

```json
{
  "variables": ["platform", "topic", "num1", "num2"],
  "promptTemplateId": "cfec40c311f14f3e976403059d8f0116",
  "name": "营销文案生成",
  "content": "你是一名在${platform}平台...以\"${topic}\"为核心主题...至少插入${num1}个emoji...最多${num2}个热门推荐标签..."
}
```

控制台侧：模板卡片 **更多（···）> 创建应用** 可把模板内容直接填充到智能体提示词；**复制模板 / 复制到自定义模板**生成「原名称_副本_时间戳」的可编辑副本。OpenAPI 调试页的 **SDK 示例**推荐 V2.0 代系，运行需配置 `accessKeyId` / `accessKeySecret`。

### 4. 自定义模板与反馈优化

- 自定义模板支持**文本生成**（自定义创建 / 基于 Prompt 工程创建）与**图片生成**（分别填写正向 Prompt 与负向 Prompt，控制「应包含」与「应排除」内容），详见 [自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md)。
- 反馈优化以**优化包**为单位：**提示词管理 > 反馈优化 > 新增优化包**，依次配置任务名称、推理模型、初始 Prompt（只描述任务目标）、样例数据（可选）、评测数据（必填），开始优化。系统把样例注入 Prompt，并基于评测数据做多轮评估—反思—优化，从候选 Prompt 中择优。产出可**保存为 Prompt 模板**或**直接创建智能体应用**，详见 [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)。

## 限制和注意事项

- **地域限制**：Prompt 模板与自定义模板文档明确「仅适用于华北2（北京）地域」，跨地域调用前需确认业务空间所在地域。
- **控制台割裂**：Agent 1.0 只能在旧版控制台创建与管理，新旧控制台通过跳转入口互通。
- **Assistant API 不等价**：可用 Assistant API 创建功能类似的应用，但**不支持控制台管理**，无法沿用本页的发布/版本管理流程。
- **上下文预算**：RAG 检索切片、长期记忆内容都会合并进 Prompt 并占用上下文窗口，需控制检索条数与切片长度以避免超限。
- **计费**：仅创建应用不收费；调用按模型类型与 Token 计费。RAG 切片增加输入 Token 从而增加费用；部分官方 MCP（文生图、文生视频、语音合成等）按模型调用计费，第三方 API 费用由第三方收取；长期记忆存储不收费，记忆体占用的 Token 暂不计费。
- **RAG 不命中排查顺序**：先做知识库命中测试看相似度得分 → 调整检索配置 → 在提示词中约束「仅基于知识库回答」 → 必要时更换模型。

> **注意**：Agent 1.0 正文的「智能体能力」仅列出知识库与插件，但计费章节又出现 MCP 与长期记忆条目；两处能力清单不一致，实际可用组件请以旧版控制台配置界面为准。

> **注意**：预置 Prompt 模板标注「不支持修改」，但控制台提供「复制模板 / 复制到自定义模板」路径；需要改动时应先复制为自定义副本，而非直接编辑预置模板。同时预置模板的卡片视图「可能因控制台版本而异」，稳定的枚举方式是调用 `ListPromptTemplates`（`type=System`）。

> **注意**：字符上限在不同入口不一致——模板填充到应用提示词框为 6144 字符，反馈优化初始 Prompt 为 6000 字符，Prompt 工程框架单字段为 2000 字符。长 Prompt 从反馈优化产物回填应用时需注意截断风险。

> **注意**：本分支为历史文档，Agent 1.0 属旧版形态；新项目建议评估新版智能体能力，旧版内容可能不再同步更新。

## 来源文档

- [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-flow-agent)
- [历史文档](../../raw/application-user-guide/agent-legacy.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-legacy)
- [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/single-agent-application)
- [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-template)
- [自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-custom-template)
- [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-feedback-optimization)


