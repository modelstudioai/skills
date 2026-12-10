# agent development edu tutor

通义拍照解题辅导（EduTutor）是百炼应用实践中的官方应用，基于通义大模型的多模态识别与推理能力，对试卷/题目图片做切题结构化识别，并输出考点分析、方法思路、解析过程与最终答案。面向开发者提供两个 OpenAPI：`CutQuestions`（试卷切题）与 `AnswerSSE`（流式解题辅导），产品与 API 版本为 `EduTutor/2025-07-07`。本文汇总能力范围、接口参数、接入方式与配额限制，详见 [通义拍照解题辅导产品介绍](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/brief-introduction-of-edu-tutor.md)。

## 能力与支持范围

| 能力 | 接口 | 说明 |
| --- | --- | --- |
| 试卷切题 | `CutQuestions` | 整页图片按题目维度自动切分，返回坐标框 + 结构化信息（题型、题干、选项、插图、答案、子题） |
| 解题辅导 | `AnswerSSE` | 输入单题文本或图片，流式返回考点、思路、详细解析与答案，支持多轮交互 |

- 图片场景：扫描版与实拍均可，支持 jpg/png/bmp/heic 等格式（原文写作 "jgp"，应为 jpg）。
- 题目覆盖：K12 各学科、大学教育、成人考试等题型。
- 题型枚举（切题结果 `info.type`）：选择题 / 填空题 / 判断题 / 问答题 / 作文题 / 其他。
- 底层模型未在文档中显式暴露，调用方无需也无法指定模型名，仅通过业务参数控制输出。

## 接入准备

1. **开通服务**：百炼控制台 → 顶部导航「应用」→「应用实践」→「通义拍照解题辅导」，开通后可在体验页上传图片调试。
2. **准备凭证**：使用 RAM 用户的 AccessKey，避免使用主账号 AK。签名风格为 **ROA**，建议直接使用官方多语言 SDK；自签名复杂度高，官方建议先通过服务钉钉群（147535001692）获取指导。参见 [API概览](../../raw/_short/api-edututor-2025-07-07-overview-1dd858f538505e0d.md)。
3. **服务接入点**（当前仅华东1杭州）：

| 地域 | 地域 ID | 公网 | VPC |
| --- | --- | --- | --- |
| 华东1（杭州） | cn-hangzhou | `edututor.cn-hangzhou.aliyuncs.com` | `edututor-vpc.cn-hangzhou.aliyuncs.com` |

详见 [服务接入点](../../raw/_short/api-edututor-2025-07-07-endpoint-0aa9ef2d228fd4a9.md)。

4. **RAM 授权**：RamCode 为 `edututor`，授权粒度为**操作级**，不支持资源级 ARN，`Resource` 必须为 `"*"`；无产品级条件关键字。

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

授权元素定义见 [授权信息](../../raw/_short/api-edututor-2025-07-07-ram-63cb19e612aed97b.md)。

## 接口与关键参数

两个接口均需传入 `workspaceId`（百炼业务空间 ID，如 `llm-1ijrzuv3v0ivvls7`）。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

### CutQuestions（试卷切题）

`POST /service/cutApi`

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间 ID |
| `body.image` | string | 是 | 试卷/题目图片链接（如 OSS URL） |
| `body.parameters.struct` | boolean | 是 | 是否返回结构化信息 |
| `body.parameters.extract_images` | boolean | 是 | 是否返回子题临时 OSS 链接，便于直接送入解题接口 |

返回体公共字段：`requestId`、`success`、`code`、`httpStatusCode`、`message`、`input_tokens`、`output_tokens`；`data` 为**字符串形式的 JSON，需二次反序列化**。

`data` 主要结构：

- `questions[i].pos_list`：题目坐标框数组，单框为 8 个数值（四点 x/y），一题可能含多框。
- `questions[i].sub_images` / `merged_image`：子图与合并整题图链接，**有效期 7 天**。
- `questions[i].info`：`type`、`stem`（`text` + `pos_list`）、`option[]`、`figure[]`、`answer[]`、`subquestion[]`（结构与 `info` 一致，可递归）。

