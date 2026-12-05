# agent development edu tutor

通义拍照解题辅导（EduTutor）是百炼应用实践中的官方应用，基于通义大模型的多模态识别与推理能力，对上传的试卷/题目图片进行切题结构化识别，并输出考点分析、方法思路与分步解析。开发者可通过百炼控制台体验页面调试，或直接调用 `EduTutor/2025-07-07` 版本的 OpenAPI 集成到自有业务中。当前处于公测阶段，接口免费但有配额限制。

## 功能概览

| 能力 | 对应 API | 说明 |
| --- | --- | --- |
| 试卷切题 | `CutQuestions` | 输入整页试卷/练习册图片，按题目维度自动切分，返回坐标框与结构化信息（题型、题干、选项、插图、答案、子题） |
| 解题辅导 | `AnswerSSE` | 输入单题文本或图片，流式返回考点分析、方法点拨、详细解析与最终答案，支持多轮对话 |

- **图片格式**：支持扫描版与实拍场景，涵盖 jpg/png/bmp/heic 等格式（详见 [通义拍照解题辅导产品介绍](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/brief-introduction-of-edu-tutor.md)）。
- **题型覆盖**：K12 各学科、大学教育、成人考试等；结构化题型枚举为选择题/填空题/判断题/问答题/作文题/其他。
- **典型链路**：先调 `CutQuestions` 拿到子题临时图片链接（`sub_images` / `merged_image`），再把链接作为 `image` 内容传给 `AnswerSSE` 逐题解答。

> **注意**：产品介绍页写作 "jgp"，应为 jpg 的笔误；以实际支持的常见图片格式为准。

## 接入准备

### 服务接入点

目前仅提供华东1（杭州）地域，参见 [服务接入点](../../raw/_short/api-edututor-2025-07-07-endpoint-0aa9ef2d228fd4a9.md)：

| 地域 ID | 公网 Endpoint | VPC Endpoint |
| --- | --- | --- |
| cn-hangzhou | `edututor.cn-hangzhou.aliyuncs.com` | `edututor-vpc.cn-hangzhou.aliyuncs.com` |

### 签名与 SDK

- OpenAPI 采用 **ROA 签名风格**，产品标识 `EduTutor/2025-07-07`。
- 推荐使用官方多语言 SDK（可在阿里云 OpenAPI 门户下载），或在 OpenAPI Explorer 中在线调试并自动生成示例代码。
- 自签名对接复杂度高（官方估计约 5 个工作日），建议通过服务钉钉群 **147535001692** 获取指导。详见 [API概览](../../raw/_short/api-edututor-2025-07-07-overview-1dd858f538505e0d.md)。

### RAM 授权

