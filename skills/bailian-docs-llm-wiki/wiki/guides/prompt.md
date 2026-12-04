# prompt

百炼平台的 Prompt 能力围绕「提示词管理」展开，提供预置/自定义 Prompt 模板、Prompt 自动优化以及基于少样本学习的样例增强，帮助开发者把固定结构与动态变量分离，实现提示词的复用、版本管理与效果调优。本文汇总各能力的适用场景、关键参数、控制台与 API 使用方式及限制。

> **注意**：[自定义Prompt模板](../../raw/application-user-guide/prompt/prompt-custom-template.md) 与 [Prompt模板概述](../../raw/application-user-guide/prompt/prompt-template.md) 均标注「仅适用于华北2（北京）地域」，其他地域暂不可用；而 Prompt 自动优化文档未声明地域限制，跨地域使用前请以控制台实际入口为准。

## 功能总览

| 能力 | 用途 | 入口 / 接口 |
| --- | --- | --- |
| 预置 Prompt 模板 | 平台提供的通用场景模板（营销文案、摘要抽取、文案润色等），已优化、不可修改 | `ListPromptTemplates`（`type=System`）、`GetPromptTemplate` |
| 自定义 Prompt 模板 | 文本生成 / 图片生成模板，支持结构化框架与变量 | 控制台「工具 > 提示词管理」、`CreatePromptTemplate` |
| Prompt 自动优化 | 用大模型重写原始 Prompt，改善结构与指令清晰度 | 提示词管理页筛选「自动优化」分类 |
| Prompt 样例库（Few-shot） | 检索高质量问答对注入上下文，约束输出风格与格式 | **已停止维护**，建议迁移至 Knowledge（原 RAG）表格库 |

## Prompt 模板

### 工作流程

1. **创建模板**：控制台或 API 创建并保存，获取唯一模板 ID。
2. **获取模板**：通过 `GetPromptTemplate` + 模板 ID 拉取内容。
3. **生成 Prompt**：将业务数据填入 `${variable}` 形式的变量。
4. **调用模型**：把拼装好的 Prompt 发送给目标模型。

相比在代码中硬编码字符串拼接，走接口管理的收益是逻辑与内容分离（改 Prompt 无需重新部署）、集中协作与版本一致性。详见 [Prompt模板概述](../../raw/application-user-guide/prompt/prompt-template.md)。

### 预置 vs 自定义

- **预置模板**：由平台提供，效果稳定，不支持修改；可「复制模板 / 复制到自定义模板」生成副本（命名为 `原名称_副本_时间戳`）后再编辑。主要通过 API 查看列表，控制台卡片视图随版本而异。
- **自定义模板**：支持编辑、复制、删除，可通过「更多（···）> 创建应用」把模板内容直接填充到智能体应用的提示词编辑框。

### 创建自定义模板的三种输入模式

参见 [自定义Prompt模板](../../raw/application-user-guide/prompt/prompt-custom-template.md)：

- **自定义创建**：已有现成 Prompt，粘贴后可一键「优化」。
- **基于 Prompt 工程创建**：按内置框架填写结构化字段，再「优化 Prompt」或「复制完整 prompt」。
- **图片生成**：分别填写正向 Prompt（应包含的内容）与负向 Prompt（应排除的内容）。

内置 Prompt 工程框架选型：

| 框架 | 字段 | 适用场景 |
| --- | --- | --- |
| ICIO | Instruction / Context / Input Data / Output Indicator | 简单明确的任务执行：数据分析、内容生成、文本摘要 |
| CRISPE | Capacity and Role / Insight / Statement / Personality / Experiment | 需要角色扮演的交互：智能客服、创意写作、面试模拟 |
| RASCEF | Role / Action / Script / Content / Example / Format | 多步骤复杂业务流程：项目规划、战略分析、流程设计 |

### API 使用要点

```json
{
  "variables": ["platform", "topic", "num1", "num2"],
  "promptTemplateId": "cfec40c311f14f3e976403059d8f0116",
  "requestId": "8C616xxx",
  "name": "营销文案生成",
  "content": "你是一名在${platform}平台具有丰富经验的专业爆款营销文案策划人……"
}
```

- 必填参数：`workspaceId`（业务空间 ID）、`promptTemplateId`（模板卡片上可复制）。
- 相关接口：`CreatePromptTemplate`（创建）、`ListPromptTemplates`（列表，`type=System` 取预置）、`GetPromptTemplate`（获取内容与变量列表）。
- SDK 推荐使用 V2.0 代系，需配置 `accessKeyId` / `accessKeySecret`；OpenAPI 调试页的「SDK 示例」可在线运行或下载完整工程。
- 调用失败请对照平台错误码文档排查。

## Prompt 自动优化

[Prompt自动优化](../../raw/application-user-guide/prompt/optimize-prompt.md) 本质是用一个大模型重构用户提交的 Prompt，策略包括结构重组、角色扮演引导、指令具体化/步骤化、输出格式与安全边界注入。