字段与示例见 [CutQuestions - 试卷切题](../../raw/_short/api-edututor-2025-07-07-cutquestions-d43f2005056ec8d2.md)。

> **注意**：文档字段表将 `info.stem` 标为 `array`，但同页示例中 `stem` 为对象（`{text, pos_list}`）；`answer[m].pos_list` 的示例值误填为 `"-17"`。解析时以示例 JSON 为准，并对 `stem` 做对象/数组兼容处理。

### AnswerSSE（解题辅导）

`POST /service/answerSSE`

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间 ID |
| `body.messages[]` | array | 否 | 多轮对话内容 |
| `messages[].role` | string | 是 | 角色，如 `user` / `assistant` |
| `messages[].content[]` | array | 否 | 元素为 `{"text": "..."}` 或 `{"image": "image-url"}` |
| `body.parameters.grade` | integer | 否 | 年级编码，见下表 |
| `body.parameters.stage` | string | 否 | 学段，示例 `other` |
| `body.parameters.subject` | string | 否 | 学科名称，示例 `other` |

`grade` 取值：`0` 学前；`1`–`6` 小学一至六年级；`7`–`9` 初一至初三；`10`–`12` 高一至高三；`14`–`17` 大一至大四；`99` 其他。

> **注意**：`grade` 枚举中缺少 `13`，文档未说明其含义，请勿自行推断使用；未知年级建议传 `99` 或省略。`stage` / `subject` 文档仅给出 `other` 示例，未提供完整枚举，接入前建议向技术支持确认可用取值。

返回：`data` 同样是需反序列化的字符串，内含 `message.content[0].text`（Markdown 格式的解题文本，含【考点分析】【方法点拨】【详细解析】【最终答案】等分节，数学公式为 LaTeX）与 `message.role`；流式结束由 `finish_reason == "stop"` 判定。完整说明见 [AnswerSSE - 解题辅导](../../raw/_short/api-edututor-2025-07-07-answersse-fad2a3067ffbde23.md)。

> **注意**：`data` 字段表把 `message` 描述为 `array`（`message[0].content`），但示例中 `message` 为对象（`message.content[0].text`）。以示例为准，按对象解析。

## 典型调用流程

1. 上传整页试卷图片至可公网访问的存储（如 OSS），得到图片 URL。
2. 调 `CutQuestions`，`struct=true`、`extract_images=true`，拿到题目列表、结构化文本与 `merged_image`。
3. 对目标题目调 `AnswerSSE`：`content` 传 `{"image": merged_image}`，或传 `info.stem.text`（含选项）以省流量；按学段设置 `grade`/`stage`/`subject`。
4. 消费 SSE 流，拼接 `data.message.content[0].text` 直到 `finish_reason=stop`；追问时把上一轮 `assistant` 内容与新 `user` 消息一并放入 `messages` 实现多轮。

## 配额、计费与限制

- 公测阶段免费：仅开通服务不计费，两个接口均免费调用。
- 调用次数：**每个账号每个接口每天 1000 次**。
- 限流：**每个开通账号 5 QPS**。
- 地域限制：仅 `cn-hangzhou` 提供接入点。
- 图片以 URL 传入，需保证服务端可访问；切题产出的子图链接 7 天过期，长期留存需自行转存。
- 错误码参见 OpenAPI 错误中心（`EduTutor/2025-07-07`）。

> **注意**：产品页强调公测免费，但两个接口返回体均包含 `input_tokens` / `output_tokens` 计量字段，说明用量已被统计。免费额度与每日 1000 次上限属公测期政策，正式商业化后可能变更，生产接入前应复核最新计费与配额说明。

## 其他注意事项

- `body` 在参数表中标为"否"，但其子字段 `image`、`parameters`（含 `struct`、`extract_images`）标为必填；实际调用必须提供完整 `body`。
- `data` 为字符串化 JSON 且示例中含多层转义（LaTeX 反斜杠），务必先反序列化再取字段，避免直接字符串截取。
- 返回的 `requestId` 唯一，排查问题时请随日志留存。
- 解题结果为生成内容，答案正确性不做保证；面向学生/家长场景建议保留人工校验环节。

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


