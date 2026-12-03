# support

阿里云百炼平台的 `support` 模块涵盖服务开通、计费、API/SDK 使用、故障排查、法律协议及售后服务等全链路支持能力。本文档面向开发者，系统梳理核心支持范围、关键约束与实操要点，帮助快速定位问题并获取有效支持。所有信息均基于官方最新文档整理，矛盾处已明确标注。

## 支持的模型/功能

- **模型覆盖**：支持千问系列（Qwen-Max、Qwen-Plus、Qwen3.5-Flash、Qwen3-VL-Plus 等）、多模态模型及部分三方模型；Qwen3-VL-Plus 已支持图片训练微调 [常见问题 (raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。
- **核心功能支持**：
  - Completion API 与 Assistant API 调用；
  - RAG（[检索增强生成](../concepts/rag.md)）与插件/MCP 集成；
  - CLI 工具（`bl` 命令行）的鉴权、模型调用与 Profile 管理；
  - 控制台体验中心、应用管理、业务空间权限隔离；
  - Token Plan 订阅资源包使用（需显式切换 Profile）。
- **不支持的功能**：
  - Assistant API 不支持连续调用多个本地函数（需拆分为多个 Assistant 实例）；
  - 当前不支持 memory 配置；
  - 不支持直接对接 MySQL/Hive 等结构化数据库（RDS 对接开发中）；
  - 万相会员权益**不适用于百炼 API 调用** [常见问题 (raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。

> **注意**：文档 1 中第 17 条称 `qwen-plus-latest` 属于 Qwen3 系列，而文档 1 第 6 条对比 `qwen3.5-flash` 与 `qwen-max` 时隐含将 `qwen3.5` 视为独立系列。二者表述存在术语不一致风险——实际应以控制台模型市场或 [模型介绍](https://help.aliyun.com/zh/model-studio/tongyi-qianwen) 页面的官方命名为准，避免依赖版本后缀字面推断继承关系。

## 关键参数

- **必填参数**：`AppId`、`Prompt`（Completion API），`Authorization: Bearer <API-Key>`（全局 Header）；
- **`doc_reference_type`**：仅在旧版应用中生效；新版需在控制台应用配置中开启「展示回答来源」开关，否则该参数无效；
- **限流相关**：RPS/RPM 由配额决定，触发限流后等待时间 ≈ `1 / RPM × 60 − 已耗时`（例如 120 RPM 下，0.2 秒内发完 2 次请求，则第 3 次需等待约 0.8 秒）；
- **降低幻觉参数**：调低 `temperature`、`top_k`、`top_p` 可提升输出稳定性；`max_tokens` 过高可能诱发冗余捏造；
- **CLI Profile 切换**：`bl config use --name token-plan` 才能启用 Token Plan 扣减，`default` Profile 不生效 [常见问题 (raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)。

## 使用方式

- **服务开通**：无需手动开通，主账号或具备 `AliyunBailianFullAccess` 权限的 RAM 账号登录控制台即自动启用（需完成实名认证）；
- **API 调用**：
  - 使用 `curl` 或 SDK 发送 JSON 请求至 `https://bailian.aliyuncs.com/v2/app/completions`；
  - Python/Java SDK 安装详见 [安装SDK](../../model-api-reference/preparations/install-sdk.md)；
  - 错误码解析参考 [错误码](../../model-api-reference/preparations/error-code.md)；
- **CLI 使用**：
  - 登录 `token-plan` Profile 后方可使用 Token Plan：`bl auth login --config token-plan --api-key <sk-sp-Key>`；
  - 查看当前凭据：`bl auth status --output json`；
- **售后接入**：
  - 技术问题：通过 [官网-售后服务](https://smartservice.console.aliyun.com/service/robot-chat) 提交工单；
  - 业务合作：拨打 4008013260 或使用 [售前咨询](https://smartservice.console.aliyun.com/service/pre-sales-chat)；
  - 法律协议查阅：[相关协议](../../raw/model-user-guide/support/related-agreements.md) 提供全部 SLA、服务协议与隐私政策链接。

## 限制和注意事项

- **数据与安全**：
  - 百炼**不会将用户数据用于模型训练**，传输全程 AES-256 加密；
  - 根据法规要求，调用日志与对话记录会被存储，具体条款见 [《阿里云百炼服务协议》](https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20230728213935489/20230728213935489.html?spm=5176.2020520104.0.0.52a63a98OYNqWq)；
  - 控制台体验中心最多保留 **100 条历史对话**，未登录或报错对话不保存。
- **计费与账户**：
  - 后付费按分钟出账、按月结算；
  - 账户余额必须 ≥ 0 元才能开通服务；
  - 万相会员与百炼计费体系完全独立，不可互通。
- **第三方工具支持边界**（依据 [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)）：
  - ✅ 支持：API 可达性测试、官方 SDK 示例、调用明细核查；
  - ❌ 不支持：第三方工具（如 Cursor、Windsurf）的安装/配置/排障、用户本地网络/代理/防火墙问题、业务代码编写、非阿里云侧服务运维。
- **模型能力限制**：
  - 不支持添加隐式标识（如水印）；
  - 不支持导出自定义训练模型；
  - 不提供官方手机 App，仅 Web 控制台访问。

## 来源文档

- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)
- [相关协议](../../raw/model-user-guide/support/related-agreements.md)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)