使用步骤：提示词管理页 → 筛选「自动优化」→ 粘贴原始 Prompt → 点击「优化」→ 对结果「复制」或「保存为模板」。

注意事项：

- 优化结果仅供参考，需人工验证后再上线。
- 提交的数据不会被存储或用于模型训练；该功能本身不计费。
- 常见失败原因：输入超出模型 Token 限制、触发内容安全审核、网络或服务临时不可用。

## 样例增强（Few-shot）与迁移

> **注意**：[使用Prompt样例库优化模型输出](../../raw/application-user-guide/prompt/prompt-sample-optimization.md) 中的样例库功能**已不再维护，控制台入口已下线**——原地址跳转到提示词管理页，左侧导航不再有样例库菜单。文中「创建样例库」「批量导入」等步骤仅为历史操作记录，请勿据此实施。既有数据仍可在提示词管理的反馈优化中通过「从样例库选择」使用。

> **注意**：[Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/application-user-guide/prompt/prompt-sample-optimization/migrate-sample-library-prompt-to-rag-table-library.md) 的「步骤 1：导出样例库数据」依赖已下线的控制台入口，实际无法自助完成，需先联系阿里云获取样例库数据后再执行后续导入。

迁移路径（四步）：

1. 获取样例库数据（联系阿里云导出）。
2. 创建**数据查询**类型的知识库，上传数据表（如命名 `知识内容表`）；索引设置中**关闭 `answer` 字段的「参与检索」**，以贴近旧版仅按问题列匹配的行为。
3. 在智能体应用中关闭「样例库」开关、移除提示词中的样例库变量，改为在「知识 > 表格」中添加新建的表格库。
4. 调试验证后**发布**应用。

迁移后的默认检索配置：多轮对话改写开启、向量模型「官方向量 v4（新版）」、排序模型「官方排序」、相似度阈值 `0.20`、最大召回数量 `5`。对响应时延敏感时可关闭多轮对话改写与重排策略，并将拼装策略设为「按召回数量」，调整召回片段数与最大拼装长度（token）。

调试检索过程：调用应用 API 时设置 `has_thoughts=true`，响应的 `thoughts` 字段会返回检索详情（控制台侧对应「prompt 样例检索」面板）。

## 关键参数与限制

| 项 | 限制 / 默认值 | 出处 |
| --- | --- | --- |
| 模板名称 | 最多 20 字符 | 自定义模板创建 |
| Prompt 工程框架单字段 | 0/2000 字符，带 `*` 为必填 | 自定义模板创建 |
| 自动优化原始 Prompt | 最多 10000 字符 | Prompt 自动优化 |
| 智能体应用提示词输入框 | 最多 6144 字符 | 模板填充到应用后 |
| 单个样例库容量 | 最多 300 条样例（历史限制） | 样例库 |
| 应用关联样例库数 | 最多 5 个，多路召回，不支持手动设置检索顺序 | 样例库 |
| 召回片段数 | 默认 5，最多 10 | 样例库 / 表格库 |
| 批量导入 | Excel < 20MB，单次最多 100 条 | 样例库 |
| 表格库容量 | 无数量上限，可配置召回策略 | 迁移文档 |

> **注意**：字符上限在不同环节不一致（框架字段 2000、自动优化输入 10000、应用提示词框 6144）。长 Prompt 经自动优化后可能超出应用输入框上限，落地前需自行裁剪或拆分。

## 计费

- **Prompt 模板与自动优化**：功能本身不收费，实际成本来自后续模型调用的 Token。
- **样例库（历史）**：不收存储/管理费，但召回样例会注入上下文，增加输入 Token。估算：`总输入 Token ≈ 用户查询 Token + 召回样例总 Token + 系统指令 Token`。
- **Knowledge（原 RAG）表格库**：按量付费（后付费），按小时统计，包含**规格费用**（标准版/旗舰版运行时长，变更配置按时间点分段计费）与**向量、排序模型调用费用**（按输入 Token 计费）。迁移后需关注这部分新增成本，账户欠费会导致服务中断。

## 实践建议

- 通用场景优先复用预置模板；有严格输出格式（JSON、列表）或行业专属需求时再自建模板并迭代。
- 变量命名保持语义化（如 `${platform}`、`${topic}`），便于跨服务复用同一模板版本。
- 新项目不要再基于样例库设计架构，直接使用数据查询类知识库承载 Few-shot 问答对。
- 正在被应用引用的样例库无法直接删除，需先在应用配置中解除引用。

## 来源文档

- [自定义Prompt模板](../../raw/application-user-guide/prompt/prompt-custom-template.md)
- [使用Prompt样例库优化模型输出](../../raw/application-user-guide/prompt/prompt-sample-optimization.md)
- [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/application-user-guide/prompt/prompt-sample-optimization/migrate-sample-library-prompt-to-rag-table-library.md)
- [Prompt自动优化](../../raw/application-user-guide/prompt/optimize-prompt.md)
- [Prompt模板概述](../../raw/application-user-guide/prompt/prompt-template.md)


