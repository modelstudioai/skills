# agent development edu tutor

通义拍照解题辅导（EduTutor）是百炼应用实践中的官方教育类应用，基于通义大模型的多模态识别与推理能力，对上传的试卷/题目图片进行切题结构化识别，并输出考点分析、方法思路与分步解析。开发者可通过百炼控制台体验页面直接调试，也可通过 `EduTutor/2025-07-07` 版本的 OpenAPI 集成到自有业务中。当前处于公测阶段，接口免费但有调用配额限制。

## 功能与支持范围

核心能力分为两个独立接口，可单独调用也可串联使用：

| 能力 | API | 说明 |
| --- | --- | --- |
| 试卷切题 | `CutQuestions` | 输入整页试卷/练习册/教辅图片，按题目维度自动切分，返回坐标框与结构化信息（题型、题干、子题、选项、插图、答案） |
| 解题辅导 | `AnswerSSE` | 输入单题文本或图片，流式返回考点分析、方法点拨、详细解析与最终答案，支持多轮交互 |

- **图片格式**：支持 jpg/png/bmp/heic 等，兼容扫描件与实拍场景。
- **题目覆盖**：K12 各学科、大学教育、成人考试等题型；`CutQuestions` 返回的题型枚举为选择题/填空题/判断题/问答题/作文题/其他。
- **典型链路**：`CutQuestions` 开启 `extract_images` 后返回子题临时 OSS 链接，可直接作为 `AnswerSSE` 的图片入参，实现"整页拍照 → 逐题讲解"。

详见 [通义拍照解题辅导产品介绍](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/brief-introduction-of-edu-tutor.md)。

## 接入准备

### 服务接入点

目前仅提供华东1（杭州）地域：

| 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- |
| cn-hangzhou | edututor.cn-hangzhou.aliyuncs.com | edututor-vpc.cn-hangzhou.aliyuncs.com |

来源：[服务接入点](../../raw/_short/api-edututor-2025-07-07-endpoint-0aa9ef2d228fd4a9.md)。

### 签名与 SDK

OpenAPI 采用 **ROA 签名风格**，官方已封装多语言 SDK，建议优先使用 SDK 而非自签名（自签名对接复杂度高）。调用前需准备 AccessKey，并遵循最小权限原则使用 RAM 用户而非主账号 AK。详见 [API概览](../../raw/_short/api-edututor-2025-07-07-overview-1dd858f538505e0d.md)。

### RAM 授权

RamCode 为 `edututor`，授权粒度为**操作级**，不支持资源级 ARN，`Resource` 必须写 `"*"`，也未定义产品级条件关键字。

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

完整字段说明见 [授权信息](../../raw/_short/api-edututor-2025-07-07-ram-63cb19e612aed97b.md)。

## CutQuestions：试卷切题

```
POST /service/cutApi HTTP/1.1
```

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| workspaceId | string | 是 | 百炼业务空间 ID，如 `llm-1ijrzuv3v0ivvls7` |
| body.image | string | 是 | 试卷/题目图片链接 |
| body.parameters.struct | boolean | 是 | 是否返回结构化信息 |
| body.parameters.extract_images | boolean | 是 | 是否返回子题临时 OSS 链接（便于直接送入解题接口） |

### 返回结构

外层为通用响应包（`requestId`、`success`、`code`、`httpStatusCode`、`message`、`input_tokens`、`output_tokens`），算法结果在 `data` 字段中，**类型为 string，需要二次反序列化**。

`data` 反序列化后的关键字段：

| 字段 | 说明 |
| --- | --- |
| `questions[i].pos_list` | 第 i 题的坐标框数组，四点八值形式 `x1,y1,x2,y2,x3,y3,x4,y4`，一题可能含多个框 |
| `questions[i].sub_images` | 按坐标框裁出的子图链接，**有效期 7 天** |
| `questions[i].merged_image` | 所有子图合并后的完整题目图片链接，**有效期 7 天** |
| `questions[i].info.type` | 题型 |
| `questions[i].info.stem` | 题干（`text` + `pos_list`） |
| `questions[i].info.option[]` | 选项（`text` + `pos_list`） |
| `questions[i].info.figure[]` | 插图位置 |
| `questions[i].info.answer[]` | 答案（`text` + `pos_list`） |
| `questions[i].info.subquestion[]` | 子题，结构与 `info` 一致，可递归 |

> **注意**：[CutQuestions - 试卷切题](../../raw/_short/api-edututor-2025-07-07-cutquestions-d43f2005056ec8d2.md) 的字段表中将 `info.stem` 标注为 array，但同文档的示例 JSON 中 `stem` 为 object（含 `text` 与 `pos_list`）。以示例结构为准实现解析，并对两种形态做兼容处理。此外该文档中 `answer[m].pos_list` 的示例值误填为 `"-17"`（实为 `text` 的值），属文档笔误。

