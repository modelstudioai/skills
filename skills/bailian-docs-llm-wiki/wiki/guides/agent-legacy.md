# agent legacy

`agent legacy` 指百炼平台早期推出的基于 Flow 架构的智能体能力体系（即 Agent 1.0），其核心是通过提示词驱动、零代码集成知识库（RAG）与插件（MCP），实现模型能力的边界扩展。该体系已逐步被新版 Agent（基于 MCP 协议与结构化工具调用）替代，但仍在华北2（北京）地域的旧版控制台中完整支持，适用于存量应用维护与特定场景迁移过渡。

## 支持的模型与功能

- **模型支持**：仅限旧版控制台可用模型，包括 `千问-Plus`、`千问-Max` 等千问系列模型及用户自定义部署模型；不支持新版控制台中的 Qwen-VL、Qwen-Audio 等多模态模型。
- **核心能力**：
  - **知识库（RAG）**：支持连接私有文档知识库，检索结果注入模型上下文，用于垂直领域问答；[智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md) 明确指出“从知识库中检索到的文本会占用模型的上下文窗口”，需主动调优切片长度与检索策略。
  - **插件（MCP）**：支持调用平台预置工具（如代码执行、文生图、天气查询）及自定义插件；自定义插件有严格超时限制（5 秒），详见[智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)。
  - **Prompt 工程支持**：提供结构化 Prompt 模板（ICIO/CRISPE/RASCEF）、反馈优化、变量填充等能力，覆盖文本生成与图片生成两类任务；[自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md) 详细说明了三类框架的适用场景与字段约束。

> **注意**：文档 3 与文档 4 均强调该能力“仅适用于华北2（北京）地域”，但文档 1 的导航链接未标注地域限制。实际使用中必须确认控制台地域为 `cn-beijing`，否则提示词管理、应用创建等功能不可见或返回 404。

## 关键参数

| 参数 | 说明 | 取值范围/约束 | 来源 |
|------|------|----------------|------|
| **最长回复长度** | 模型生成内容的 token 上限（不含提示词） | 因模型而异，如 `千问-Plus` 默认 8192 | [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md) |
| **携带的上下文轮数** | 输入模型的最大历史对话轮数 | 影响多轮一致性，建议 5–10 轮 | [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md) |
| **温度系数（temperature）** | 控制输出随机性 | `[0, 2)`，0 表示确定性输出 | [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md) |
| **Prompt 模板变量** | 模板中 `${variable}` 占位符 | 最大支持 6144 字符输入（含变量展开后） | [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md) |
| **反馈优化样例数** | Prompt 自动优化所需数据量 | 样例集建议 5–10 条（覆盖全类别），评测集 ≥20 条 | [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md) |

## 使用方式

1. **控制台路径**：  
   访问旧版控制台 [应用管理](https://bailian-legacy.console.aliyun.com/cn-beijing/?tab=app#/app-center)，选择 **智能体应用** → **立即创建**；或通过左侧导航栏 **工具 > 提示词管理** 进入 Prompt 管理页。

2. **Prompt 模板使用流程**（四步闭环）：  
   - 创建模板（控制台或 API）→ 获取 `promptTemplateId`  
   - 调用 `GetPromptTemplate` API 拉取模板内容与 `variables` 列表  
   - 将业务数据填入变量（如 `"platform": "小红书", "topic": "智能蓝牙耳机"`）生成最终 Prompt  
   - 将生成 Prompt 发送给目标模型（如 `qwen-plus`）获取结果  
   详见 [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md) 的“工作流程”章节。

3. **API 集成要点**：  
   - 必须传入 `workspaceId`（业务空间 ID）与 `promptTemplateId`  
   - 模板变量填充需严格匹配 `variables` 数组中声明的键名  
   - 不支持在 API 调用中动态修改模板结构，仅支持变量值替换  

## 限制和注意事项

- **地域锁定**：全部功能仅在华北2（北京）地域可用，跨地域调用将失败；控制台 URL 必须包含 `cn-beijing`，新版控制台默认跳转至 `cn-shanghai`，需手动切换或点击“旧版 Agent 创建入口”。
- **版本管理**：每个智能体最多保存 10 个发布版本，超出后新版本自动覆盖最早版本；回滚操作仅覆盖草稿，不影响线上服务。
- **[Token](../concepts/token.md) 计费细节**：  
  - 知识库检索文本、长期记忆内容均计入模型输入 [Token](../concepts/token.md)，产生费用；  
  - 记忆体内容占用的 [Token](../concepts/token.md) **暂不计费**，但会挤占上下文空间；  
  - 插件调用（如文生图）按模型调用计费，第三方 API 费用由服务商单独收取。
- **插件超时**：自定义插件硬性超时为 5 秒，超时即中断调用并返回错误，无法配置延长。
- **模板兼容性**：预置 Prompt 模板不可编辑，仅支持复制为自定义模板后修改；自定义模板卡片中显示的“模板 ID”为唯一标识，用于 API 调用，不可重复使用。
- **调试局限**：控制台“模型调试”界面仅支持单次 Prompt 测试，不支持批量评测或多轮状态跟踪；复杂逻辑验证需依赖 API + SDK 自动化测试。

## 来源文档

- [Flow Agent（旧版）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent.md)
- [自定义Prompt模板](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-custom-template.md)
- [智能体应用（Agent 1.0）](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/single-agent-application.md)
- [Prompt模板概述](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-template.md)
- [基于大模型输入输出样例的Prompt自动优化](../../raw/application-user-guide/agent-legacy/legacy-flow-agent/prompt-feedback-optimization.md)


