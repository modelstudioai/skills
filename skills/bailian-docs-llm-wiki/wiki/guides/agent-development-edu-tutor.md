# agent development edu tutor

通义拍照解题辅导（EduTutor）是基于通义大模型多模态能力的教育类应用，主要提供试卷切题识别与智能解题辅导两大核心功能。该服务支持对整页试卷图片进行结构化解析，并针对具体题目输出包含考点分析、方法思路及详细步骤的解答内容，适用于学生自学与家长辅导场景。目前处于公测阶段，开发者可通过百炼控制台体验或调用 API 集成至自有业务系统。

## 核心功能与支持能力

### 1. 试卷切题 (CutQuestions)
该功能利用多模态识别技术，将练习册、试卷或教辅的整页图片按题目维度自动切割，并返回结构化的文字内容与坐标位置信息。
*   **输入格式**：支持 jpg、png、bmp、heic 等多种图片格式，兼容扫描版及实拍场景。
*   **输出内容**：包含题目类型（如选择题、填空题）、题干文本、选项、插图位置、答案区域以及子题结构等精细化信息。
*   **参考文档**：[官方应用-通义拍照解题辅导](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor.md)

### 2. 解题辅导 (AnswerSSE)
针对单个题目（支持图片或文本输入），模型会输出详细的解析过程，包括考点分析、方法点拨、逐步推导及最终答案。
*   **交互模式**：支持多轮对话，允许用户追问知识点细节，实现从“直接给答案”到“科学教方法”的转变。
*   **覆盖范围**：涵盖 K12 各学科、大学教育及成人考试等各类题型。
*   **流式输出**：接口采用 SSE（Server-Sent Events）协议，实时返回生成内容，提升用户体验。
*   **参考文档**：[通义拍照解题辅导产品介绍](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/brief-introduction-of-edu-tutor.md)

## API 接入指南

### 服务接入点
目前仅支持华东1（杭州）地域，请根据网络环境选择公网或 VPC 接入地址。

| 地域名称 | 地域ID | 公网接入地址 | VPC接入地址 |
| :--- | :--- | :--- | :--- |
| 华东1（杭州） | cn-hangzhou | `edututor.cn-hangzhou.aliyuncs.com` | `edututor-vpc.cn-hangzhou.aliyuncs.com` |

*   **参考文档**：[服务接入点](../../raw/_short/api-edututor-2025-07-07-endpoint-0aa9ef2d228fd4a9.md)

### 关键接口参数说明

#### CutQuestions - 试卷切题
*   **请求路径**：`POST /service/cutApi`
*   **必填参数**：
    *   `workspaceId`: 百炼业务空间 ID。
    *   `image`: 试卷或题目图片的 URL 链接。
    *   `parameters.struct`: 布尔值，是否返回结构化信息（建议设为 `true`）。
    *   `parameters.extract_images`: 布尔值，是否返回子题临时 OSS 链接（有效期 7 天），便于后续单独处理题目。

#### AnswerSSE - 解题辅导
*   **请求路径**：`POST /service/answerSSE`
*   **必填参数**：
    *   `workspaceId`: 百炼业务空间 ID。
    *   `messages`: 多轮对话数组，包含 `role` (user/assistant) 和 `content` (文本或图片对象)。
*   **可选参数 (`parameters`)**：
    *   `grade`: 年级（整型），如 6 代表六年级，99 代表其他。
    *   `stage`: 学段字符串。
    *   `subject`: 学科名称字符串。
    *   *注意*：提供准确的年级和学科信息有助于模型调整讲解深度和术语使用。

### 授权与安全
*   **RAM 权限**：需授予 RAM 用户或角色 `edututor:CutQuestions` 和 `edututor:AnswerSSE` 操作权限。资源类型均为 `*`（全部资源），不支持资源级细粒度授权。
*   **SDK 支持**：产品采用 ROA 签名风格，阿里云已提供多语言预置 SDK，建议优先使用 SDK 以降低签名计算复杂度。
*   **参考文档**：[API概览](../../raw/_short/api-edututor-2025-07-07-overview-1dd858f538505e0d.md)

## 限制与注意事项

> **注意**：当前服务处于**公测阶段**，以下限制可能随正式商用而调整，请以最新公告为准。

1.  **免费额度与限流**：
    *   开通服务本身不产生费用。
    *   每个账号每天可免费调用 **1000 次**（切题和解题接口分别计数或共享额度，具体以控制台显示为准）。
    *   QPS 限制为 **5**（每秒不超过 5 次请求），超出限制将触发限流错误。
2.  **数据时效性**：
    *   切题接口返回的子图 OSS 链接（`sub_images` 和 `merged_image`）有效期仅为 **7 天**，请及时下载或转存至自有存储。
3.  **结果序列化**：
    *   API 返回的 `data` 字段通常为 JSON 字符串格式，需在客户端代码中进行反序列化（Parse）后才能访问具体的题目结构或解答内容。
4.  **调试建议**：
    *   推荐使用 [OpenAPI Explorer](https://api.aliyun.com/api/EduTutor/2025-07-07/CutQuestions) 进行在线调试，可自动生成 SDK 代码示例，避免手动计算签名的错误。

## 来源文档

- [官方应用-通义拍照解题辅导](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor.md) · [官网](https://help.aliyun.com/zh/model-studio/edu-tutor)
- [通义拍照解题辅导产品介绍](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/brief-introduction-of-edu-tutor.md) · [官网](https://help.aliyun.com/zh/model-studio/brief-introduction-of-edu-tutor)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/edu-tutor/api-reference-edututor.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-edututor)
- [服务接入点](../../raw/_short/api-edututor-2025-07-07-endpoint-0aa9ef2d228fd4a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-endpoint)
- [API目录](../../raw/_short/api-edututor-2025-07-07-dir-a9fb53fd4b461e97.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-dir)
- [CutQuestions - 试卷切题](../../raw/_short/api-edututor-2025-07-07-cutquestions-d43f2005056ec8d2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-cutquestions)
- [AnswerSSE - 解题辅导](../../raw/_short/api-edututor-2025-07-07-answersse-fad2a3067ffbde23.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-answersse)
- [API概览](../../raw/_short/api-edututor-2025-07-07-overview-1dd858f538505e0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-overview)
- [授权信息](../../raw/_short/api-edututor-2025-07-07-ram-63cb19e612aed97b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-edututor-2025-07-07-ram)


