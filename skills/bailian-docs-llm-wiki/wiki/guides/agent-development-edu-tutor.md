# agent development edu tutor

通义拍照解题辅导（EduTutor）是百炼应用实践中的官方教育类应用，基于通义大模型的多模态识别与推理能力，对试卷/题目图片进行切题结构化识别，并输出考点分析、方法思路、详细解析与最终答案。产品提供 `EduTutor/2025-07-07` 版本的 OpenAPI（ROA 风格），包含 `CutQuestions`（试卷切题）与 `AnswerSSE`（流式解题辅导）两个接口，可在控制台体验页调试后直接集成到自学、家长辅导、批改等业务场景。

## 功能与能力

根据 [通义拍照解题辅导产品介绍](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/brief-introduction-of-edu-tutor.md)，能力分为两块：

| 能力 | 说明 | 对应 API |
| --- | --- | --- |
| 试卷切题 | 整页练习册/试卷/教辅图片按题目维度自动切分，返回坐标位置与结构化文本（题型、题干、子题、选项、插图、答案）；支持扫描件与实拍场景 | `CutQuestions` |
| 解题辅导 | 输入单题（图片或文本），流式输出考点、思路、解题过程与最终答案；支持多轮交互 | `AnswerSSE` |

- 图片格式：jpg / png / bmp / heic 等。
- 题目覆盖范围：K12 各学科、大学教育、成人考试等题型。
- 底层模型：文档仅说明使用"通义大模型多模态识别及推理能力"，未公开具体模型型号，也不支持自定义模型或 prompt 参数。

> **注意**：产品介绍原文将 jpg 写作 "jgp"，属笔误；实际按标准图片格式处理。

## 接入准备

### 服务接入点

目前仅开放华东1（杭州），详见 [服务接入点](../../raw/_short/api-edututor-2025-07-07-endpoint-0aa9ef2d228fd4a9.md)：

| 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- |
| cn-hangzhou | `edututor.cn-hangzhou.aliyuncs.com` | `edututor-vpc.cn-hangzhou.aliyuncs.com` |

### 鉴权与权限

- OpenAPI 采用 **ROA 签名风格**，推荐使用官方多语言 SDK（`EduTutor` / `2025-07-07`），避免自签名。自签名复杂度高（官方预估约 5 个工作日），建议先通过技术支持渠道确认。参见 [API概览](../../raw/_short/api-edututor-2025-07-07-overview-1dd858f538505e0d.md)。
- 使用 RAM 用户 AccessKey，遵循最小权限原则。RamCode 为 `edututor`，授权粒度为**操作级**，不支持资源级授权，`Resource` 必须写 `"*"`，且未定义产品级条件关键字。详见 [授权信息](../../raw/_short/api-edututor-2025-07-07-ram-63cb19e612aed97b.md)。

最小可用策略示例：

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

> **注意**：授权表中两个 Action 的"访问级别"标为 `none`，而非文档通用说明里的 Write/Read/List，编写审计或分级策略时不要按常规读写级别推断。

## 关键参数

### CutQuestions — 试卷切题

`POST /service/cutApi`，详见 [CutQuestions - 试卷切题](../../raw/_short/api-edututor-2025-07-07-cutquestions-d43f2005056ec8d2.md)。

请求参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间 ID，如 `llm-1ijrzuv3v0ivvls7` |
| `body.image` | string | 是 | 试卷/题目图片链接（URL，非 base64） |
| `body.parameters.struct` | boolean | 是 | 是否返回结构化信息 |
| `body.parameters.extract_images` | boolean | 是 | 是否返回子题临时 OSS 链接，便于直接送入解题接口 |

返回：`requestId` / `success` / `code` / `httpStatusCode` / `message` / `data` / `input_tokens` / `output_tokens`。其中 **`data` 是 JSON 字符串，需二次反序列化**，结构为：

- `questions[i].pos_list`：题目坐标框（四点八值，可能多个框）
- `questions[i].sub_images`：按框裁剪的子图链接，**有效期 7 天**
- `questions[i].merged_image`：子图合并后的完整题目图链接，**有效期 7 天**
- `questions[i].info`：`type`（选择题/填空题/判断题/问答题/作文题/其他）、`stem`、`option[]`、`figure[]`、`answer[]`、`subquestion[]`（结构与 `info` 一致，递归）

> **注意**：字段表中 `info.stem` 标注为 array，但示例与 `stem.text` / `stem.pos_list` 的层级说明均为 object；`answer[m].pos_list` 的示例值误填为 `"-17"`（应为坐标数组），`answer[m].text` 示例值为空。实现时以示例 JSON 为准，并对字段类型做容错。

### AnswerSSE — 解题辅导

