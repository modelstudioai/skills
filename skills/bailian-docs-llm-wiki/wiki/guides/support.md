# support

阿里云百炼平台的 `support` 模块涵盖服务开通、计费、API/SDK 使用、故障排查、协议合规及售后响应等全链路支持能力。面向开发者，核心目标是保障模型调用稳定、权限配置正确、问题可定位、责任边界清晰。所有支持行为均以阿里云百炼服务端能力为边界，不延伸至用户本地环境或第三方工具运维。

## 支持的模型/功能

- **模型覆盖**：支持千问系列（Qwen-Max、Qwen-Plus、Qwen3.5-Flash、Qwen3-VL-Plus 等）、万相（文生图）及其他接入百炼模型市场的大模型；其中 Qwen3-VL-Plus 已支持图片微调训练 [常见问题 (raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。
- **功能范围**：包括 Completion API、Assistant API、Realtime API、RAG 应用构建、模型微调（SFT）、业务空间隔离、Token Plan 席位管理等。
- **不支持场景**：
  - 万相会员权益不可用于百炼 API 调用 [常见问题 (raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)；
  - 当前不支持直接对接 MySQL/Hive 等结构化数据源（RDS 对接已在开发中）；
  - Assistant API 暂不支持 memory 配置与多函数顺序调用。

## 关键参数

- **必填参数**：`AppId`、`Prompt`（或 `Messages`）、`Authorization: Bearer <API-Key>`；缺失任一将返回错误码 `100004` [常见问题 (raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。
- **控制幻觉参数**：降低 `temperature`（默认 0.8）、`top_p`（默认 0.95）、`max_tokens` 可抑制无依据生成；`doc_reference_type` 仅在旧版应用生效，新版需通过控制台开启「展示回答来源」开关。
- **CLI 凭据参数**：使用 Token Plan 需显式切换 Profile（如 `bl config use --name token-plan`），普通 `default` Profile 不触发 Token 扣减 [常见问题 (raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。

## 使用方式

- **开通服务**：无需手动开通，主账号或具备 `AliyunBailianFullAccess` 权限的 RAM 账号登录控制台并完成实名认证后自动启用。
- **API 调用**：推荐使用 DashScope SDK（Python/Java）或标准 HTTP 请求；错误码解析请参考 [错误码](../../model-api-reference/preparations/error-code.md)。
- **CLI 管理**：通过 `bl auth login` 和 `bl config use` 切换凭据上下文；`bl auth status --output json` 可查看当前生效凭据。
- **售后响应**：
  - 基础服务：7×24 小时电话（95187 / 4008013260）、智能在线、标准工单；
  - 支持范围详见 [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)，明确划定了百炼服务端与用户侧/第三方工具的责任边界。

## 限制和注意事项

> **注意**：文档中关于「模型部署费用计算」的指引链接 `../test-1/model-training-and-deployment-billing.md` 已失效（路径不存在），实际计费规则请以 [模型调用计费](../test-1/model-pricing.md) 和 [节省计划与资源包](../test-1/savings-plan-and-resource-package.md) 为准。

- **数据与隐私**：百炼不会将您的输入数据用于模型训练；所有传输数据经 AES-256 加密；但根据法规要求，调用日志将被存储，具体条款见 [阿里云百炼服务协议](https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20230728213935489/20230728213935489.html?spm=5176.2020520104.0.0.52a63a98OYNqWq) [常见问题 (raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。
- **限流策略**：触发限流后，重试等待时间取决于您的 RPS/RPM 配额（例如 120 RPM 下需等待约 0.8 秒）；生成速度受服务负载与并发请求影响，非固定值。
- **第三方工具免责**：阿里云仅对百炼服务端接口可用性、调用示例、计费明细提供支持；Cursor、Windsurf 等第三方工具的安装、配置、故障诊断不在支持范围内，详见 [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)。
- **服务终止**：百炼服务开通后暂不支持主动关闭；如需停用，删除全部 API-Key 即可阻断调用。

## 来源文档

- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)
- [相关协议](../../raw/model-user-guide/support/related-agreements.md)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)


