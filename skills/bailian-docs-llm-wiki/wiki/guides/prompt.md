# prompt

百炼平台的 Prompt 能力围绕「提示词管理」组织，提供 Prompt 模板（预置 / 自定义）、Prompt 自动优化和基于样例的少样本引导三类工具，用于把固定指令结构与动态业务变量分离，实现提示词的复用、集中管理和效果调优。本文汇总各能力的适用场景、关键参数、控制台与 API 使用方式及限制。

> **注意**：[Prompt模板概述](../../raw/application-user-guide/prompt/prompt-template.md) 与 [自定义Prompt模板](../../raw/application-user-guide/prompt/prompt-custom-template.md) 均标注「仅适用于华北2（北京）地域」；其他 Prompt 相关文档未声明地域限制，跨地域调用前请先确认业务空间所在地域。

## 功能总览

| 能力 | 用途 | 入口 |
| --- | --- | --- |
| Prompt 模板 | 结构化、可复用的提示词，支持 `${var}` 变量占位 | 控制台 **工具 > 提示词管理**；OpenAPI `bailian/2023-12-29` |
| Prompt 工程框架 | ICIO / CRISPE / RASCEF 三种结构化输入模式 | 创建提示词时选择「基于Prompt工程创建」 |
| Prompt 自动优化 | 用大模型重写原始 Prompt | 提示词管理页筛选栏选择 **自动优化** |
| Prompt 样例库 | Few-shot 检索注入上下文（已停止维护） | 入口已下线，建议迁移至 Knowledge（原RAG）表格库 |

功能索引见 [Prompt](../../raw/application-user-guide/prompt.md)。

## Prompt 模板

### 工作流程

1. **创建模板**：控制台或 API 创建并保存，获得唯一 `promptTemplateId`。
2. **获取模板**：通过 API + 模板 ID 拉取模板内容与变量列表。
3. **生成 Prompt**：将业务数据填入 `${变量}`。
4. **调用模型**：把渲染后的 Prompt 发送给目标模型。

模板本身不绑定模型，渲染结果可用于任意文本/图片生成模型；控制台调试界面可选择如通义千问-Plus-Latest 等模型验证效果。

### 模板类型对比

| 维度 | 预置模板 | 自定义模板 |
| --- | --- | --- |
| 来源 | 平台提供，覆盖营销文案、摘要抽取、文案润色/改写、商品评论等通用场景 | 用户通过控制台或 API 创建 |
| 修改 | 不支持直接修改，可「复制到自定义模板」后编辑 | 可编辑、复制、删除 |
| 适用 | 通用场景、缺乏 Prompt 设计经验 | 复杂业务（金融风控、医疗咨询）、严格输出格式（JSON、列表） |

预置模板主要通过 `ListPromptTemplates`（`type=System`）获取完整列表及变量。

> **注意**：[Prompt模板概述](../../raw/application-user-guide/prompt/prompt-template.md) 说明控制台的提示词管理页「主要展示自定义模板，预置模板的卡片视图可能因控制台版本而异」。若控制台看不到预置模板卡片，请以 API 返回结果为准。

### 自定义模板的两种基础类型

- **文本生成**：文本创作、知识问答、代码生成、对话交互。支持两种输入模式：
  - *自定义创建*：已有 Prompt 直接模板化，可点击 **优化** 触发自动优化。
  - *基于Prompt工程创建*：按框架字段填写后组合成完整 Prompt。
- **图片生成**：分别填写**正向 Prompt**（画面应包含的内容）与**负向 Prompt**（应排除的内容）。

详见 [自定义Prompt模板](../../raw/application-user-guide/prompt/prompt-custom-template.md)。

### Prompt 工程框架

| 框架 | 字段 | 适用场景 |
| --- | --- | --- |
| **ICIO** | Instruction / Context / Input Data / Output Indicator | 简单明确的任务：数据分析、内容生成、文本摘要 |
| **CRISPE** | Capacity and Role / Insight / Statement / Personality / Experiment | 需要角色扮演的交互：智能客服、创意写作、面试模拟 |
| **RASCEF** | Role / Action / Script / Content / Example / Format | 多步骤复杂流程：项目规划、战略分析、流程设计 |