RamCode 为 `edututor`，授权粒度为**操作级**，不支持资源级 ARN，`Resource` 必须写 `"*"`。可用 Action：

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["edututor:CutQuestions", "edututor:AnswerSSE"],
      "Resource": "*"
    }
  ]
}
```

建议使用仅具备 API 访问权限的 RAM 用户 AccessKey，遵循最小权限原则，避免使用主账号 AK。完整策略结构见 [授权信息](../../raw/_short/api-edututor-2025-07-07-ram-63cb19e612aed97b.md)。

## CutQuestions：试卷切题

```http
POST /service/cutApi HTTP/1.1
```

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间 ID，如 `llm-1ijrzuv3v0ivvls7` |
| `body.image` | string | 是 | 试卷/题目图片 URL |
| `body.parameters.struct` | boolean | 是 | 是否返回结构化信息 |
| `body.parameters.extract_images` | boolean | 是 | 是否返回子题临时 OSS 链接（供后续答题直接使用） |

### 返回结构要点

外层为通用响应（`requestId`、`success`、`code`、`httpStatusCode`、`message`、`input_tokens`、`output_tokens`），算法结果在 `data` 字段中，**为 JSON 字符串，需二次反序列化**：

- `questions[i].pos_list`：题目坐标框数组，每框 8 个数值（四点 x/y）。
- `questions[i].sub_images` / `merged_image`：子图与合并整题图片链接，**有效期 7 天**。
- `questions[i].info`：结构化信息，含 `type`、`stem`（对象，含 `text` 与 `pos_list`）、`option[]`、`figure[]`、`answer[]`、`subquestion[]`（结构与 `info` 递归一致）。

字段定义与完整示例见 [CutQuestions - 试卷切题](../../raw/_short/api-edututor-2025-07-07-cutquestions-d43f2005056ec8d2.md)。

> **注意**：原文档字段表中 `info.stem` 标注为 array，但示例 JSON 中实际为 object；`answer[m].pos_list` 的示例值误填为 `"-17"`（应在 `text` 字段）。集成时请以示例 JSON 的实际结构为准，并做好兼容处理。

## AnswerSSE：解题辅导

```http
POST /service/answerSSE HTTP/1.1
```

流式（SSE）输出接口，适合边生成边渲染的交互场景。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间 ID |
| `body.messages` | array\<object\> | 否 | 多轮对话内容 |
| `messages[].role` | string | 是 | 角色，如 `user` / `assistant` |
| `messages[].content` | array\<object\> | 否 | 内容项，文本 `{"text": "..."}` 或图片 `{"image": "image-url"}` |
| `body.parameters.grade` | integer | 否 | 年级编码：0 学前，1–12 对应小学一年级至高三，14–17 对应大一至大四，99 其他 |
| `body.parameters.stage` | string | 否 | 学段，如 `other` |
| `body.parameters.subject` | string | 否 | 学科名称，如 `other` |

> **注意**：`grade` 枚举中缺少 13，大学阶段从 14 起算，传参时不要按连续整数推断。另外文档将 `messages`、`parameters` 标为非必填，但不传任何题目内容将无法获得有效解析，实际调用应至少提供一条含题目的 user 消息。

### 返回结构要点

- `data`：JSON 字符串，需反序列化，结构为 `message.content[0].text`（Markdown 格式的解题文本，含【考点分析】【方法点拨】【详细解析】【最终答案】小节，数学公式使用 LaTeX 定界符）与 `message.role`（`assistant`）。
- `finish_reason`：流式结束标志，结束时为 `stop`，客户端据此判断输出完成。
- `input_tokens` / `output_tokens`：本次调用 token 消耗统计。

完整参数与响应示例见 [AnswerSSE - 解题辅导](../../raw/_short/api-edututor-2025-07-07-answersse-fad2a3067ffbde23.md)。错误码可在阿里云错误中心（EduTutor/2025-07-07）查询。

## 使用方式

1. **控制台体验**：登录阿里云百炼 → 顶部导航「应用」→「应用实践」→ 找到「通义拍照解题辅导」，开通服务后进入调试页面上传图片体验。
2. **OpenAPI Explorer 调试**：免签名在线运行 `CutQuestions` / `AnswerSSE`，成功后自动生成 SDK 代码示例。
3. **SDK / API 集成**：准备 RAM 用户 AccessKey 并授予 `edututor:*` 相关 Action，配置杭州地域 Endpoint，携带 `workspaceId` 发起调用。推荐组合流程：`CutQuestions(struct=true, extract_images=true)` → 取 `merged_image` → `AnswerSSE` 多轮追问。

## 限制与注意事项

- **计费**：公测阶段免费，仅开通服务不产生费用。
- **配额**：每个账号每个接口每天 **1000 次**免费调用（`CutQuestions` 与 `AnswerSSE` 分别计数）。
- **限流**：每个开通账号 **5 QPS**，需在客户端做限速与重试退避。
- **地域**：仅 `cn-hangzhou` 提供接入点，VPC 内调用请使用 vpc 域名。
- **临时链接时效**：切题返回的子图/合并图 OSS 链接 7 天有效，且带签名参数，请勿长期存储依赖，必要时转存自有 OSS。
- **响应解析**：两个接口的 `data` 均为序列化后的 JSON 字符串，需二次解析；解题文本为 Markdown + LaTeX，前端渲染需配套支持。
- **安全**：勿在客户端硬编码主账号 AK；按最小权限原则为 RAM 用户配置仅含所需 Action 的策略。

## 来源文档

- [官方应用-通义拍照解题辅导](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor.md) · [官网](https://help.aliyun.com/zh/model-studio/edu-tutor)
- [通义拍照解题辅导产品介绍](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/brief-introduction-of-edu-tutor.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-edu-tutor)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/api-reference-edututor.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-edututor)
- [服务接入点](../../raw/_short/api-edututor-2025-07-07-endpoint-0aa9ef2d228fd4a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-endpoint)
- [API概览](../../raw/_short/api-edututor-2025-07-07-overview-1dd858f538505e0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-overview)
- [API目录](../../raw/_short/api-edututor-2025-07-07-dir-a9fb53fd4b461e97.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-dir)
- [授权信息](../../raw/_short/api-edututor-2025-07-07-ram-63cb19e612aed97b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-ram)
- [CutQuestions - 试卷切题](../../raw/_short/api-edututor-2025-07-07-cutquestions-d43f2005056ec8d2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-cutquestions)
- [AnswerSSE - 解题辅导](../../raw/_short/api-edututor-2025-07-07-answersse-fad2a3067ffbde23.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-answersse)


