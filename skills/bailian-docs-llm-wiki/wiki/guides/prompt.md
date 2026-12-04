# prompt

百炼平台的 Prompt 功能围绕提示词的创建、管理和优化展开，主要包括 Prompt 模板（预置与自定义）、Prompt 自动优化两大核心能力。开发者可通过控制台或 API 对提示词进行结构化管理和复用，将固定结构与动态变量分离，提升大模型应用的输出质量和一致性。原有的 Prompt 样例库功能已停止维护，推荐迁移至 Knowledge（原 RAG）表格库。

## 功能概览

| 功能 | 说明 | 状态 |
|------|------|------|
| **Prompt 模板** | 将 Prompt 的固定结构与动态变量分离，支持预置模板和自定义模板，通过 API 获取并填充变量生成最终 Prompt | 可用 |
| **Prompt 自动优化** | 利用大模型对原始 Prompt 进行结构重组、角色引导、指令增强等重写优化 | 可用（免费） |
| **Prompt 样例库** | 基于 Few-shot learning，从预定义问答对中检索样例注入上下文 | **已停止维护** |

> **注意**：Prompt 样例库的控制台入口已下线，原地址会跳转到提示词管理页面。既有数据仍可在提示词管理的反馈优化中通过"从样例库选择"使用，但无法新建或导出。详见 [使用Prompt样例库优化模型输出](../../raw/application-user-guide/prompt/prompt-sample-optimization.md)。

## Prompt 模板

### 地域限制

Prompt 模板功能**仅适用于华北2（北京）地域**。

### 模板类型

- **预置模板**：由平台提供，覆盖营销文案、摘要抽取、文案润色等通用场景，效果经过优化，不支持修改（可复制为自定义模板后编辑）。通过 `ListPromptTemplates` 接口（`type=System`）获取列表。
- **自定义模板**：用户通过控制台或 API 创建，支持文本生成和图片生成两种类型，可自由编辑和删除。

### 创建自定义模板

支持两种输入模式：

1. **自定义创建**：直接输入 Prompt 内容，适合已有现成 Prompt 的场景。
2. **基于 Prompt 工程框架创建**：选择内置框架进行结构化设计，每个字段最多 2000 字符。

内置 Prompt 工程框架：

| 框架 | 适用场景 | 核心要素 |
|------|----------|----------|
| **ICIO** | 简单明确的任务（数据分析、内容生成） | Instruction / Context / Input Data / Output Indicator |
| **CRISPE** | 需要角色扮演的交互（客服、创意写作） | Capacity & Role / Insight / Statement / Personality / Experiment |
| **RASCEF** | 多步骤复杂业务流程（项目规划、战略分析） | Role / Action / Script / Content / Example / Format |

图片生成模板支持分别定义**正向 Prompt**（应包含的内容）和**负向 Prompt**（应排除的内容）。

详细创建流程参见 [自定义Prompt模板](../../raw/application-user-guide/prompt/prompt-custom-template.md)。

### 关键参数与限制

| 参数 | 限制 |
|------|------|
| 模板名称 | 最多 20 个字符 |
| 模板内容（应用提示词框） | 最多 6144 个字符 |
| Prompt 工程框架单字段 | 最多 2000 字符 |
| 模板变量语法 | `${variableName}` |

### API 调用方式

核心工作流程：**创建模板 → 获取模板 → 填充变量 → 发送给模型**。

关键 API：

| 接口 | 用途 |
|------|------|
| `CreatePromptTemplate` | 创建自定义模板 |
| `GetPromptTemplate` | 根据 `workspaceId` + `promptTemplateId` 获取模板内容和变量列表 |
| `ListPromptTemplates` | 获取模板列表（`type=System` 为预置，其他为自定义） |

调用 `GetPromptTemplate` 返回示例：

```json
{
  "variables": ["platform", "topic", "num1", "num2"],
  "promptTemplateId": "cfec40c311f14f3e976403059d8f0116",
  "name": "营销文案生成",
  "content": "你是一名在${platform}平台具有丰富经验的专业爆款营销文案策划人..."
}
```

获取模板后，在代码中将业务数据填入 `${...}` 变量即可生成最终 Prompt。相比硬编码字符串拼接，使用 API 管理模板的优势在于：逻辑与内容分离、集中管理与协作、版本一致性保障。

完整模板管理说明参见 [Prompt模板概述](../../raw/application-user-guide/prompt/prompt-template.md)。

## Prompt 自动优化

通过大模型对原始 Prompt 进行分析和重写，优化策略包括结构重组、角色扮演引导、指令增强、安全与边界注入。

**使用方式**：控制台左侧导航 **工具 > 提示词管理**，筛选"自动优化"分类，输入原始 Prompt（最多 **10000 字符**），点击"优化"即可。优化结果可复制或保存为模板。

**计费**：免费，不收取费用。提交的数据不会被存储或用于模型训练。

**优化失败常见原因**：输入超出 Token 限制、触发内容审核策略、网络或服务临时不可用。

详见 [Prompt自动优化](../../raw/application-user-guide/prompt/optimize-prompt.md)。

## Prompt 样例库迁移

原 Prompt 样例库存在以下限制：单库最多 300 条样例、单应用最多关联 5 个库、单次最多召回 10 个片段、不支持自定义检索策略。Knowledge（原 RAG）表格库无数量上限且支持丰富的检索配置，是官方推荐的替代方案。

**迁移步骤**：

1. **导出数据**：由于控制台入口已下线，需联系阿里云获取样例库数据。
2. **创建表格库**：在知识库页面创建"数据查询"类型知识库，上传数据表。建议关闭 `answer` 字段的"参与检索"开关以匹配旧版仅基于问题列检索的行为。
3. **更新应用配置**：关闭样例库开关，添加新的表格类知识库，按需调整相似度阈值、召回数量等参数。
4. **测试发布**：调试验证后发布应用。

> **注意**：迁移文档中描述的"导出数据"操作已无法在控制台完成（入口已下线），需先联系阿里云获取数据。此外，迁移到表格库后会产生知识库规格费用和向量/排序模型调用费用，而原样例库本身不收取存储管理费用（仅增加 Token 消耗）。

API 调试时，将 `has_thoughts` 设为 `true` 可在响应的 `thoughts` 字段中查看检索过程详情。

## 来源文档

- [Prompt](../../raw/application-user-guide/prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt)
- [使用Prompt样例库优化模型输出](../../raw/application-user-guide/prompt/prompt-sample-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-sample-optimization)
- [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/application-user-guide/prompt/prompt-sample-optimization/migrate-sample-library-prompt-to-rag-table-library.md) · [官网](https://help.aliyun.com/zh/model-studio/migrate-sample-library-prompt-to-rag-table-library)
- [Prompt自动优化](../../raw/application-user-guide/prompt/optimize-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/optimize-prompt)
- [Prompt模板概述](../../raw/application-user-guide/prompt/prompt-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-template)
- [自定义Prompt模板](../../raw/application-user-guide/prompt/prompt-custom-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-custom-template)