每个字段上限 2000 字符，带 `*` 的为必填项。填写后可点击 **优化Prompt** 添加期望样例（用户输入 + 模型输出）进行样例驱动优化，或直接 **复制完整prompt**。

## 关键参数与限制

| 项 | 取值 |
| --- | --- |
| 模板名称长度 | ≤ 20 字符 |
| 工程框架单字段长度 | ≤ 2000 字符 |
| 智能体应用提示词输入框 | ≤ 6144 字符 |
| 自动优化原始 Prompt 输入 | ≤ 10000 字符 |
| 变量语法 | `${变量名}`，如 `${platform}`、`${topic}`、`${num1}` |
| 样例库单库容量 | ≤ 300 条样例（历史限制） |
| 单应用关联样例库数 | ≤ 5 个，多路召回 |
| 召回片段数 | 默认 5，最大 10 |
| 样例批量导入 | Excel < 20MB，单次 ≤ 100 条 |

## 使用方式

### 控制台

- 进入 **工具 > 提示词管理**，点击 **创建提示词** 新建模板；模板卡片支持 **编辑**、**复制**、**查看详情**、**更多（···）**。
- **更多 > 创建应用**：模板内容自动填充到智能体应用的提示词编辑框，变量以 `${name}` 形式保留，随后选择模型并执行调试。
- **更多 > 复制模板**：生成「原名称_副本_时间戳」的自定义模板。

### API

调用前先获取业务空间 ID（Workspace ID）与 AccessKey。核心接口：

| 接口 | 作用 |
| --- | --- |
| `CreatePromptTemplate` | 创建自定义模板 |
| `ListPromptTemplates` | 列出模板，`type=System` 获取预置模板 |
| `GetPromptTemplate` | 按 `workspaceId` + `promptTemplateId` 获取模板内容与变量 |

`GetPromptTemplate` 响应示例（节选）：

```json
{
  "variables": ["platform", "topic", "num1", "num2"],
  "promptTemplateId": "cfec40c311f14f3e976403059d8f0116",
  "requestId": "8C616xxx",
  "name": "营销文案生成",
  "content": "你是一名在${platform}平台具有丰富经验的专业爆款营销文案策划人……"
}
```

拿到 `content` 与 `variables` 后，在业务代码中做变量替换即可。可在 OpenAPI 调试页填入参数后点击 **发起调用** 在线验证，或切换 **SDK示例**（推荐 V2.0）在线运行 / 下载完整工程。

**为什么不直接在代码里拼字符串？** 使用接口管理可实现逻辑与内容分离（控制台改 Prompt 无需重新部署）、集中管理与团队协作、跨服务的 Prompt 版本一致性。

## Prompt 自动优化

由大模型对原始 Prompt 进行分析重写，策略包括结构重组、角色扮演引导、指令具体化/步骤化、输出格式与内容边界注入。

使用步骤：**工具 > 提示词管理** → 筛选栏选择 **自动优化** → 粘贴原始 Prompt（≤ 10000 字符）→ 点击 **优化** → 对结果 **复制** 或 **保存为模板**。

- **计费**：自动优化功能本身不计费。
- **数据安全**：提交用于优化的数据不会被存储或用于模型训练。
- **失败排查**：输入超出模型 Token 限制、触发安全/内容审核策略、网络或服务临时不可用。
- 优化结果仅供参考，需人工校验后再上线。

详见 [Prompt自动优化](../../raw/application-user-guide/prompt/optimize-prompt.md)。

## Prompt 样例库（已停止维护）

样例库基于 Few-shot learning：从高质量问答对中检索相关样例注入上下文，使模型遵循既定的解释结构与风格，适用于智能客服、领域知识问答、格式化内容生成。

