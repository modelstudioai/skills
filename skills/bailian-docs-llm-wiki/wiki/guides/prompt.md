# prompt

百炼平台的 Prompt 能力围绕「提示词管理」组织，包含 Prompt 模板（预置 / 自定义）、Prompt 自动优化，以及已下线的 Prompt 样例库。其核心思路是把 Prompt 的固定结构与动态变量分离，通过控制台或 API 统一创建、存储、优化和调用，避免在业务代码中硬编码提示词。本文汇总各能力的适用场景、关键参数、调用方式与限制。

## 功能构成

| 能力 | 说明 | 入口 / 接口 | 状态 |
| --- | --- | --- | --- |
| 预置 Prompt 模板 | 平台提供、已优化的通用场景模板（营销文案、摘要抽取、文案润色等），**不支持直接修改**，可复制为自定义模板 | `ListPromptTemplates`（`type=System`） | 可用 |
| 自定义 Prompt 模板 | 用户创建，分**文本生成**与**图片生成**两类，支持编辑、复制、删除 | 控制台「工具 > 提示词管理」/ `CreatePromptTemplate` | 可用 |
| Prompt 自动优化 | 用大模型重写原始 Prompt（结构重组、角色引导、指令增强、边界注入） | 提示词管理 > 筛选「自动优化」 | 可用，不计费 |
| Prompt 样例库 | Few-shot 检索，将高质量问答对注入上下文 | 原控制台入口 | **已停止维护、入口下线** |
| Knowledge（原 RAG）表格库 | 样例库的替代方案，容量无上限、支持检索召回策略 | 知识库 > 数据查询类型 | 推荐 |

功能索引见 [Prompt](../../raw/application-user-guide/prompt.md)，模板体系详见 [Prompt模板概述](../../raw/application-user-guide/prompt/prompt-template.md)。

模板本身与具体模型解耦：生成最终 Prompt 后再发送给目标模型（控制台调试时可选择如通义千问-Plus-La[test 1](test-1.md)28K 等模型）。图片生成模板则通过正向 / 负向 Prompt 控制画面内容与排除元素。

## 关键参数

### 长度与容量限制

| 项 | 限制 |
| --- | --- |
| 模板名称 | 最多 20 个字符 |
| Prompt 工程框架单个输入项 | 0/2000 字符，带 `*` 为必填 |
| 智能体应用提示词编辑框 | 最多 6144 个字符 |
| 自动优化「原始 prompt」输入 | 最多 10000 字符 |
| 样例库单库样例数 | 300 条 |
| 单应用关联样例库数 | 5 个（多路召回） |
| 召回片段数 | 默认 5，最多 10 |
| 样例批量导入 | Excel < 20MB，单次最多 100 条 |

> **注意**：上述字符上限分属不同入口（模板框架字段 2000、应用提示词框 6144、自动优化输入 10000），并非同一限制。自动优化产出的长 Prompt 保存为模板后，填入智能体应用时仍受 6144 字符约束，需自行裁剪。

### API 参数

- `workspaceId`：业务空间 ID。
- `promptTemplateId`：模板 ID，可在模板卡片上复制。
- `type=System`：`ListPromptTemplates` 中用于筛选预置模板。
- `has_thoughts=true`：应用调用时开启，响应 `thoughts` 字段返回样例 / 知识检索过程，用于调试验证。

`GetPromptTemplate` 返回示例（关键字段）：

```json
{
  "promptTemplateId": "cfec40c311f14f3e976403059d8f0116",
  "name": "营销文案生成",
  "variables": ["platform", "topic", "num1", "num2"],
  "content": "你是一名在${platform}平台具有丰富经验的专业爆款营销文案策划人，现在请以\"${topic}\"为核心主题……"
}
```

变量以 `${变量名}` 形式内嵌于 `content`，由业务侧填充后生成最终 Prompt。

## 使用方式

### 模板工作流

1. **创建**：控制台或 `CreatePromptTemplate` 创建并保存，获得模板 ID。
2. **获取**：通过 `GetPromptTemplate` + `workspaceId` + `promptTemplateId` 拉取模板内容与变量列表。
3. **生成**：将业务数据填入 `${...}` 变量。
4. **调用**：把生成的 Prompt 发送给目标模型。

相比在代码中拼接字符串，接口化管理可实现逻辑与内容分离（控制台改 Prompt 无需重新部署）、集中协作与版本一致性。

### 控制台创建自定义模板

进入「工具 > 提示词管理 > 创建提示词」，填写模板名称、选择基础信息（文本生成 / 图片生成）：

- **文本生成 - 自定义创建**：直接粘贴已有 Prompt，可点击「优化」后保存。
- **文本生成 - 基于 Prompt 工程创建**：选择框架并填写结构化字段，可添加「期望样例」（用户输入 + 模型输出）后执行样例优化，或直接「复制完整 prompt」。
- **图片生成**：分别填写正向 Prompt（应包含的内容）与负向 Prompt（应排除的内容）。

框架选型参见 [自定义Prompt模板](../../raw/application-user-guide/prompt/prompt-custom-template.md)：

