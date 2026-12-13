# agent legacy

本页汇总百炼平台「历史文档（agent legacy）」下的旧版能力，即 **Flow Agent（旧版）** 体系，包括智能体应用（Agent 1.0）与 Prompt 工程工具链（模板管理、自定义模板、反馈优化）。这些能力仍可正常使用，但入口与新版控制台分离，新建项目建议优先评估新版智能体应用；本页主要用于维护存量应用与理解旧版配置项。

## 文档结构与入口

[历史文档](../../raw/application-user-guide/agent-legacy.md) 是目录页，其下唯一分支为 [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md)，包含 4 篇正文：

| 文档 | 内容 |
| --- | --- |
| 智能体应用（Agent 1.0） | 零代码智能体的创建、配置、发布、调用与计费 |
| Prompt模板概述 | 预置/自定义模板的区别、管理、API/SDK 调用 |
| 自定义Prompt模板 | 文本/图片生成模板创建、ICIO/CRISPE/RASCEF 框架 |
| Prompt反馈优化 | 基于输入输出样例的 Prompt 自动优化（优化包） |

控制台入口：

- Agent 1.0 应用：**旧版控制台** `bailian-legacy.console.aliyun.com/cn-beijing/?tab=app#/app-center` → 创建应用 → 智能体应用 → 立即创建。新版控制台「创建智能体」弹窗底部有 **旧版 Agent 创建入口**，旧版顶部有 **前往新版**。
- 提示词工具：左侧导航栏 **工具 > 提示词管理**（`bailian.console.aliyun.com/flow-agent/prompt-manage`）。

> **注意**：Agent 1.0 应用明确「仅旧版控制台支持」，而提示词管理页面链接指向新版控制台域名。两类功能的控制台入口不统一，实际操作时以控制台内跳转为准。

## 智能体应用（Agent 1.0）

### 支持的模型与核心能力

依据 [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)：

- **模型**：千问系列（如 `千问-Plus`，可通过「更多模型」扩展）与自定义部署模型。
- **知识库（RAG）**：检索私有知识库作为回答依据，降低幻觉。检索文本会占用上下文窗口。
- **插件**：官方插件（代码执行、网络搜索、文生图等）+ 自定义插件。
- **交互**：多轮文本对话；支持上传文档、图片、视频、音频作为附件。

工作模式为「模型自主决策」：识别意图 → 规划任务 → 自主调用工具 → 整合结果。若需要确定性的多步骤编排，应使用工作流而非智能体。

### 关键参数

| 参数 | 说明 | 取值/约束 |
| --- | --- | --- |
| 最长回复长度 | 生成内容长度上限，不含提示词 | 上限随模型而异 |
| 携带的上下文轮数 | 输入模型的最大历史对话轮数 | 越多相关性越强，Token 消耗越高 |
| 温度系数 | 生成随机性 | `[0, 2)` |
| 推理模式 | 是否开启思考 | 模型不支持时该项不可配置 |
| 系统提示词 | 角色、输出格式、约束、工具使用引导 | 建议显式点名工具及触发时机 |

### 发布与调用

1. **必须先发布**：应用管理界面右上角 **发布** → 确认版本信息 → 确认发布。未发布无法调用或集成。
2. 版本 ID 从 `V1.0` 递增，**每个应用最多保留 10 个版本**，超出后自动覆盖最早版本。
3. RAM 账号创建的应用，发布前需具备 `ram:CreateServiceLinkedRole` 权限。
4. 调用：**发布渠道 > 调用方式 > API**，可进入 API 在线调试或查看 API Key；请求中 `YOUR_API_KEY` 需替换为真实百炼 API Key。
5. 其他渠道：钉钉、微信公众号等第三方平台，或发布为可复用组件嵌入业务系统。

### 版本管理与复制

- **应用配置 > 版本管理**：时间线展示当前草稿、线上版本（带「最新」标签）与历史版本；可编辑版本描述，或 **覆盖当前草稿** 回滚（会覆盖现有草稿，需二次确认）。
- **应用管理 > 更多 > 复制应用/删除应用**：适用于 A/B 提示词或模型、面向不同受众定制、重大变更前备份。

