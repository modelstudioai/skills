# agent development edu tutor

通义拍照解题辅导（EduTutor）是百炼平台提供的官方教育类应用，基于通义大模型的多模态识别与推理能力，对用户上传的试卷或题目图片进行切题识别和结构化解析，并输出考点分析、解题思路和详细解答过程。该应用当前处于公测阶段，提供免费 API 调用，适用于学生自学、家长辅导等教育场景的集成开发。

## 核心功能

### 试卷切题（CutQuestions）

将练习册、试卷或教辅的整页图片按题目维度自动切分，返回每道题的坐标位置及结构化信息（题干、选项、插图、答案、子题等）。支持扫描版和实拍场景，兼容 jpg/png/bmp/heic 等图片格式。详见 [CutQuestions - 试卷切题](../../raw/_short/api-edututor-2025-07-07-cutquestions-d43f2005056ec8d2.md)。

### 解题辅导（AnswerSSE）

针对单个题目（图片或文本），以流式方式输出详细解析，包括考点分析、方法点拨、分步解题过程和最终答案。覆盖 K12 各学科、大学教育及成人考试题型，支持多轮对话交互。详见 [AnswerSSE - 解题辅导](../../raw/_short/api-edututor-2025-07-07-answersse-fad2a3067ffbde23.md)。

## API 接入

### 服务信息

| 项目 | 值 |
|---|---|
| 产品标识 | `EduTutor/2025-07-07` |
| 签名风格 | ROA |
| RAM Code | `edututor` |
| 授权粒度 | 操作级 |

### 服务接入点

| 地域 | 地域 ID | 公网地址 | VPC 地址 |
|---|---|---|---|
| 华东1（杭州） | cn-hangzhou | edututor.cn-hangzhou.aliyuncs.com | edututor-vpc.cn-hangzhou.aliyuncs.com |

目前仅支持杭州地域，详见 [服务接入点](../../raw/_short/api-edututor-2025-07-07-endpoint-0aa9ef2d228fd4a9.md)。

### SDK 与调试

推荐使用阿里云预置 SDK 调用，可在 [OpenAPI Explorer](https://api.aliyun.com/api-tools/sdk/EduTutor?version=2025-07-07) 下载对应语言 SDK 并在线调试接口。如需自签名对接，建议通过钉钉群（147535001692）联系技术支持获取指导。

## 关键参数

### CutQuestions 请求参数

```
POST /service/cutApi HTTP/1.1
```

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| workspaceId | string | 是 | 百炼业务空间 ID |
| body.image | string | 是 | 试卷/题目图片 URL |
| body.parameters.struct | boolean | 是 | 是否返回结构化信息 |
| body.parameters.extract_images | boolean | 是 | 是否返回子题临时 OSS 链接（7 天有效），便于后续直接传入 AnswerSSE |

**返回结构要点：** `data` 字段为 JSON 字符串，需反序列化。核心结构为 `questions` 数组，每个元素包含：
- `pos_list`：题目坐标框
- `sub_images` / `merged_image`：子图及合并图的临时链接（7 天有效）
- `info.type`：题目类型（选择题/填空题/判断题/问答题/作文题/其他）
- `info.stem`：题干文本及坐标
- `info.option`：选项信息
- `info.answer`：答案信息
- `info.subquestion`：子题（结构与 info 一致，递归嵌套）

### AnswerSSE 请求参数

```
POST /service/answerSSE HTTP/1.1
```

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| workspaceId | string | 是 | 百炼业务空间 ID |
| body.messages | array\<object\> | 否 | 多轮对话内容，每条含 `role` 和 `content` |
| body.messages[].role | string | 是 | 角色，如 `user` |
| body.messages[].content | array\<object\> | 否 | 内容项，支持 `{"text": "..."}` 或 `{"image": "url"}` |
| body.parameters.grade | integer | 否 | 年级编码：0=学前, 1-6=小学, 7-9=初中, 10-12=高中, 14-17=大学, 99=其他 |
| body.parameters.stage | string | 否 | 学段 |
| body.parameters.subject | string | 否 | 学科名称 |

**返回结构要点：** 流式输出，`data` 字段需反序列化，核心为 `message.content[0].text`（Markdown 格式的解题内容）。通过 `finish_reason` 判断流式结束（值为 `stop`）。

## 典型调用流程

1. **开通服务**：登录百炼控制台 → 应用 → 应用实践 → 通义拍照解题辅导，开通服务。
2. **准备凭证**：创建 RAM 用户并配置 AccessKey，授予 `edututor:CutQuestions` 和 `edututor:AnswerSSE` 权限（Resource 设为 `*`）。
3. **切题**：调用 CutQuestions，传入整页试卷图片 URL，设置 `struct=true` 和 `extract_images=true`，获取各题目的结构化信息和子图链接。
4. **解题**：将切题返回的 `merged_image` 链接作为 image 内容传入 AnswerSSE 的 messages，可指定 grade/subject 以获得更精准的解析。
5. **多轮追问**：在 messages 中追加历史对话，继续调用 AnswerSSE 进行知识互动。

## RAM 授权配置

EduTutor 不支持资源级授权，策略中 Resource 必须设为 `"*"`。最小权限策略示例：

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "edututor:CutQuestions",
        "edututor:AnswerSSE"
      ],
      "Resource": "*"
    }
  ]
}
```

详见 [授权信息](../../raw/_short/api-edututor-2025-07-07-ram-63cb19e612aed97b.md)。

## 限制与注意事项

- **免费额度**：公测阶段每个账号每个接口每天 1000 次免费调用，超出后无法继续调用。
- **QPS 限制**：每个账号限流 5 QPS（每秒不超过 5 次请求）。
- **图片链接有效期**：CutQuestions 返回的 `sub_images` 和 `merged_image` 临时 OSS 链接有效期为 7 天，需在有效期内使用或自行持久化存储。
- **地域限制**：当前仅支持华东1（杭州）地域接入。
- **data 字段序列化**：两个接口的 `data` 返回均为 JSON 字符串而非对象，调用方需额外做一次 JSON 反序列化。

> **注意**：产品介绍文档中提到支持 "jgp" 格式，疑为 "jpg" 的笔误，实际使用时请以 jpg/jpeg 为准。参见 [通义拍照解题辅导产品介绍](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/brief-introduction-of-edu-tutor.md)。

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


