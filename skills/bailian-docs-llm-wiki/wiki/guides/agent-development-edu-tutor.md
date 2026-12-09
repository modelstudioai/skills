# agent development edu tutor

通义拍照解题辅导（EduTutor）是百炼应用实践中的官方教育类应用，基于通义大模型的多模态识别与推理能力，对试卷/题目图片进行切题结构化识别，并输出考点分析、方法思路与分步解析。开发者可通过百炼控制台体验页面直接调试，也可通过 `EduTutor/2025-07-07` 版本的 OpenAPI 集成到自有业务中。当前处于公测阶段，接口免费调用但有配额限制。

## 功能概览

应用提供两个核心能力，分别对应两个 API：

| 能力 | API | 说明 |
| --- | --- | --- |
| 试卷切题 | `CutQuestions` | 输入整页试卷/练习册图片，按题目维度自动切分，返回坐标框与结构化信息（题型、题干、选项、插图、答案、子题） |
| 解题辅导 | `AnswerSSE` | 输入单题图片或文本，流式返回考点分析、方法点拨、详细解析和最终答案，支持多轮对话 |

- **切题**：支持扫描版与实拍场景，覆盖 jpg/png/bmp/heic 等格式；可返回子题临时 OSS 图片链接，便于直接串联答题接口。
- **解题**：题型覆盖 K12 各学科、大学教育、成人考试；支持多轮交互追问知识点。

详见 [通义拍照解题辅导产品介绍](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/brief-introduction-of-edu-tutor.md)。

## 接入准备

### 服务开通与入口

登录阿里云百炼 → 顶部导航【应用】→【应用实践】→【通义拍照解题辅导】，开通服务后可在体验页面上传图片调试，或参考 API 文档进行接口调用。

### API 标准与 SDK

产品标识为 `EduTutor/2025-07-07`，OpenAPI 采用 **ROA 签名风格**。官方提供多语言预置 SDK，建议优先使用 SDK 而非自签名（自签名对接约需 5 个工作日，可在服务钉钉群 147535001692 获取指导）。调用前需准备 AccessKey，建议使用仅具备 API 访问权限的 RAM 用户并按最小权限原则配置策略。详见 [API概览](../../raw/_short/api-edututor-2025-07-07-overview-1dd858f538505e0d.md)。

### 服务接入点

目前仅提供华东1（杭州）地域：

| 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- |
| cn-hangzhou | `edututor.cn-hangzhou.aliyuncs.com` | `edututor-vpc.cn-hangzhou.aliyuncs.com` |

### RAM 授权

RamCode 为 `edututor`，授权粒度为操作级，不支持资源级授权（`Resource` 必须为 `"*"`），无产品级条件关键字。可用 Action：

- `edututor:CutQuestions`
- `edututor:AnswerSSE`

自定义策略示例：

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

## CutQuestions：试卷切题

请求语法：`POST /service/cutApi`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间 ID，如 `llm-1ijrzuv3v0ivvls7` |
| `body.image` | string | 是 | 试卷/题目图片 URL |
| `body.parameters.struct` | boolean | 是 | 是否返回结构化信息 |
| `body.parameters.extract_images` | boolean | 是 | 是否返回子题临时 OSS 链接（供后续答题直接使用） |

### 返回结果

外层包含 `requestId`、`success`、`code`、`httpStatusCode`、`message`、`input_tokens`、`output_tokens`。**`data` 字段为 JSON 字符串，需二次反序列化**，核心结构：

- `questions[i].pos_list`：题目坐标框（四点八值，可能多个框）
- `questions[i].sub_images` / `merged_image`：子图及合并图的 OSS 链接，**有效期 7 天**
- `questions[i].info`：结构化信息
  - `type`：选择题 / 填空题 / 判断题 / 问答题 / 作文题 / 其他
  - `stem`：题干文本与坐标
  - `option[]`、`figure[]`、`answer[]`：选项、插图、答案（含文本与坐标）
  - `subquestion[]`：子题，结构与 `info` 一致（递归）

完整字段定义与返回示例见 [CutQuestions - 试卷切题](../../raw/_short/api-edututor-2025-07-07-cutquestions-d43f2005056ec8d2.md)。

> **注意**：原始文档中 `info.stem` 的类型标注为 array，但示例实际为 object（含 `text` 与 `pos_list`）；`answer[m].pos_list` 的示例值误写为文本 `"-17"`。以示例 JSON 结构为准实现解析逻辑。

