# support

本页汇总阿里云百炼平台的支持资源，包括常见问题解答、售后服务范围与相关协议。开发者可在此快速定位计费、API/SDK 调用、模型训练等常见问题的解决方案，并了解技术支持的边界与服务条款。

## 常见问题速查

### 计费与账户

- **开通服务**：使用阿里云主账号或拥有 `AliyunBailianFullAccess` 权限的 RAM 账号登录控制台即可自动开通，无需手动操作。账户余额需 ≥ 0 元。
- **计费方式**：后付费按分钟级出账、按月结算；部分模型支持预付费（节省计划与资源包）。
- **万相会员**不适用于百炼 API 调用，两者计费体系独立。
- **关闭服务**：开通后暂不支持关闭，可通过删除 API-Key 阻止后续调用。

详细计费问题参见 [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) 中的"计费相关"章节。

### API/SDK 调用

| 问题 | 要点 |
|------|------|
| 错误码 `100004`（参数缺失） | 检查必填参数是否齐全、格式是否正确 |
| SDK 安装 | DashScope SDK 支持 Java 和 Python |
| Assistant API function call | 不支持依次调用两个本地函数，需创建两个 Assistant API 分别处理 |
| Assistant API memory | 当前暂不支持 memory 配置 |
| `doc_reference_type` 不生效 | 仅旧版应用生效；新版需在应用页面开启"展示回答来源"开关 |

> **注意**：`doc_reference_type` 参数的行为在新旧版本应用中存在差异。新版应用已将该功能迁移至控制台 UI 开关，API 参数设置将被忽略。

### 模型相关

- **千问系列语言支持**：14 种（中、英、阿拉伯、西班牙、法、葡萄牙、德、意大利、俄、日、韩、越南、泰、印度尼西亚语）。
- **图片训练**：已支持，qwen3-vl-plus 模型可进行微调训练。
- **结构化数据对接**（MySQL/Hive）：当前不支持，RDS 对接开发中。
- **训练后模型导出**：开源模型训练完成后不支持导出。
- **限流恢复**：等待时间取决于 RPS/RPM 配额。例如 120 RPM 下，超额请求约需等待不到 1 秒。
- **模型幻觉缓解**：选择更强模型、优化 [prompt](prompt.md)、使用 RAG、降低 `temperature`/`top_k`/`top_p` 参数、后处理验证。

更多模型训练与使用的问答详见 [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md) 中的"模型中心"和"模型幻觉问题"章节。

### CLI 相关

- Token Plan 需使用订阅 API Key 登录 `token-plan` Profile，普通 API Key 不会扣减 Token Plan 额度。
- 查看当前凭据：`bl auth status --output json`
- 切换 Profile：`bl config use --name token-plan`
- 控制台类命令（如 `app list`）需额外完成控制台登录（`bl auth login --console`）。

## 售后服务范围

根据 [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)，基础售后提供 **7×24** 电话（95187/400）、智能在线和标准工单支持。

### 支持范围内

- 百炼模型服务功能、架构咨询与最佳实践
- 百炼 API 及官方 SDK 故障诊断
- 控制台相关问题
- 阿里云账号、财务、合同及计费咨询
- 确认百炼 API 接口及服务端可用状态
- 基本连通性测试建议（如 curl 测试服务地址可达性）

### 支持范围外

- **第三方工具**（Grok Build、Windsurf、Cline、OpenClaw 等）的安装、部署、配置与运维
- 用户业务代码的编写、调试与实现
- 用户本地环境（内网、代理、VPN、防火墙等）导致的问题排查
- 第三方工具显示的 Token 数量/费用预估与阿里云计费数据的差异解释
- 其他云厂商产品或服务的配置与运维

> **注意**：第三方工具不构成阿里云的代理或联合服务主体。当问题经排查确认来源于非阿里云侧时，阿里云仅提供方向性建议并引导联系相应服务方。如需深度技术支持（业务代码指导、定制化集成），需另行订购付费增值服务或联系商务经理。

## 相关协议

使用前请阅读以下协议文件，完整列表见 [相关协议](../../raw/model-user-guide/support/related-agreements.md)：

| 协议 | 说明 |
|------|------|
| 阿里云百炼服务协议 | 平台整体服务条款，含数据处理与隐私安全条款 |
| 模型推理服务等级协议（SLA） | 推理服务可用性承诺 |
| 体验功能特别说明 | 体验中心功能的补充条款 |
| 开源模型协议条款说明 | 开源模型的使用许可 |
| 三方模型服务协议和使用条款清单 | 非阿里自研模型的第三方条款 |

## 联系方式

| 场景 | 渠道 |
|------|------|
| 业务合作 / 售前咨询 | 服务热线 **4008013260** 或官网售前咨询 |
| 产品使用问题 / 售后反馈 | 官网售后服务（智能在线 + 工单） |
| 深度技术支持 | 联系阿里云商务经理沟通定制化方案 |

## 来源文档

- [常见问题](../../raw/model-user-guide/support/faq-about-alibaba-cloud-model-studio.md)
- [相关协议](../../raw/model-user-guide/support/related-agreements.md)
- [阿里云百炼平台售后服务范围说明](../../raw/model-user-guide/support/after-sales-service-scope.md)