### 计费要点

- 仅创建应用不收费；问答按模型类型与 Token 用量计费。
- 知识库检索切片计入模型输入 Token，会推高费用。
- 部分官方 MCP（文生图、文生视频、语音合成等）按模型调用计费；涉及第三方 API 的 MCP 费用由第三方收取。
- 长期记忆存储不收费；记忆体内容会合并进 Prompt 增加 Token，但**该部分 Token 暂不计费**。

## Prompt 模板体系

### 模板类型对比

参见 [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md)：

| 维度 | 预置模板 | 自定义模板 |
| --- | --- | --- |
| 来源 | 百炼提供，覆盖多业务场景 | 控制台或 API 创建 |
| 效果 | 已优化，稳定 | 取决于设计质量，需迭代 |
| 修改 | **不支持直接修改** | 可编辑 |
| 适用 | 通用场景（创意文案、办公助理）、缺乏 Prompt 经验 | 特定业务（金融风控、医疗咨询）、严格输出格式（JSON、列表） |

> **注意**：预置模板标注「不支持修改」，但可通过 **复制模板 / 复制到自定义模板** 生成副本（命名为 `原名称_副本_时间戳`）后编辑。需要改动预置模板时走复制路径，不要期望原地编辑。

### 工作流程

创建模板（拿到模板 ID）→ 通过 API 拉取模板 → 用业务数据填充 `${变量}` → 将生成的 Prompt 发给目标模型。

### 使用方式

**控制台**

- 模板卡片 **更多（···） > 创建应用**：模板内容自动填入智能体应用的提示词编辑框，随后选择模型（如通义千问-Plus-La[test 1](test-1.md)28K）执行测试，界面展示回复与输入/输出 Token 统计。
- 卡片操作：查看详情（名称、类别、内容、变量、模板 ID、接口示例）、复制内容、编辑、复制模板、删除。
- 列表支持按类型筛选（全部 / 文本生成 / 图片生成）与搜索。

**API**

| 接口 | 用途 | 关键参数 |
| --- | --- | --- |
| `ListPromptTemplates` | 获取模板列表，`type=System` 拉取全部预置模板及变量 | — |
| `GetPromptTemplate` | 按 ID 获取模板内容与变量列表 | `workspaceId`、`promptTemplateId` |
| `CreatePromptTemplate` | 创建自定义模板 | 业务空间 ID + 模板配置 |

`workspaceId` 为业务空间 ID（参见「获取 APP ID 和 Workspace ID」）；`promptTemplateId` 可从模板卡片复制。`GetPromptTemplate` 返回示例：

```json
{
  "variables": ["platform", "topic", "num1", "num2"],
  "promptTemplateId": "cfec40c311f14f3e976403059d8f0116",
  "requestId": "8C616xxx",
  "name": "营销文案生成",
  "content": "你是一名在${platform}平台具有丰富经验的专业爆款营销文案策划人……"
}
```

**SDK**：在 OpenAPI 调试页填入 `workspaceId`、`promptTemplateId` 后，切换到 **SDK 示例** 页签，选择 **V2.0（推荐）** 与目标语言，在线运行或下载完整工程，配置 `accessKeyId` / `accessKeySecret` 后执行。

> **注意**：控制台「查看详情」抽屉中的接口信息仅为**核心代码片段，不能直接运行**；完整可运行示例请取 OpenAPI 调试页的 SDK 示例。

**为什么用接口而非代码里拼字符串**：逻辑与内容分离（改 Prompt 无需改代码/重新部署）、集中管理与团队协作、跨服务 Prompt 版本一致。

### 自定义模板创建

参见 [自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md)。

**文本生成模板**，两种输入模式：

- **自定义创建**：已有 Prompt 直接粘贴，可点右上角 **优化** 后保存。
- **基于 Prompt 工程创建**：选择框架并分字段填写，每项上限 2000 字符（带 `*` 为必填）；可添加「期望样例（用户输入 + 模型输出）」后 **开始优化**，或直接 **复制完整 prompt**。