数学公式在 `stem.text` 中以 LaTeX 形式返回（示例中带有大量转义反斜杠），前端渲染前需注意反转义层级。

## AnswerSSE：解题辅导

```
POST /service/answerSSE HTTP/1.1
```

流式（SSE）输出接口。

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| workspaceId | string | 是 | 百炼业务空间 ID |
| body.messages | array\<object\> | 否 | 多轮对话内容 |
| body.messages[].role | string | 是 | 角色，如 `user` / `assistant` |
| body.messages[].content | array\<object\> | 否 | 内容项，文本 `{"text": "..."}` 或图片 `{"image": "image-url"}` |
| body.parameters.grade | integer | 否 | 年级编码，见下表 |
| body.parameters.stage | string | 否 | 学段，如 `other` |
| body.parameters.subject | string | 否 | 学科名称，如 `other` |

`grade` 取值：`0` 学前；`1`–`6` 小学一至六年级；`7`–`9` 初一至初三；`10`–`12` 高一至高三；`14`–`17` 大一至大四；`99` 其他。

> **注意**：`grade` 枚举中不存在 `13`，初中（9）到大学（14）之间通过 10–12 表示高中，请勿按连续自然数推算年级。

### 返回结构

除通用响应字段外，额外包含 `finish_reason`（流式结束标志，结束时为 `stop`）。`data` 同样为 **string，需反序列化**，结构为：

```json
{
  "message": {
    "content": [{ "text": "### 【考点分析】：\n..." }],
    "role": "assistant"
  }
}
```

解题文本为 Markdown，固定包含【考点分析】【方法点拨】【详细解析】【最终答案】四段，公式使用 `\( ... \)` / `\[ ... \]` 包裹，最终答案常用 `\boxed{}`。

完整参数与示例见 [AnswerSSE - 解题辅导](../../raw/_short/api-edututor-2025-07-07-answersse-fad2a3067ffbde23.md)。

> **注意**：`data` 字段说明表将 `message` 标为 array 并使用 `message[0].content` 路径，而示例中 `message` 为 object。以示例为准。

## 使用方式

1. **控制台体验**：登录阿里云百炼 → 顶部导航【应用】→【应用实践】→ 找到【通义拍照解题辅导】→ 开通服务 → 进入效果调试页上传本地试卷图片。
2. **OpenAPI Explorer 调试**：可在 Explorer 中直接运行 `CutQuestions` / `AnswerSSE`，免签名并自动生成 SDK 代码示例。
3. **SDK 集成**：下载 `EduTutor` `2025-07-07` 版本 SDK，配置 AK 与杭州接入点后调用；VPC 内业务使用 VPC 接入地址。

## 限制与注意事项

- **计费**：公测阶段免费，仅开通服务不产生费用。
- **配额**：每个账号每个接口每天 **1000 次**免费调用（`CutQuestions` 与 `AnswerSSE` 分别计数）。
- **限流**：每个开通账号 **5 QPS**。批量处理整页试卷时，若一页切出多题并逐题调用 `AnswerSSE`，需在客户端做并发控制与重试退避。
- **地域限制**：仅 `cn-hangzhou`，跨地域调用需走公网接入点。
- **图片链接时效**：`sub_images` / `merged_image` 为带签名的临时 OSS 链接，**7 天后失效**，如需长期留存请自行转存。
- **入参形式**：两个接口均接收图片 **URL**，不接受二进制上传，需先将图片上传至可公网访问的存储。
- **响应解析**：`data` 为字符串化的 JSON，务必二次解析；LaTeX 转义层级较深，建议统一做反转义处理。
- **安全**：使用 RAM 用户 AK 并按最小权限授予 `edututor:CutQuestions` / `edututor:AnswerSSE`，避免主账号 AK 泄露。
- **错误码**：参见 EduTutor 错误中心；`requestId` 为唯一请求标识，排查问题时需提供。

## 来源文档

- [通义拍照解题辅导产品介绍](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/brief-introduction-of-edu-tutor.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-edu-tutor)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/api-reference-edututor.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-edututor)
- [API概览](../../raw/_short/api-edututor-2025-07-07-overview-1dd858f538505e0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-overview)
- [服务接入点](../../raw/_short/api-edututor-2025-07-07-endpoint-0aa9ef2d228fd4a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-endpoint)
- [授权信息](../../raw/_short/api-edututor-2025-07-07-ram-63cb19e612aed97b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-ram)
- [API目录](../../raw/_short/api-edututor-2025-07-07-dir-a9fb53fd4b461e97.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-dir)
- [CutQuestions - 试卷切题](../../raw/_short/api-edututor-2025-07-07-cutquestions-d43f2005056ec8d2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-cutquestions)
- [AnswerSSE - 解题辅导](../../raw/_short/api-edututor-2025-07-07-answersse-fad2a3067ffbde23.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-answersse)
- [官方应用-通义拍照解题辅导](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor.md) · [官网](https://help.aliyun.com/zh/model-studio/edu-tutor)


