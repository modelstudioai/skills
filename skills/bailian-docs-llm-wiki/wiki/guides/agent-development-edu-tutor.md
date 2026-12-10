# agent development edu tutor

通义拍照解题辅导（EduTutor）是百炼平台提供的官方教育类应用，基于通义大模型的多模态识别与推理能力，对用户上传的试卷或题目图片进行切题识别和解题辅导。该服务通过 OpenAPI 对外提供两个核心接口：试卷切题（CutQuestions）和流式解题辅导（AnswerSSE），适用于学生自学、家长辅导等场景。当前处于公测阶段，免费使用但有调用频次限制。

## 功能概览

### 试卷切题（CutQuestions）

将练习册、试卷或教辅的整页图片按题目维度自动切分，返回每道题的坐标位置及结构化信息。支持扫描版和实拍场景，兼容 jpg/png/bmp/heic 等图片格式。结构化返回内容包括题目类型（选择题/填空题/判断题/问答题/作文题/其他）、题干、子题、选项、插图、答案等。详见 [CutQuestions - 试卷切题](../../raw/_short/api-edututor-2025-07-07-cutquestions-d43f2005056ec8d2.md)。

### 解题辅导（AnswerSSE）

针对单个题目（图片或文本），以 SSE 流式方式输出考点分析、方法思路、详细解析过程及最终答案。覆盖 K12 各学科、大学教育、成人考试等题型，支持多轮对话交互。详见 [AnswerSSE - 解题辅导](../../raw/_short/api-edututor-2025-07-07-answersse-fad2a3067ffbde23.md)。

## API 接入

### 基本信息

| 项目 | 说明 |
|------|------|
| 产品代码 | `EduTutor/2025-07-07` |
| 签名风格 | ROA |
| RAM Code | `edututor` |
| 授权粒度 | 操作级（不支持资源 ARN，Resource 须设为 `"*"`） |

### 服务接入点

目前仅支持华东1（杭州）地域：

| 网络类型 | 接入地址 |
|----------|----------|
| 公网 | `edututor.cn-hangzhou.aliyuncs.com` |
| VPC | `edututor-vpc.cn-hangzhou.aliyuncs.com` |

详见 [服务接入点](../../raw/_short/api-edututor-2025-07-07-endpoint-0aa9ef2d228fd4a9.md)。

### SDK 与调试

阿里云已封装多语言预置 SDK，可通过 [SDK 下载页](https://api.aliyun.com/api-tools/sdk/EduTutor?version=2025-07-07) 获取。也可在 OpenAPI Explorer 中直接调试接口并自动生成代码示例。如需自签名对接，建议联系技术支持钉钉群（147535001692）获取指导。

## 关键参数

### CutQuestions 请求参数

```
POST /service/cutApi
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `workspaceId` | string | 是 | 百炼业务空间 ID |
| `body.image` | string | 是 | 试卷/题目图片 URL |
| `body.parameters.struct` | boolean | 是 | 是否返回结构化信息 |
| `body.parameters.extract_images` | boolean | 是 | 是否返回子题临时 OSS 链接（便于后续传入 AnswerSSE） |

**返回要点：**
- `data` 字段为 JSON 字符串，需反序列化后使用。
- `questions[i].sub_images` 和 `merged_image` 为临时 OSS 链接，**有效期 7 天**。
- `questions[i].info` 包含完整结构化信息（type/stem/option/figure/answer/subquestion）。

### AnswerSSE 请求参数

```
POST /service/answerSSE
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `workspaceId` | string | 是 | 百炼业务空间 ID |
| `body.messages` | array | 否 | 多轮对话内容，每条含 `role` 和 `content`（支持 text/image） |
| `body.parameters.grade` | integer | 否 | 年级编码：0=学前, 1-6=小学, 7-9=初中, 10-12=高中, 14-17=大学, 99=其他 |
| `body.parameters.stage` | string | 否 | 学段 |
| `body.parameters.subject` | string | 否 | 学科名称 |

**返回要点：**
- 流式输出，通过 `finish_reason` 判断结束（值为 `stop` 时表示完成）。
- `data` 字段需反序列化，解题结果位于 `message.content[0].text`，包含 Markdown 格式的考点分析、方法点拨、详细解析和最终答案。
- 返回 `input_tokens` 和 `output_tokens` 用于用量统计。

## 典型调用流程

1. **开通服务**：登录百炼控制台 → 应用 → 应用实践 → 通义拍照解题辅导，开通服务。
2. **准备凭证**：创建 RAM 用户并配置 AccessKey，授予 `edututor:CutQuestions` 和 `edututor:AnswerSSE` 权限。
3. **切题**：调用 CutQuestions，传入整页试卷图片 URL，设置 `extract_images=true` 获取子题图片链接。
4. **解题**：将切题返回的子题图片链接或题目文本传入 AnswerSSE，按需设置年级/学科参数，接收流式解析结果。
5. **多轮追问**：在 messages 中追加历史对话，继续调用 AnswerSSE 进行深入知识互动。

关于产品介绍和使用入口的更多信息，参见 [通义拍照解题辅导产品介绍](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/brief-introduction-of-edu-tutor.md)。

## 限制与注意事项

- **公测免费**：当前不收费，但每个账号每个接口每天限 **1000 次**调用。
- **QPS 限制**：每个账号限流 **5 QPS**（每秒不超过 5 次请求）。
- **图片链接时效**：CutQuestions 返回的子图 OSS 链接有效期为 7 天，过期后需重新切题获取。
- **地域限制**：目前仅支持 cn-hangzhou 地域接入。
- **安全建议**：不要使用主账号 AccessKey，应创建最小权限的 RAM 用户。授权策略中 Resource 必须设为 `"*"`，不支持资源级细粒度控制。

> **注意**：产品介绍文档中提到支持 "jgp" 格式，应为 "jpg" 的笔误。实际支持的图片格式以 jpg/png/bmp/heic 为准。

## 来源文档

- [官方应用-通义拍照解题辅导](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor.md) · [官网](https://help.aliyun.com/zh/model-studio/edu-tutor)
- [通义拍照解题辅导产品介绍](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/brief-introduction-of-edu-tutor.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-edu-tutor)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/api-reference-edututor.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-edututor)
- [API概览](../../raw/_short/api-edututor-2025-07-07-overview-1dd858f538505e0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-overview)
- [服务接入点](../../raw/_short/api-edututor-2025-07-07-endpoint-0aa9ef2d228fd4a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-endpoint)
- [授权信息](../../raw/_short/api-edututor-2025-07-07-ram-63cb19e612aed97b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-ram)
- [API目录](../../raw/_short/api-edututor-2025-07-07-dir-a9fb53fd4b461e97.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-dir)
- [CutQuestions - 试卷切题](../../raw/_short/api-edututor-2025-07-07-cutquestions-d43f2005056ec8d2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-cutquestions)
- [AnswerSSE - 解题辅导](../../raw/_short/api-edututor-2025-07-07-answersse-fad2a3067ffbde23.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-answersse)


