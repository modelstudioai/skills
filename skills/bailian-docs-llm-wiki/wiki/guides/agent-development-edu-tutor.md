# agent development edu tutor

通义拍照解题辅导（EduTutor）是百炼应用实践中的官方教育类应用，基于通义大模型的多模态识别与推理能力，对试卷/题目图片进行切题结构化识别，并输出考点分析、方法思路、详细解析与最终答案。开发者可通过百炼控制台体验页面直接试用，也可通过 `EduTutor/2025-07-07` 版本的 OpenAPI（ROA 签名风格）集成到自有业务中。当前处于公测阶段，接口免费但有调用配额与 QPS 限制。

## 能力概览

| 能力 | 对应 API | 输入 | 输出 |
| --- | --- | --- | --- |
| 试卷切题 | `CutQuestions` | 试卷/整页题目图片 URL | 每题坐标框、子图链接、结构化信息（题型、题干、选项、插图、答案、子题） |
| 解题辅导 | `AnswerSSE` | 题目文本或图片（支持多轮） | 流式返回考点分析、方法点拨、详细解析、最终答案 |

- 切题支持扫描版与实拍场景，图片格式涵盖 jpg/png/bmp/heic 等。
- 解题覆盖 K12 各学科、大学教育、成人考试等题型，支持多轮交互追问知识点。
- 典型链路：`CutQuestions` 拿到 `merged_image` / `sub_images` → 直接作为 `AnswerSSE` 的图片输入，无需自行裁图。

功能与场景说明详见 [通义拍照解题辅导产品介绍](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/brief-introduction-of-edu-tutor.md)。

> **注意**：产品介绍中图片格式写作 "jgp/png/bmp/heic"，`jgp` 应为 `jpg` 的笔误；实际以常见 JPEG 扩展名为准。

## 接入准备

### 服务与账号

1. 在百炼控制台开通 EduTutor 服务（仅开通不产生费用）。
2. 准备 AccessKey。建议使用 RAM 用户并按最小权限原则授权，不要使用主账号 AK。
3. 获取百炼业务空间 ID（`workspaceId`，形如 `llm-1ijrzuv3v0ivvls7`），两个接口均为必填。

### 服务接入点

| 地域 | 地域 ID | 公网 | VPC |
| --- | --- | --- | --- |
| 华东1（杭州） | cn-hangzhou | `edututor.cn-hangzhou.aliyuncs.com` | `edututor-vpc.cn-hangzhou.aliyuncs.com` |

目前仅提供杭州地域接入点，详见 [服务接入点](../../raw/_short/api-edututor-2025-07-07-endpoint-0aa9ef2d228fd4a9.md)。

### SDK 与签名

OpenAPI 采用 ROA 签名风格，官方提供多语言预置 SDK，优先使用 SDK 或 OpenAPI Explorer 生成示例代码。自签名对接复杂度高（官方估计约 5 个工作日），建议先通过服务钉钉群（147535001692）获取指导。详见 [API概览](../../raw/_short/api-edututor-2025-07-07-overview-1dd858f538505e0d.md)。

### RAM 授权

RamCode 为 `edututor`，授权粒度为**操作级**，不支持资源级授权（`Resource` 必须为 `*`），也未定义产品级条件关键字。

| Action | 对应 API | 资源 |
| --- | --- | --- |
| `edututor:CutQuestions` | CutQuestions | `*` |
| `edututor:AnswerSSE` | AnswerSSE | `*` |

最小权限策略示例：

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

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间 ID |
| `body.image` | string | 是 | 试卷/题目图片链接 |
| `body.parameters.struct` | boolean | 是 | 是否返回结构化信息 |
| `body.parameters.extract_images` | boolean | 是 | 是否返回子题临时 OSS 链接，便于直接送入解题接口 |

> **注意**：[CutQuestions - 试卷切题](../../raw/_short/api-edututor-2025-07-07-cutquestions-d43f2005056ec8d2.md) 的参数表将 `body` 标为"否"，但其子字段 `image`、`parameters` 标为"是"，表格未体现嵌套层级。实际调用时 `image` 与 `parameters` 必须放在 body 内，否则请求无效。

### 返回结构

外层为通用响应：`requestId`、`success`、`code`、`httpStatusCode`、`message`、`data`、`input_tokens`、`output_tokens`。

**`data` 是 JSON 字符串，需要二次反序列化**，结构如下：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `questions[i].pos_list` | array | 题目坐标框，四点八值 `[x1,y1,x2,y2,x3,y3,x4,y4]`，可能多个 |
| `questions[i].sub_images` | array | 按坐标框裁出的子图链接，**7 天有效** |
| `questions[i].merged_image` | string | 子图合并后的完整题目图片链接，**7 天有效** |
| `questions[i].info.type` | string | 选择题/填空题/判断题/问答题/作文题/其他 |
| `questions[i].info.stem` | object | 题干，含 `text` 与 `pos_list` |
| `questions[i].info.option[]` | array | 选项，含 `text`、`pos_list` |
| `questions[i].info.figure[]` | array | 插图，仅含 `pos_list` |
| `questions[i].info.answer[]` | array | 答案，含 `text`、`pos_list` |
| `questions[i].info.subquestion[]` | array | 子题，结构与 `info` 一致（可递归） |

> **注意**：文档字段表把 `info.stem` 标为 `array`，但返回示例中它是含 `text`/`pos_list` 的 **object**；另外 `answer[m].pos_list` 的示例值被误填为 `"-17"`（应为坐标数组）。以示例 JSON 为准解析。

数学公式在 `stem.text` 中以 LaTeX 形式返回（`\(...\)`），JSON 中存在多层反斜杠转义，反序列化后需按 LaTeX 渲染。

