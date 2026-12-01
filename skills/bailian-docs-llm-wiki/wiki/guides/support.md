# support

阿里云百炼平台为开发者提供覆盖模型调用、API/SDK集成、计费与运维全链路的技术支持服务。支持范围以百炼平台自身服务边界为限，不延伸至第三方工具、用户本地环境或业务代码层。所有服务均受[相关协议](../../raw/model-user-guide/support/related-agreements.md)约束。

## 支持的模型/功能

- **模型支持**：覆盖千问系列（Qwen-Max、Qwen-Plus、Qwen3.5-Flash、Qwen3-VL-Plus 等）、万相等多模态模型；支持文本生成、多模态推理、RAG、Function Calling（单次调用）、模型微调（SFT）及部署。
- **核心功能支持**：
  - 模型 API 调用（Completion、Assistant、Realtime 等接口）
  - DashScope SDK（Python/Java）安装与使用
  - CLI 工具（`bl`）鉴权、Profile 切换与 [Token](../concepts/token.md) Plan 绑定
  - 控制台应用配置（如 `doc_reference_type` 开关控制答案来源展示）
  - 业务空间（Workspace）级数据隔离与 RAM 权限管理（需 `AliyunBailianFullAccess` 策略）
- > **注意**：文档 3 中提到“Assistant API 当前暂不支持 memory 配置功能”，但未说明是否计划支持；该限制仍有效，开发中功能请以[常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)最新版为准。

## 关键参数

| 参数 | 说明 | 注意事项 |
|--------|------|----------|
| `temperature` / `top_p` / `top_k` | 控制输出随机性与确定性 | 降低可缓解幻觉，但可能削弱创造性；需结合任务人工评估效果 |
| `max_tokens` | 限制响应最大 token 数 | 过高易引发冗余生成甚至幻觉，建议按实际需求设上限 |
| `doc_reference_type` | 控制 RAG 场景下答案来源展示方式 | **仅在旧版应用中生效**；新版需在控制台开启「展示回答来源」开关，否则该参数无效（见[常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)） |
| `RequestId` | 全局唯一请求标识 | 强烈建议每次调用显式传入，便于故障排查与工单关联 |

## 使用方式

- **基础支持渠道（7×24）**：
  - 电话：95187（阿里云统一热线）、4008013260（售前专线）
  - 在线：阿里云官网[售后服务机器人](https://smartservice.console.aliyun.com/service/robot-chat?spm=a2cwt.28446455.0.0.5bc14e0btuByqM)、智能在线客服
  - 工单：通过[阿里云工单系统](https://workorder.console.aliyun.com/)提交，需提供 `RequestId`、复现步骤及日志片段
- **自助资源**：
  - 错误码查询：参见[错误码文档](../../model-api-reference/preparations/error-code.md)
  - SDK 安装：参考[安装SDK](../../model-api-reference/preparations/install-sdk.md)（Python/Java）
  - CLI 鉴权：使用 `bl auth login --config token-plan --api-key <sk-sp-Key>` 绑定 [Token](../concepts/token.md) Plan Profile（见[常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)）
- **开通与权限**：
  - 主账号或具备 `AliyunBailianFullAccess` 权限的 RAM 账号可自动开通服务（无需手动点击），详见[常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)

## 限制和注意事项

- **不支持范围（明确排除）**：
  - 第三方工具（如 Cursor、Windsurf、OpenClaw 等）的安装、配置、升级及故障诊断；
  - 用户本地环境问题（内网、代理、VPN、防火墙、操作系统兼容性）；
  - 业务代码编写、调试与实现指导；
  - 非阿里云百炼服务的第三方云产品（AWS/Azure/GCP 等）对接问题；
  - 第三方工具显示的 [Token](../concepts/token.md) 统计与阿里云计费数据差异解释；
  - 模型训练数据上传：**仅支持百炼平台内训练流程，不支持上传本地已训练模型**（见[常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)）。
- **责任边界**：
  - 阿里云仅对百炼服务端（API 接口、计量计费、控制台、模型推理服务）负责；
  - 第三方工具运行维护由其提供方或用户自行承担；阿里云不对其陈述、行为或结果担责（见[售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)）。
- **其他重要限制**：
  - 百炼服务开通后**不可关闭**，仅可通过删除 API Key 阻断调用；
  - 万相会员权益**不适用于百炼 API 调用**；
  - 训练完成的开源模型**暂不支持导出**；
  - 模型幻觉属大模型固有特性，需通过提示词工程、RAG、参数调优等手段主动缓解（见[常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)）。

## 来源文档

- [相关协议](../../raw/model-user-guide/support/related-agreements.md)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)
- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)


