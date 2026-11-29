# prompt

Prompt 是百炼平台中用于引导大语言模型生成预期输出的核心指令载体。通过结构化设计（如模板、样例库、自动优化等机制），开发者可实现 Prompt 的复用、协作、版本管理和效果调优，显著提升应用开发效率与输出稳定性。所有功能均需在华北2（北京）地域使用。

## 支持的模型/功能

- **Prompt 模板**：支持预置模板（如营销文案生成、摘要抽取）和自定义模板（文本生成、图片生成），统一通过[提示词管理](https://bailian.console.aliyun.com/flow-agent/prompt-manage)页面管理。预置模板已由阿里云优化，适用于通用场景；自定义模板支持基于 ICIO / CRISPE / RASCEF 等 Prompt 工程框架创建，详见 [自定义Prompt模板](raw/application-user-guide/prompt/prompt-custom-template.md)。  
- **Prompt 样例库（已下线）**：该功能已停止维护，控制台入口不可见，原样例库数据仅可通过提示词管理的“反馈优化”中“从样例库选择”有限复用。> **注意**：文档 2 中描述的样例库创建与关联流程已失效，实际不可操作；推荐迁移至 Knowledge（原RAG）表格库，参见 [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](raw/application-user-guide/prompt/prompt-sample-optimization/migrate-sample-library-prompt-to-rag-table-library.md)。  
- **Prompt 自动优化**：提供一键式 Prompt 重写能力，支持结构重组、角色注入、指令增强等策略，不计费且数据不用于训练，详见 [Prompt自动优化](raw/application-user-guide/prompt/optimize-prompt.md)。

## 关键参数

- `promptTemplateId`：模板唯一标识符，用于 API 调用（如 `GetPromptTemplate`）。
- `workspaceId`：业务空间 ID，必需参数，获取方式见[获取APP ID 和 Workspace ID](https://help.aliyun.com/zh/model-studio/obtain-the-app-id-and-workspace-id)。
- `variables`：模板变量列表（如 `["platform", "topic"]`），需在渲染时传入具体值。
- `has_thoughts=true`：API 请求中启用该参数可返回 `thoughts` 字段，用于调试样例检索或知识召回过程（[使用Prompt样例库优化模型输出](raw/application-user-guide/prompt/prompt-sample-optimization.md) 和 [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](raw/application-user-guide/prompt/prompt-sample-optimization/migrate-sample-library-prompt-to-rag-table-library.md) 均适用）。
- 召回片段数：原样例库默认为 5（最多 10）；Knowledge 表格库可在应用配置中调整“召回片段数”和“最大拼装长度(token)”。

## 使用方式

- **控制台**：  
  - 模板：进入[提示词管理](https://bailian.console.aliyun.com/flow-agent/prompt-manage)，点击“创建提示词”，选择输入模式（自定义创建 / 基于Prompt工程创建）或从预置模板卡片点击“复制到自定义模板”。  
  - 自动优化：在提示词管理页筛选“自动优化”，粘贴原始 Prompt 后点击“优化”，结果可直接复制或“保存为模板”。  
- **API**：  
  - 创建模板：调用 `CreatePromptTemplate`；  
  - 获取模板：调用 `GetPromptTemplate`（需 `workspaceId` + `promptTemplateId`）；  
  - 渲染模板：将变量值代入模板内容（如 `${topic}` → `"智能蓝牙耳机"`），生成最终 Prompt 后发送至目标模型。  
- **SDK**：各语言 SDK 示例可在 `GetPromptTemplate` 接口文档的“SDK示例”页签中获取，自动填充 `workspaceId` 和 `promptTemplateId`。

## 限制和注意事项

- **地域限制**：所有 Prompt 相关功能（模板、自动优化）仅支持华北2（北京）地域，[Prompt模板概述](../../raw/application-user-guide/prompt/prompt-template.md) 和 [自定义Prompt模板](../../raw/application-user-guide/prompt/prompt-custom-template.md) 均明确标注此要求。  
- **字符与容量限制**：  
  - 模板内容最大支持 6144 字符（控制台编辑框右下角实时计数）；  
  - 自动优化输入上限为 10000 字符；  
  - 原样例库单库上限 300 条样例，单应用最多关联 5 个样例库（但该功能已停用）。  
- **安全与合规**：自动优化过程中提交的 Prompt 数据不会被存储或用于模型训练，[Prompt自动优化](../../raw/application-user-guide/prompt/optimize-prompt.md) 明确承诺数据隐私保障。  
- **迁移提醒**：Prompt 样例库功能已下线，历史数据需联系阿里云获取后迁移至 Knowledge（原RAG）表格库，后者无数量上限且支持灵活检索配置，详见 [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/application-user-guide/prompt/prompt-sample-optimization/migrate-sample-library-prompt-to-rag-table-library.md)。

## 来源文档

- [Prompt模板概述](../../raw/application-user-guide/prompt/prompt-template.md)
- [使用Prompt样例库优化模型输出](../../raw/application-user-guide/prompt/prompt-sample-optimization.md)
- [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/application-user-guide/prompt/prompt-sample-optimization/migrate-sample-library-prompt-to-rag-table-library.md)
- [自定义Prompt模板](../../raw/application-user-guide/prompt/prompt-custom-template.md)
- [Prompt自动优化](../../raw/application-user-guide/prompt/optimize-prompt.md)