> **注意**：根据 [使用Prompt样例库优化模型输出](../../raw/application-user-guide/prompt/prompt-sample-optimization.md)，该功能**已不再维护，控制台入口已下线**——原样例库地址跳转到提示词管理页，左侧导航不再有样例库菜单。既有数据仍可在提示词管理的反馈优化中通过 **从样例库选择** 使用。新项目请直接使用 Knowledge（原RAG）表格库。

历史用法要点（供存量应用参考）：

- 在智能体应用（Agent 1.0）配置中打开 **样例库** 开关并关联同业务空间的样例库，最多 5 个，采用多路召回，由排序模型选出最相关的 K 条注入输入 Token；不支持手动设置检索顺序。
- 调试时点击 **prompt样例检索** 查看检索输入输出；API 调用时设置 `has_thoughts=true`，从响应的 `thoughts` 字段读取检索过程。
- 被应用引用的样例库需先解除引用才能删除。
- 样例库本身不收存储/管理费，但召回样例会显著增加输入 Token：`总输入 Token ≈ 用户查询 Token + 召回样例总 Token + 系统指令 Token`。

### 迁移到 Knowledge（原RAG）表格库

[Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/application-user-guide/prompt/prompt-sample-optimization/migrate-sample-library-prompt-to-rag-table-library.md) 给出四步流程：导出数据 → 创建「数据查询」类型知识库并导入 → 更新智能体配置 → 测试并发布。

关键配置建议：

- 索引设置中**关闭 `answer` 字段的「参与检索」**，以贴近旧版仅按问题列匹配的行为。
- 默认配置：多轮对话改写开启、向量模型「官方向量v4(新版)」、排序模型「官方排序」、相似度阈值 `0.20`、最大召回数量 `5`。
- 应用侧关闭 **样例库** 开关并移除提示词中的样例库变量，再在 **知识 > 表格** 中添加新库。
- 对响应时长敏感时，可取消多轮对话改写、关闭重排策略，并将拼装策略改为「按召回数量」，调整召回片段数与最大拼装长度（token）。

> **注意**：迁移文档的「步骤 1：导出样例库数据」与样例库下线状态存在冲突——控制台已无导出入口，该步骤无法自助完成，需**先联系阿里云获取样例库数据**后再执行导入。

> **注意**：计费口径不同。样例库本身免费（仅增加模型 Token 消耗），而 Knowledge 表格库为**按量后付费**，包含知识库规格费用（标准版/旗舰版按运行时长）与向量、排序模型的 Token 调用费用。迁移前应重新评估成本。

迁移收益：表格库无 300 条容量上限，且支持配置检索召回策略。

## 注意事项汇总

- 模板变量替换由调用方完成，`GetPromptTemplate` 只返回模板原文与变量名列表，不做渲染。
- 控制台「查看详情」中的代码片段为核心示例，不能直接运行，完整示例请取 OpenAPI 调试页的 SDK 示例。
- 预置模板不可编辑，需先复制为自定义模板；删除自定义模板不可恢复，建议先复制备份。
- 提示词输入框 6144 字符上限是应用侧约束，与自动优化的 10000 字符输入上限不是同一限制，长 Prompt 优化后可能仍需裁剪才能填入应用。
- 调用失败的报错处理参见平台错误码文档。

## 来源文档

- [Prompt](../../raw/application-user-guide/prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt)
- [Prompt模板概述](../../raw/application-user-guide/prompt/prompt-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-template)
- [自定义Prompt模板](../../raw/application-user-guide/prompt/prompt-custom-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-custom-template)
- [使用Prompt样例库优化模型输出](../../raw/application-user-guide/prompt/prompt-sample-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-sample-optimization)
- [Prompt自动优化](../../raw/application-user-guide/prompt/optimize-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/optimize-prompt)
- [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/application-user-guide/prompt/prompt-sample-optimization/migrate-sample-library-prompt-to-rag-table-library.md) · [官网](https://help.aliyun.com/zh/model-studio/migrate-sample-library-prompt-to-rag-table-library)