## AnswerSSE：解题辅导

```
POST /service/answerSSE HTTP/1.1
```

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间 ID |
| `body.messages[]` | array\<object\> | 否 | 多轮对话内容 |
| `body.messages[].role` | string | 是 | 角色，如 `user` / `assistant` |
| `body.messages[].content[]` | array\<object\> | 否 | 内容项，`{"text": "..."}` 或 `{"image": "image-url"}` |
| `body.parameters.grade` | integer | 否 | 年级编码，见下表 |
| `body.parameters.stage` | string | 否 | 学段 |
| `body.parameters.subject` | string | 否 | 学科名称 |

`grade` 取值：`0` 学前；`1`–`6` 小学一至六年级；`7`–`9` 初一至初三；`10`–`12` 高一至高三；`14`–`17` 大一至大四；`99` 其他。

> **注意**：`grade` 枚举中缺少 `13`，文档未说明其含义，请勿传入未定义值。`stage` 与 `subject` 仅给出示例值 `other`，[AnswerSSE - 解题辅导](../../raw/_short/api-edututor-2025-07-07-answersse-fad2a3067ffbde23.md) 未提供完整枚举列表，建议先通过 OpenAPI Explorer 调试确认取值。

### 返回结构

除通用字段外，额外返回 `finish_reason`：流式输出结束标志，结束时为 `stop`。客户端应据此判断流是否终止。

`data` 同样为需反序列化的 JSON 字符串：

```json
{
  "message": {
    "role": "assistant",
    "content": [
      { "text": "### 【考点分析】：\n...\n### 【方法点拨】：\n...\n### 【详细解析】：\n...\n### 【最终答案】:\n\\(\\boxed{-17}\\)" }
    ]
  }
}
```

> **注意**：文档字段表将 `message` 描述为 `array`（使用 `message[0].content`），而返回示例中 `message` 是 **object**（`message.content[0].text`）。解析时建议做兼容处理，或以示例结构为准。

输出文本为 Markdown，固定包含【考点分析】【方法点拨】【详细解析】【最终答案】四段，公式为 LaTeX，前端需接入 Markdown + 数学公式渲染。

## 使用方式

### 控制台体验

阿里云百炼 → 顶部导航【应用】→【应用实践】→【通义拍照解题辅导】→ 开通服务 → 上传本地试卷图片调试。

### API 调用推荐流程

1. 调用 `CutQuestions`，开启 `struct=true`、`extract_images=true`。
2. 反序列化 `data`，遍历 `questions`，取 `merged_image`（整题）或 `sub_images`（子题）。
3. 构造 `AnswerSSE` 请求：`messages[0].content` 中放入 `{"image": merged_image}`，并按需设置 `grade`/`stage`/`subject`。
4. 消费 SSE 流，累积 `data.message.content[0].text`，直到 `finish_reason == "stop"`。
5. 追问时把上一轮 assistant 文本与新问题追加进 `messages`，实现多轮讲解。

可在 OpenAPI Explorer 直接调试并生成 SDK 代码：
- `https://api.aliyun.com/api/EduTutor/2025-07-07/CutQuestions`
- `https://api.aliyun.com/api/EduTutor/2025-07-07/AnswerSSE`

## 限制与注意事项

- **配额**：公测期免费，单账号每个接口每天 1000 次调用。
- **限流**：单账号 5 QPS，批量切题后并发解题需自行做令牌桶/队列控制。
- **地域**：仅 `cn-hangzhou`，跨地域调用需评估网络延迟；VPC 内网走 `edututor-vpc.cn-hangzhou.aliyuncs.com`。
- **图片链接时效**：`sub_images` / `merged_image` 为带签名的临时 OSS 链接，有效期 7 天，不可作为长期存储地址；如需持久化请自行转存。
- **输入形式**：两个接口的图片入参均为 URL，不支持直接上传二进制，需先上传至可公网访问的 OSS。
- **双层序列化**：`data` 为字符串，务必二次 `JSON.parse`；同时注意 LaTeX 反斜杠的多层转义。
- **计费口径**：返回中的 `input_tokens` / `output_tokens` 仅为用量统计，公测期不据此计费；商业化后的价格以官方公告为准。
- **权限**：不支持资源级授权与产品级条件键，无法按业务空间做 RAM 隔离，需在应用层通过 `workspaceId` 自行管控。
- **错误码**：参见错误中心 `https://api.aliyun.com/document/EduTutor/2025-07-07/errorCode`；排查问题时保留 `requestId`。

## 来源文档

- [API参考](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/api-reference-edututor.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-edututor)
- [官方应用-通义拍照解题辅导](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor.md) · [官网](https://help.aliyun.com/zh/model-studio/edu-tutor)
- [API概览](../../raw/_short/api-edututor-2025-07-07-overview-1dd858f538505e0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-overview)
- [通义拍照解题辅导产品介绍](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/brief-introduction-of-edu-tutor.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-edu-tutor)
- [服务接入点](../../raw/_short/api-edututor-2025-07-07-endpoint-0aa9ef2d228fd4a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-endpoint)
- [授权信息](../../raw/_short/api-edututor-2025-07-07-ram-63cb19e612aed97b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-ram)
- [API目录](../../raw/_short/api-edututor-2025-07-07-dir-a9fb53fd4b461e97.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-dir)
- [CutQuestions - 试卷切题](../../raw/_short/api-edututor-2025-07-07-cutquestions-d43f2005056ec8d2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-cutquestions)
- [AnswerSSE - 解题辅导](../../raw/_short/api-edututor-2025-07-07-answersse-fad2a3067ffbde23.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-answersse)