## AnswerSSE：解题辅导

请求语法：`POST /service/answerSSE`，流式（SSE）输出。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间 ID |
| `body.messages` | array\<object\> | 否 | 多轮对话内容 |
| `messages[].role` | string | 是 | 对话角色，如 `user` |
| `messages[].content` | array\<object\> | 否 | 内容项，支持 `{"image": "image-url"}` 或 `{"text": "回答这个问题"}` |
| `body.parameters.grade` | integer | 否 | 年级编码，见下表 |
| `body.parameters.stage` | string | 否 | 学段，如 `other` |
| `body.parameters.subject` | string | 否 | 学科名称，如 `other` |

`grade` 取值：`0` 学前；`1`–`6` 小学一至六年级；`7`–`9` 初一至初三；`10`–`12` 高一至高三；`14`–`17` 大一至大四；`99` 其他。

> **注意**：`grade` 枚举中缺少 `13`，且 `stage`/`subject` 未给出可选值列表（示例仅为 `other`），集成时建议对这两个字段做宽松处理或咨询服务群确认。

### 返回结果

外层字段与 CutQuestions 类似，额外包含 `finish_reason`（流式结束标志，结束时为 `stop`）。`data` 同样为需反序列化的 JSON 字符串：

```json
{
  "message": {
    "role": "assistant",
    "content": [
      { "text": "### 【考点分析】：...\n### 【方法点拨】：...\n### 【详细解析】：...\n### 【最终答案】：..." }
    ]
  }
}
```

解答文本为 Markdown 格式，数学公式使用 LaTeX 定界符（`\\(...\\)`、`\\[...\\]`），前端渲染需配套 KaTeX/MathJax 等方案。客户端应循环读取 SSE 事件直至 `finish_reason == "stop"`。完整参数与示例见 [AnswerSSE - 解题辅导](../../raw/_short/api-edututor-2025-07-07-answersse-fad2a3067ffbde23.md)。

## 典型集成流程

1. 上传整页试卷图片至可公网访问的存储（如 OSS），获得图片 URL。
2. 调用 `CutQuestions`（`struct=true`、`extract_images=true`），解析 `data` 得到题目列表与 `merged_image` 链接。
3. 将某题的 `merged_image`（或题干文本）作为 `messages[].content` 传入 `AnswerSSE`，附带 `grade`/`subject` 提升解析针对性。
4. 消费流式输出渲染解析过程；用户追问时携带历史 `messages` 继续多轮对话。

也可在 [OpenAPI Explorer](https://api.aliyun.com/api/EduTutor/2025-07-07/CutQuestions) 中直接调试并自动生成 SDK 代码示例。

## 计费与限制

- **公测免费**：仅开通服务不产生费用，两个接口均免费调用。
- **配额**：每个账号每个接口每天 **1000 次**。
- **限流**：每个开通账号 **5 QPS**。
- **地域**：仅 cn-hangzhou，其他地域业务需跨地域调用并评估延迟。
- **图片链接时效**：切题返回的子图/合并图 OSS 链接 7 天有效，不要持久化存储该链接作为长期资源。
- **安全**：避免使用主账号 AccessKey；使用 RAM 用户 + 最小权限策略。

> **注意**：免费额度与 5 QPS 限流均为公测阶段政策，正式商业化后可能调整，上线前请以最新官方计费说明为准。

## 来源文档

- [官方应用-通义拍照解题辅导](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor.md) · [官网](https://help.aliyun.com/zh/model-studio/edu-tutor)
- [通义拍照解题辅导产品介绍](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/brief-introduction-of-edu-tutor.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-edu-tutor)
- [API概览](../../raw/_short/api-edututor-2025-07-07-overview-1dd858f538505e0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-overview)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/api-reference-edututor.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-edututor)
- [授权信息](../../raw/_short/api-edututor-2025-07-07-ram-63cb19e612aed97b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-ram)
- [服务接入点](../../raw/_short/api-edututor-2025-07-07-endpoint-0aa9ef2d228fd4a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-endpoint)
- [API目录](../../raw/_short/api-edututor-2025-07-07-dir-a9fb53fd4b461e97.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-dir)
- [CutQuestions - 试卷切题](../../raw/_short/api-edututor-2025-07-07-cutquestions-d43f2005056ec8d2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-cutquestions)
- [AnswerSSE - 解题辅导](../../raw/_short/api-edututor-2025-07-07-answersse-fad2a3067ffbde23.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-answersse)


