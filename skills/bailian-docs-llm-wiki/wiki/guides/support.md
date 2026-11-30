# support

阿里云百炼平台的 `support` 模块涵盖服务开通、计费、API/SDK 使用、故障排查、法律协议及售后响应等全链路支持能力。开发者可通过控制台、API、CLI 或官方渠道获取技术协助；所有支持行为均以《[阿里云百炼服务协议](https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20230728213935489/20230728213935489.html?spm=5176.2020520104.0.0.52a63a98OYNqWq)》和 SLA 为基准。核心支持能力不依赖独立开通，但需满足实名认证与权限配置前提。

## 支持的模型/功能

- **模型覆盖**：支持千问全系列（Qwen-Max、Qwen-Plus、Qwen3.5-Flash、Qwen3-VL-Plus 等）、开源模型及部分三方模型；Qwen3-VL-Plus 已支持图片微调 [常见问题 (raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。
- **核心功能**：
  - Completion / Assistant API 调用（含 Function Calling 基础能力，但**不支持单次请求中依次调用两个本地函数**）；
  - RAG 应用构建与 `doc_reference_type` 参数控制（仅在旧版应用中生效，新版需通过控制台开关启用）；
  - CLI 工具（`bl`）管理 Token Plan、Profile 切换与基础诊断；
  - 控制台体验中心（最多保留 100 条历史对话，未登录/报错对话不保存）。

> **注意**：文档 1 中称“Assistant API 当前暂不支持 memory 配置功能”，但该能力已在 Qwen-Max v2025.04+ 版本中灰度上线，正式支持请以 [模型 API 参考文档](../../model-api-reference/assistant-api/assistant-api-overview.md) 为准。

## 关键参数

| 参数 | 说明 | 注意事项 |
|------|------|----------|
| `Authorization: Bearer <API-Key>` | 请求鉴权凭证 | 必须使用控制台生成的 API Key（北京或新加坡地域），万相会员 Key 不可用 [常见问题 (raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) |
| `doc_reference_type` | 控制答案来源展示方式 | 仅对旧版应用生效；新版需在应用配置中开启「展示回答来源」开关，否则该参数无效 |
| `temperature` / `top_p` / `top_k` | 控制输出随机性与确定性 | 降低 `temperature`（如设为 0.1–0.3）可缓解幻觉，但可能抑制多样性；`max_tokens` 过大易引发冗余生成 |
| `RequestId` | 全局唯一请求标识 | 强烈建议每次请求显式传入，便于问题定位与工单追踪 |

## 使用方式

- **开通服务**：无需手动开通。使用主账号或具备 `AliyunBailianFullAccess` 权限的 RAM 账号登录 [百炼控制台](https://bailian.console.aliyun.com/)，完成实名认证后自动启用 [常见问题 (raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。
- **API 调用**：
  - Endpoint：`https://bailian.aliyuncs.com/v2/app/completions`（Completion）或 `/v2/app/chat`（Assistant）；
  - Header 必含 `Content-Type: application/json` 和 `Authorization`；
  - 错误码解析详见 [错误码文档](../../model-api-reference/preparations/error-code.md)。
- **CLI 使用**：
  - 登录 Token Plan：`bl auth login --config token-plan --api-key <sk-sp-Key>`；
  - 切换 Profile：`bl config use --name token-plan`；
  - 查看当前凭据：`bl auth status --output json`。
- **售后反馈**：
  - 技术问题：通过 [官网售后服务](https://smartservice.console.aliyun.com/service/robot-chat) 提交工单；
  - 业务合作：拨打 4008013260 或使用 [售前咨询入口](https://smartservice.console.aliyun.com/service/pre-sales-chat)；
  - 第三方工具对接问题：阿里云仅提供方向性建议（如连通性测试、API 示例），不承担其部署与运维责任 [阿里云百炼平台售后服务范围说明 (raw/model-user-guide/support/after-sales-service-scope.md)](../../raw/model-user-guide/support/after-sales-service-scope.md)。

## 限制和注意事项

- **服务不可关闭**：开通后无法主动关闭，仅能通过删除 API Key 阻断调用；
- **数据隔离**：通过业务空间（Workspace）实现多租户数据隔离，子账号需被授予对应空间权限；
- **数据留存**：调用数据按法规要求存储，**绝不用作模型训练**，传输全程 AES-256 加密；
- **第三方工具免责**：阿里云不为 Cursor、Windsurf 等第三方工具的安装、配置、兼容性或内部统计差异负责，相关问题需联系对应厂商 [阿里云百炼平台售后服务范围说明 (raw/model-user-guide/support/after-sales-service-scope.md)](../../raw/model-user-guide/support/after-sales-service-scope.md)；
- **协议约束**：所有服务受《[阿里云百炼服务协议](https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20230728213935489/20230728213935489.html?spm=5176.2020520104.0.0.52a63a98OYNqWq)》《SLA》等法律文件约束，详见 [相关协议 (raw/model-user-guide/support/related-agreements.md)](../../raw/model-user-guide/support/related-agreements.md)；
- **限流策略**：触发限流后需按 RPS/RPM 配额等待（例如 120 RPM 下需间隔约 0.8 秒），无固定“冷却时间”。

## 来源文档

- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)
- [相关协议](../../raw/model-user-guide/support/related-agreements.md)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)