| 框架 | 字段 | 适用场景 |
| --- | --- | --- |
| ICIO | Instruction / Context / Input Data / Output Indicator | 简单明确的任务：数据分析、内容生成、摘要 |
| CRISPE | Capacity and Role / Insight / Statement / Personality / Experiment | 需角色扮演的交互：客服、创意写作、面试模拟 |
| RASCEF | Role / Action / Script / Content / Example / Format | 多步骤复杂流程：项目规划、战略分析、流程设计 |

预置模板可通过卡片「···」> **复制模板**（或详情抽屉的**复制到自定义模板**）生成「原名称_副本_时间戳」的自定义模板后再修改；「···」> **创建应用**会把模板内容自动填充到智能体应用的提示词框。

> **注意**：预置模板标注为「不支持修改」，但可复制为自定义模板后编辑；同时控制台是否以卡片形式展示预置模板会随版本变化，稳定的获取方式始终是 `ListPromptTemplates`（`type=System`）。控制台详情抽屉中的代码片段仅为核心示例，不能直接运行，完整示例见 OpenAPI 门户 `GetPromptTemplate` 的 SDK 示例（推荐 V2.0）。

### 自动优化

提示词管理页筛选「自动优化」→ 输入原始 Prompt（≤10000 字符）→ 点击「优化」→ 对结果「复制」或「保存为模板」。优化由大模型生成，结果仅供参考，需人工校验。失败常见原因：输入超出模型 Token 限制、触发内容安全审核、网络或服务临时不可用。详见 [Prompt自动优化](../../raw/application-user-guide/prompt/optimize-prompt.md)。

### 样例库迁移到 Knowledge 表格库

迁移四步：导出数据 → 创建「数据查询」类型知识库并上传数据表 → 更新智能体配置 → 调试并发布。要点：

- 索引设置中**关闭 `answer` 字段的「参与检索」**，可最接近旧样例库「仅按问题列匹配」的行为。
- 默认配置：多轮对话改写开启、向量模型「官方向量v4(新版)」、排序模型「官方排序」、相似度阈值 `0.20`、最大召回数量 `5`。
- 应用侧需**关闭样例库开关并移除提示词中的样例库变量**，再在「知识 > 表格」中添加新知识库。
- 对时延敏感时可关闭多轮对话改写与重排策略，并调整拼装策略（按召回数量、召回片段数、最大拼装长度 token）。

完整步骤见 [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/application-user-guide/prompt/prompt-sample-optimization/migrate-sample-library-prompt-to-rag-table-library.md)。

## 限制和注意事项

### 地域

Prompt 模板相关文档明确**仅适用于华北2（北京）地域**，调用 API 时需注意 `RegionId=cn-beijing`。

### 样例库已下线

> **注意**：[使用Prompt样例库优化模型输出](../../raw/application-user-guide/prompt/prompt-sample-optimization.md) 中的创建、导入、应用关联等控制台步骤均为历史操作，入口已下线（原地址跳转到提示词管理页，左侧导航不再有样例库菜单）。既有数据仍可在提示词管理的「反馈优化」中通过**从样例库选择**使用。

> **注意**：迁移文档「步骤 1：导出样例库数据」与样例库下线状态存在冲突——控制台已无法执行**导出数据**，需先联系阿里云获取样例库数据，再执行后续导入步骤。

### 计费

- Prompt 自动优化：**不计费**；提交的数据不会被存储或用于模型训练。
- Prompt 样例库：本身不收存储 / 管理费用，但召回样例会注入上下文，增加输入 Token。估算：`总输入 Token ≈ 用户查询 Token + 召回样例总 Token + 系统指令 Token`。
- Knowledge 表格库：**按量付费（后付费）**，按小时统计规格费用（标准版 / 旗舰版，变更配置分段计费）与向量、排序模型的 Token 调用费用。

> **注意**：从「免费」的样例库迁移到表格库会引入知识库规格费用与 embedding/rerank 调用费用，迁移前应重新评估成本，而不仅是 Token 增量。

### 其他

- 样例库不支持手动设置检索顺序；被应用引用的样例库需先解除引用才能删除。
- 单库超过 300 条样例时建议按业务主题拆库（如「产品功能库」「售后策略库」），以平衡检索延迟与召回准确率；表格库则无此数量上限。
- 接口调用失败时按平台错误码文档排查。

## 来源文档

- [Prompt](../../raw/application-user-guide/prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt)
- [Prompt模板概述](../../raw/application-user-guide/prompt/prompt-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-template)
- [自定义Prompt模板](../../raw/application-user-guide/prompt/prompt-custom-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-custom-template)
- [使用Prompt样例库优化模型输出](../../raw/application-user-guide/prompt/prompt-sample-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-sample-optimization)
- [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/application-user-guide/prompt/prompt-sample-optimization/migrate-sample-library-prompt-to-rag-table-library.md) · [官网](https://help.aliyun.com/zh/model-studio/migrate-sample-library-prompt-to-rag-table-library)
- [Prompt自动优化](../../raw/application-user-guide/prompt/optimize-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/optimize-prompt)