| 框架 | 字段 | 适用场景 |
| --- | --- | --- |
| ICIO | Instruction / Context / Input Data / Output Indicator | 简单明确的任务：数据分析、内容生成、摘要 |
| CRISPE | Capacity and Role / Insight / Statement / Personality / Experiment | 需扮演角色：智能客服、创意写作、面试模拟 |
| RASCEF | Role / Action / Script / Content / Example / Format | 多步骤复杂流程：项目规划、战略分析、流程设计 |

**图片生成模板**：基础信息选「图片生成」，分别填写 **正向 Prompt**（应包含的内容）与 **负向 Prompt**（应排除的内容），保存即可。

### Prompt 反馈优化

参见 [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)。以「优化包」为单位，在提示词管理的 **反馈优化** 分类下 **新增优化包**。

| 配置项 | 约束 | 建议 |
| --- | --- | --- |
| 任务名称 | 必填，≤ 20 字符 | — |
| 推理模型 | 必填，用于多轮评测推理 | 千问-Max |
| 初始 Prompt | 必填，≤ 6000 字符 | 只描述任务目标 |
| 样例数据（可选） | `.xlsx/.xls`，≤ 20 MB，≤ 100 条；支持上传或从样例库选择 | 5~10 条，每种场景至少 1 条 |
| 评测数据 | 必填，≤ 100 条 | ≥ 20 条，越多越好 |

机制：将部分样例数据写入 Prompt → 在评测数据上用推理模型多轮自动评估、反思、优化 → 选出最佳候选 Prompt。与不带数据的「Prompt 自动优化」相比，反馈优化以用户真实数据为评估标准，实际场景表现更好。优化结果可 **保存为 Prompt 模板** 或直接 **创建智能体应用**。

> **注意**：样例/评测数据的**硬上限均为 100 条**，而文档建议值（5~10 条 / ≥20 条）是经验值，二者不要混淆；样例数据仅部分会被自动选入 Prompt，并非全量注入。

## 限制与注意事项

- **地域限制**：Prompt 模板与自定义模板文档均标注「仅适用于华北2（北京）地域」。
- **字符上限不一致**：智能体应用提示词输入框上限 **6144 字符**；反馈优化初始 Prompt 上限 **6000 字符**；Prompt 工程框架每字段 **2000 字符**；模板/任务名称 **20 字符**。跨功能复制长 Prompt 时注意截断风险。
- **自定义插件超时 5 秒**，长耗时外部接口需自行异步化或改造。
- **版本上限 10 个**，超出自动覆盖最早版本；重要版本请通过复制应用另行备份。
- **发布是调用前提**，草稿状态无法通过 API 调用。
- **RAG 上下文占用**：检索切片计入上下文窗口，需调整检索策略与文本长度避免超限。
- **API 创建智能体**：可用 Assistant API 创建功能类似的应用，但**不支持控制台管理**，与旧版控制台应用是两套体系。
- **预置模板展示差异**：提示词管理页主要展示自定义模板，预置模板卡片视图随控制台版本而异；获取预置模板的可靠方式是 `ListPromptTemplates`（`type=System`）。

## 常见问题

**配置了知识库但回答与知识库无关？**
先做知识库命中测试查看相似度得分；得分低则调整检索配置；在提示词中明确要求「仅基于知识库内容回答」；仍不稳定可更换模型。

**调用报错怎么办？**
参见百炼错误码文档排查。

**旧版能力是否还该用于新项目？**
旧版文档已归入「历史文档」目录，Agent 1.0 仅旧版控制台可创建。存量应用可继续维护，新建应用建议评估新版智能体能力后再决定。

## 来源文档

- [历史文档](../../raw/application-user-guide/agent-legacy.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-legacy)
- [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-flow-agent)
- [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-template)
- [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/single-agent-application)
- [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-feedback-optimization)
- [自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-custom-template)


