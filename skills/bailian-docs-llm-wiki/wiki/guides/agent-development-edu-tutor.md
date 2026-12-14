# agent development edu tutor

通义拍照解题辅导（EduTutor）是基于通义大模型多模态能力的教育类应用，提供试卷切题识别与智能解题辅导两大核心功能。该服务目前处于公测阶段，支持通过百炼控制台体验或 API 接口调用，适用于 K12、大学及成人考试等场景的题目解析与互动教学。

## 核心功能

### 1. 试卷切题 (CutQuestions)
针对整页试卷或练习册图片进行自动化处理，主要能力包括：
*   **结构化识别**：自动将图片按题目维度切割，返回每道题的位置坐标及结构化内容（题干、选项、插图、答案、子题等）。
*   **格式兼容**：支持扫描版及实拍场景，涵盖 jpg、png、bmp、heic 等多种图片格式。
*   **资源提取**：可返回子题的临时 OSS 链接，便于后续直接用于单题解答。

详细参数定义及返回结构请参见 [CutQuestions - 试卷切题](../../raw/_short/api-edututor-2025-07-07-cutquestions-d43f2005056ec8d2.md)。

### 2. 解题辅导 (AnswerSSE)
针对单个题目（文本或图片）提供深度解析，主要特性如下：
*   **[流式输出](../concepts/streaming-output.md)**：采用 SSE (Server-Sent Events) 协议实时返回解析结果，提升交互体验。
*   **多维解析**：输出包含考点分析、方法思路、详细解题步骤及最终答案。
*   **多轮交互**：支持上下文记忆，用户可针对同一题目进行追问或深入探讨知识点。
*   **全学段覆盖**：支持从学前到大学及各类成人考试的学科题目。

接口调用规范及示例代码请参考 [AnswerSSE - 解题辅导](../../raw/_short/api-edututor-2025-07-07-answersse-fad2a3067ffbde23.md)。

## API 接入指南

### 基础信息
*   **API 版本**：`EduTutor/2025-07-07`
*   **签名风格**：ROA
*   **服务接入点**：
    *   华东1（杭州）公网：`edututor.cn-hangzhou.aliyuncs.com`
    *   华东1（杭州）VPC：`edututor-vpc.cn-hangzhou.aliyuncs.com`

### 关键请求参数
两个核心接口均需传入 `workspaceId`（百炼业务空间 ID）。

| 接口 | 必填参数 | 可选/重要参数说明 |
| :--- | :--- | :--- |
| **CutQuestions** | `image`: 试卷图片 URL<br>`struct`: 是否返回结构化信息 (boolean)<br>`extract_images`: 是否返回子图链接 (boolean) | 建议开启 `extract_images` 以便获取可直接用于 AnswerSSE 的子题图片链接。 |
| **AnswerSSE** | `messages`: 对话数组<br>- `role`: user/assistant<br>- `content`: 文本或图片对象 | `parameters` 中可指定：<br>- `grade`: 年级 (0-99)<br>- `stage`: 学段<br>- `subject`: 学科名称<br>准确设置这些参数有助于提升解析的针对性。 |

### SDK 与调试
阿里云已封装常见编程语言的 SDK，开发者可通过 [API概览](../../raw/_short/api-edututor-2025-07-07-overview-1dd858f538505e0d.md) 下载对应 SDK 或直接使用 OpenAPI Explorer 进行在线调试。若需自签名对接，建议加入官方技术支持钉钉群获取指导。

## 权限与安全配置

访问 EduTutor API 需要配置 RAM 权限策略。由于该产品不支持资源级授权，需在策略中指定 `"Resource": "*"`。

**所需 Action：**
*   `edututor:CutQuestions`
*   `edututor:AnswerSSE`

**安全建议：**
为避免主账号 AccessKey 泄露风险，强烈建议创建仅具备上述 API 访问权限的 RAM 用户，并遵循最小权限原则配置策略。具体授权结构详见 [授权信息](../../raw/_short/api-edututor-2025-07-07-ram-63cb19e612aed97b.md)。

## 限制与注意事项

> **注意**：当前服务处于**公测阶段**，以下限制可能随正式商用调整：
> 1.  **免费额度**：开通服务后不产生费用，但每个账号每天对“试卷切题”和“解题辅导”接口的调用上限均为 **1000 次**。
> 2.  **限流控制**：每个开通账号的 QPS（每秒查询率）限制为 **5**。超出限制可能导致请求失败。
> 3.  **图片有效期**：CutQuestions 接口返回的子题图片 OSS 链接有效期为 **7 天**，请在有效期内完成后续处理或下载保存。
> 4.  **计费规则**：虽然当前免费，但未来正式收费时可能会根据 Token 消耗量或调用次数计费，请关注官方公告。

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


