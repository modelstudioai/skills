# support

阿里云百炼平台为开发者提供覆盖模型调用、部署、训练及运维全链路的技术支持服务，包括免费的基础售后响应与可选的付费增值服务。支持范围聚焦于百炼平台自身功能、API/SDK 使用、计费与权限等核心问题，不涵盖第三方工具集成、业务代码开发或用户本地环境故障排查。所有服务均以《[阿里云百炼服务协议](https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20230728213935489/20230728213935489.html?spm=5176.28197581.0.0.16e829a4HTC9FE)》及配套 SLA 为法律依据。

## 支持的模型/功能

- **模型类型**：支持千问系列（Qwen-Max、Qwen-Plus、Qwen3.5-Flash、Qwen3-VL-Plus 等）、开源模型及三方模型；其中 Qwen3-VL-Plus 已支持图片微调 [常见问题 (raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。
- **核心能力**：
  - Completion API 与 Assistant API（当前不支持连续 function call 或 memory 配置）；
  - RAG 应用构建（需在应用配置中开启“展示回答来源”开关，`doc_reference_type` 参数仅对旧版应用生效）；
  - 模型微调（SFT）、训练数据上传与效果评估；
  - CLI 工具（`bl` 命令行）调用与 [Token](../concepts/token.md) Plan 配置管理。

> **注意**：文档 1 中称“Assistant API 当前暂不支持 memory 配置功能”，但未说明未来规划；而文档 2 明确将“API 及官方 SDK 问题的故障诊断”列为标准支持范围，因此 memory 功能缺失属于已知限制，非故障。

## 关键参数

- `doc_reference_type`：仅在旧版应用中生效；新版应用需通过控制台开关启用答案来源展示 [常见问题 (raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。
- `temperature` / `top_k` / `top_p` / `max_tokens`：可用于抑制幻觉（如降低 `temperature` 提高输出确定性），详见 [模型幻觉问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md#模型幻觉问题) 章节。
- CLI Profile 名称（如 `default`、`token-plan`）：决定凭据类型与计费归属，`bl auth status --output json` 可查看当前生效凭据 [常见问题 (raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。

## 使用方式

- **自助支持**：
  - 错误码查询：参见 [错误码](../../model-api-reference/preparations/error-code.md) 文档；
  - SDK 安装：Python/Java SDK 安装指引见 [安装SDK](../../model-api-reference/preparations/install-sdk.md)；
  - CLI 配置：使用 `bl auth login --config token-plan --api-key <sk>` 切换至 [Token](../concepts/token.md) Plan Profile。
- **人工支持**：
  - 免费基础服务：7×24 小时电话（95187 / 4008013260）、智能在线客服、标准工单，覆盖产品功能、API/SDK 故障、控制台、账号与计费咨询 [阿里云百炼平台售后服务范围说明 (raw/model-user-guide/support/after-sales-service-scope.md)](../../raw/model-user-guide/support/after-sales-service-scope.md)；
  - 售后增值服务：含支持计划等，需官网订购；
  - 合作对接：业务合作请通过 [大模型百炼合作协议备案自助申请助手](https://smartservice.console.aliyun.com/service/self-service-center/search?id=28023&mode=toolPage&trackFrom=topic-llm2&showDrawer=true) 提交申请。

## 限制和注意事项

- **服务开通与关闭**：百炼服务自动开通（主账号或具备 `AliyunBailianFullAccess` 权限的 RAM 账号登录即生效），但**暂不支持主动关闭**；如需停用，应删除全部 API-Key [常见问题 (raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。
- **数据与隐私**：
  - 百炼不会将您的数据用于模型训练，传输数据经 AES-256 加密；
  - 根据法规要求，调用数据会被存储，具体条款见《[阿里云百炼服务协议](https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20230728213935489/20230728213935489.html?spm=5176.28197581.0.0.16e829a4HTC9FE)》；
  - 体验中心历史对话最多保留 100 条，未登录或报错对话不保存。
- **第三方工具免责**：阿里云仅对百炼服务端本身负责，不支持第三方工具（如 Cursor、Windsurf 等）的安装、配置、调试或兼容性问题排查，亦不对其显示的 [Token](../concepts/token.md)/费用数据差异负责 [阿里云百炼平台售后服务范围说明 (raw/model-user-guide/support/after-sales-service-scope.md)](../../raw/model-user-guide/support/after-sales-service-scope.md)。
- **模型能力边界**：
  - 不支持结构化数据库（MySQL/Hive）原生对接（RDS 正在开发中）；
  - 不支持万相会员权益复用至百炼 API 调用；
  - 不支持为生成文本添加隐式标识。

## 来源文档

- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)
- [相关协议](../../raw/model-user-guide/support/related-agreements.md)