`POST /service/answerSSE`，流式（SSE）返回，详见 [AnswerSSE - 解题辅导](../../raw/_short/api-edututor-2025-07-07-answersse-fad2a3067ffbde23.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间 ID |
| `body.messages[]` | array | 否 | 多轮对话内容 |
| `messages[].role` | string | 是 | 角色，如 `user` / `assistant` |
| `messages[].content[]` | array | 否 | 元素为 `{"text": "..."}` 或 `{"image": "image-url"}` |
| `body.parameters.grade` | integer | 否 | 年级编码，见下表 |
| `body.parameters.stage` | string | 否 | 学段，如 `other` |
| `body.parameters.subject` | string | 否 | 学科名称，如 `other` |

`grade` 取值：`0` 学前；`1`–`6` 小学一至六年级；`7`–`9` 初一至初三；`10`–`12` 高一至高三；`14`–`17` 大一至大四；`99` 其他。

> **注意**：`grade` 枚举中缺少 `13`，文档未说明其含义，请勿自行填补；不确定时传 `99` 或省略该参数。

返回字段与 CutQuestions 类似，额外包含 `finish_reason`（流式结束标志，结束时为 `stop`）。`data` 同样需反序列化，解题文本位于 `message.content[0].text`，角色为 `message.role = "assistant"`。输出为 Markdown，含【考点分析】【方法点拨】【详细解析】【最终答案】四段，公式使用 LaTeX（`\( \)` / `\[ \]`），前端需接入公式渲染。

> **注意**：`data` 字段表中把 `message` 描述为 array（`message[0].content`），但返回示例中 `message` 是 object（`message.content[0].text`）。以示例为准，并对两种形态做兼容解析。

## 使用方式

### 控制台体验

登录阿里云百炼 → 顶部导航【应用】→【应用实践】→ 找到【通义拍照解题辅导】→ 开通服务 → 进入效果调试页，上传本地试卷图片体验。

### API 集成

1. 开通 EduTutor 服务（仅开通不产生费用）。
2. 准备 RAM 用户 AccessKey 并授予 `edututor:*` 相关 Action，获取业务空间 `workspaceId`。
3. 在 OpenAPI Explorer 中调试并自动生成 SDK 示例：
   - `https://api.aliyun.com/api/EduTutor/2025-07-07/CutQuestions`
   - `https://api.aliyun.com/api/EduTutor/2025-07-07/AnswerSSE`
4. 典型串联流程：整页图 → `CutQuestions`（`struct=true`、`extract_images=true`）→ 取 `merged_image` 或 `sub_images` → 作为 `messages[].content[].image` 传入 `AnswerSSE` → 消费 SSE 流直至 `finish_reason=stop`。
5. 多轮追问：将上一轮 assistant 文本追加进 `messages`，再追加新的 user 内容。

## 限制与注意事项

- **公测免费**：仅开通服务不计费；`CutQuestions` 与 `AnswerSSE` 各自每账号每天免费 1000 次调用。
- **限流**：每个开通账号 5 QPS。批量试卷处理需在客户端做队列与限速，避免触发限流。
- **地域限制**：仅 `cn-hangzhou` 提供接入点，跨地域调用需评估网络延迟；VPC 内网走 `edututor-vpc.cn-hangzhou.aliyuncs.com`。
- **图片以 URL 传入**：需保证链接可公网访问；切题产出的 OSS 子图链接 7 天过期，不要长期存库引用，应转存自有存储。
- **`data` 为字符串**：两个接口的 `data` 均需二次 JSON 反序列化，且原始示例中存在多余引号包裹，解析前建议做 trim/去引号容错。
- **Token 统计**：返回 `input_tokens` / `output_tokens` 可用于用量观测，但公测期不据此计费。
- **错误码**：参见 `https://api.aliyun.com/document/EduTutor/2025-07-07/errorCode`；排查问题时保留 `requestId`。
- **计费与配额可能变动**：免费额度与 QPS 均为公测阶段策略，商业化后可能调整，上线前请复核最新官方说明。

## 来源文档

- [官方应用-通义拍照解题辅导](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor.md) · [官网](https://help.aliyun.com/zh/model-studio/edu-tutor)
- [通义拍照解题辅导产品介绍](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/brief-introduction-of-edu-tutor.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-edu-tutor)
- [API概览](../../raw/_short/api-edututor-2025-07-07-overview-1dd858f538505e0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-overview)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/api-reference-edututor.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-edututor)
- [服务接入点](../../raw/_short/api-edututor-2025-07-07-endpoint-0aa9ef2d228fd4a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-endpoint)
- [授权信息](../../raw/_short/api-edututor-2025-07-07-ram-63cb19e612aed97b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-ram)
- [API目录](../../raw/_short/api-edututor-2025-07-07-dir-a9fb53fd4b461e97.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-dir)
- [CutQuestions - 试卷切题](../../raw/_short/api-edututor-2025-07-07-cutquestions-d43f2005056ec8d2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-cutquestions)
- [AnswerSSE - 解题辅导](../../raw/_short/api-edututor-2025-07-07-answersse-fad2a3067ffbde23.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-answersse)


