# prompt

百炼平台的 Prompt 能力围绕「提示词管理」展开，提供 Prompt 模板（预置/自定义）、Prompt 自动优化和基于样例的少样本引导三类工具，帮助开发者把提示词的固定结构与动态变量分离，实现集中管理、复用与迭代。本文汇总各能力的适用场景、关键参数、控制台与 API 使用方式及限制。

> **注意**：Prompt 模板相关文档明确标注仅适用于**华北2（北京）**地域；其他地域可用性请以控制台实际展示为准。

## 功能总览

| 能力 | 用途 | 入口 |
| --- | --- | --- |
| Prompt 模板 | 结构化、可复用的提示词，支持变量填充与 API 拉取 | 控制台 **工具 > 提示词管理** / OpenAPI |
| Prompt 工程框架 | ICIO / CRISPE / RASCEF 三种结构化设计范式 | 创建自定义模板时选择「基于 Prompt 工程创建」 |
| Prompt 自动优化 | 用大模型重写原始 Prompt，改善结构与指令清晰度 | 提示词管理 > 筛选栏「自动优化」 |
| Prompt 样例库 | Few-shot 检索注入上下文（已停止维护） | 已下线，迁移至 Knowledge（原 RAG）表格库 |

功能索引见 [Prompt](../../raw/application-user-guide/prompt.md)。

## Prompt 模板

### 工作流程

1. **创建模板**：控制台或 API 创建并保存，获得唯一 `promptTemplateId`。
2. **获取模板**：通过 API + 模板 ID 拉取内容与变量列表。
3. **生成 Prompt**：将业务数据填入 `${变量}` 占位符。
4. **调用模型**：把渲染后的 Prompt 发送给目标模型。

完整说明见 [Prompt模板概述](../../raw/application-user-guide/prompt/prompt-template.md)。

### 模板类型对比

| 维度 | 预置模板 | 自定义模板 |
| --- | --- | --- |
| 来源 | 平台提供，覆盖通用业务场景 | 用户通过控制台/API 创建 |
| 效果 | 已优化，稳定 | 取决于设计质量，需迭代 |
| 修改 | 不支持（可复制为自定义副本后修改） | 支持编辑、删除 |
| 适用 | 创意文案、办公助理等通用场景 | 金融风控、医疗咨询等特定业务；严格输出格式（JSON、列表） |

预置模板主要通过 `ListPromptTemplates`（`type=System`）获取全量列表及变量；控制台的卡片视图可能因版本而异。复制预置模板会生成命名为「原名称_副本_时间戳」的自定义模板。

### 自定义模板的两种输入模式

- **自定义创建**：已有现成 Prompt，直接粘贴后可点击「优化」做简单改写。
- **基于 Prompt 工程创建**：按所选框架分字段填写，再组合成完整 Prompt，适合复杂任务。

图片生成模板单独定义**正向 Prompt**（画面应包含的内容）与**负向 Prompt**（应排除的内容）。详见 [自定义Prompt模板](../../raw/application-user-guide/prompt/prompt-custom-template.md)。

### Prompt 工程框架选型

| 框架 | 字段 | 适用场景 |
| --- | --- | --- |
| **ICIO** | Instruction / Context / Input Data / Output Indicator | 简单明确的任务执行：数据分析、内容生成、文本摘要 |
| **CRISPE** | Capacity and Role / Insight / Statement / Personality / Experiment | 需要角色扮演的交互：智能客服、创意写作、面试模拟 |
| **RASCEF** | Role / Action / Script / Content / Example / Format | 多步骤复杂流程：项目规划、战略分析、流程设计 |

框架内每个输入项上限 2000 字符，带 `*` 的字段必填。填写后可点击「优化 Prompt」添加期望样例（用户输入 + 模型输出）进行样例驱动优化，或直接「复制完整 prompt」。

## Prompt 自动优化

利用大模型对原始 Prompt 做结构重组、角色扮演引导、指令增强、安全与边界注入等重写。操作路径：**工具 > 提示词管理 > 自动优化**，输入原始 Prompt → 点击「优化」→ 查看结果 → 「复制」或「保存为模板」。

- 输入上限 **10000 字符**。
- 功能本身**不计费**；提交的数据不会被存储或用于模型训练。
- 优化失败常见原因：输入超出模型 Token 限制、触发内容安全审核、网络或服务临时不可用。
- 优化结果仅供参考，需自行验证效果。

详见 [Prompt自动优化](../../raw/application-user-guide/prompt/optimize-prompt.md)。

## API 使用方式

### 关键接口

| 接口 | 作用 |
| --- | --- |
| `CreatePromptTemplate` | 创建自定义模板 |
| `ListPromptTemplates` | 列出模板（`type=System` 取预置模板） |
| `GetPromptTemplate` | 按 ID 获取模板内容与变量列表 |

### 关键参数

- `workspaceId`：业务空间 ID，获取方式见「获取 APP ID 和 Workspace ID」。
- `promptTemplateId`：模板 ID，可在控制台模板卡片上复制。
- SDK 调用需配置 `accessKeyId` / `accessKeySecret`，推荐使用 SDK V2.0。

### 响应示例

```json
{
  "variables": ["platform", "topic", "num1", "num2"],
  "promptTemplateId": "cfec40c311f14f3e976403059d8f0116",
  "requestId": "8C616xxx",
  "name": "营销文案生成",
  "content": "你是一名在${platform}平台具有丰富经验的专业爆款营销文案策划人，现在请以\"${topic}\"为核心主题……至少插入${num1}不同的emoji表情……最多${num2}热门推荐标签……"
}
```

拿到 `content` 与 `variables` 后，在应用侧完成变量替换再送入模型。相比在代码中硬编码拼接字符串，接口化管理的优势是：逻辑与内容分离（改 Prompt 无需重新部署）、集中管理与协作、跨服务版本一致性。

控制台侧也可在模板卡片「更多（···）> 创建应用」，把模板内容自动填充到智能体应用的提示词编辑框，再选择模型（如通义千问-Plus-La[test 1](test-1.md)28K）调试。

## 样例库与迁移

Prompt 样例库基于 Few-shot 思路，从高质量问答对中检索相关样例注入上下文，适用于智能客服、领域知识问答、格式化内容生成。

> **注意**：样例库功能**已不再维护，控制台入口已下线**，原地址跳转到提示词管理页面。[使用Prompt样例库优化模型输出](../../raw/application-user-guide/prompt/prompt-sample-optimization.md) 中的创建/导出步骤为历史操作，已无法在控制台执行；既有数据仍可在提示词管理的反馈优化中通过「从样例库选择」使用。如需导出数据，请先联系阿里云。

推荐迁移到 Knowledge（原 RAG）表格库，流程见 [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/application-user-guide/prompt/prompt-sample-optimization/migrate-sample-library-prompt-to-rag-table-library.md)：

1. 导出样例库数据（需联系阿里云获取）。
2. 创建**数据查询**类型知识库，上传数据表；为贴近旧版「仅按问题列匹配」的效果，可关闭 `answer` 字段的**参与检索**开关。
3. 应用中关闭「样例库」开关并移除提示词中的样例库变量，改为在「知识 > 表格」中添加新知识库。
4. 调试验证后**发布**应用。

默认检索配置：多轮对话改写开启、向量模型「官方向量 v4(新版)」、排序模型「官方排序」、相似度阈值 `0.20`、最大召回数量 `5`。对响应时长敏感时可关闭多轮对话改写与重排策略，并调整拼装策略（按召回数量 / 召回片段数 / 最大拼装长度 token）。

调试检索过程：调用应用 API 时设置 `has_thoughts=true`，响应的 `thoughts` 字段包含检索详情。

## 限制与注意事项

**容量与长度**

| 项 | 限制 |
| --- | --- |
| 模板名称 | 最多 20 字符 |
| 框架单字段输入 | 2000 字符 |
| 自动优化原始 Prompt | 10000 字符 |
| 智能体应用提示词输入框 | 6144 字符 |
| 单个样例库样例数 | 300 条（Knowledge 表格库无此上限） |
| 应用关联样例库数 | 最多 5 个（多路召回） |
| 单次召回片段数 | 默认 5，最多 10 |
| 样例批量导入 | Excel < 20MB，单次最多 100 条 |

**其他约束**

- 预置模板不可修改，只能复制为自定义副本后编辑。
- 被应用引用的样例库需先解除引用才能删除。
- 样例库不支持手动设置检索顺序；Knowledge 表格库支持配置召回策略。
- 控制台「查看详情」中的代码示例仅为核心片段，不能直接运行，完整示例请取 OpenAPI 调试页的 SDK 示例。

**计费**

- Prompt 自动优化：免费。
- Prompt 样例库：不收存储/管理费，但召回样例会推高输入 Token。估算：`总输入 Token ≈ 用户查询 Token + 召回样例总 Token + 系统指令 Token`。
- Knowledge 表格库：按量后付费，含规格费用（标准版/旗舰版运行时长）与向量、排序模型调用费用（按输入 Token 计），需保证账户余额充足以免服务中断。

> **注意**：不同文档对同一功能的命名存在差异——迁移文档中「RAG 表格库」已更名为「Knowledge（原RAG）表格库」，而样例库文档仍沿用旧称，阅读时按同一功能理解即可。

## 来源文档

- [Prompt](../../raw/application-user-guide/prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt)
- [Prompt模板概述](../../raw/application-user-guide/prompt/prompt-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-template)
- [自定义Prompt模板](../../raw/application-user-guide/prompt/prompt-custom-template.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-custom-template)
- [使用Prompt样例库优化模型输出](../../raw/application-user-guide/prompt/prompt-sample-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-sample-optimization)
- [Prompt自动优化](../../raw/application-user-guide/prompt/optimize-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/optimize-prompt)
- [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/application-user-guide/prompt/prompt-sample-optimization/migrate-sample-library-prompt-to-rag-table-library.md) · [官网](https://help.aliyun.com/zh/model-studio/migrate-sample-library-prompt-to-rag-table-library)


