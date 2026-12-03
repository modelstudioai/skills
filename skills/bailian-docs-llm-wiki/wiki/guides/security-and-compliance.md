# security and compliance

阿里云百炼平台提供覆盖模型调用、数据传输、存储、内容安全及合规备案的全链路安全与合规能力，满足企业级数据保护、权限隔离、审计溯源与监管要求。所有功能均基于阿里云统一安全基座构建，并通过 SOC 2 等国际权威认证。

## 支持的模型/功能

- **AI 安全护栏**：支持对输入（Prompt）与输出（Response）进行实时内容检测，识别涉黄、涉政、广告等高风险内容，**仅华北2（北京）地域可用**，其他地域暂不支持 [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)。
- **加密传输**：支持对 `input` 字段启用 AES-256 对称加密，密钥通过平台托管的 RSA 公钥加密传输，SDK 提供开箱即用的自动加解密能力（Java/Python），HTTP 调用需手动管理密钥 [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)。
- **私网访问**：支持两种私网方案：
  - **PrivateLink 终端节点**：适用于标准业务空间，通过 VPC 内网直连百炼 API，流量全程不经过公网 [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)；
  - **安全存储业务空间**：专为高敏感场景设计，需配置反向终端节点、MSE 网关、OSS/ADB/ES 等专属后端资源，实现网络与数据存储双隔离 [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md)。
- **模型备案信息**：提供所接入大模型（如千问、万相、DeepSeek 等）的算法备案号与大模型备案号，支持开发者用于应用上架合规申报 [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)。

> **注意**：文档 13 与文档 15 均指出 AI 安全护栏“仅北京地域可用”，但文档 13 的说明位于“配置 AI 安全护栏服务”章节，而文档 15 在“背景及法规依据”中未限定地域；实际功能部署严格遵循文档 13 的地域约束，其他地域控制台无该开关入口。

## 关键参数

| 参数 | 位置 | 说明 | 示例值 |
|------|------|------|--------|
| `X-DashScope-DataInspection` | 请求 Header | 启用 AI 安全护栏，JSON 字符串格式，指定 input/output 检测策略 | `{"input":"cip","output":"cip"}` |
| `X-DashScope-EncryptionKey` | 请求 Header | 加密请求体时，封装 AES 密钥的 Base64 编码值（由 SDK 自动注入） | `eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...` |
| `enable_encryption=True` | DashScope SDK 参数 | Python/Java SDK 中启用端到端加密的布尔开关 | `True` |
| `expire_in_seconds` | 临时 API Key 创建接口参数 | 控制临时 Key 有效期（1–1800 秒），默认 60 秒 | `300` |
| IP 白名单 | API Key 权限配置页 | 最多配置 50 个 IPv4 地址或 CIDR 网段，限制调用来源 | `203.208.60.0/24`, `192.168.1.100` |

## 使用方式

### 1. 权限与凭证管理
- 使用**超级管理员**（主账号或拥有 `AliyunBailianFullAccess` 策略的 RAM 用户）在全局管理菜单中创建业务空间、分配模型调用/训练/部署权限，并设置跨空间限流 [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)。
- 为不同环境（生产/测试/调试）创建独立 API Key，归属非默认业务空间以实现权限与成本隔离；生产环境 Key 必须配置 IP 白名单与模型范围限制。
- 客户端场景（如 Web/Mobile）禁止嵌入长期 Key，应由可信后端调用 OpenAPI 签发 `st-` 开头的临时 Key，有效期按需设为最短必要时长。

### 2. 加密与私网接入
- **SDK 方式（推荐）**：安装 `dashscope>=2.0.1`，调用时设置 `enable_encryption=True`，SDK 自动获取 RSA 公钥、生成 AES 密钥并完成加解密。
- **HTTP 方式**：先调用 `/api/v1/public-keys/latest` 接口获取最新公钥，再用其加密 AES 密钥，将加密后的 `input` 和密钥放入 Header。
- **PrivateLink**：在百炼控制台「网络配置」开通私网连接 → 关联目标业务空间 → 替换 API 请求中的 `base_url` 为生成的私网域名（格式：`{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com`）。

### 3. 安全护栏启用
- 在北京地域业务空间中，于「安全管理」页面完成 AI 安全护栏服务开通与授权。
- 调用时在 Header 中添加 `X-DashScope-DataInspection`，或在业务空间维度统一开启开关（控制台路径：业务空间 > 高级配置 > AI 安全护栏）。

## 限制和注意事项

- **地域限制**：AI 安全护栏、部分私网连接支持地域（如 PrivateLink 新加坡仅支持新加坡/弗吉尼亚）、模型备案信息查询均受地域约束，跨地域资源不可互通。
- **API Key 生命周期**：2026 年 3 月 25 日起创建的 Key **不会因归属 RAM 用户被删除而级联失效**，必须显式重置或删除 Key 本身 [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)。
- **推理日志不可追溯**：推理日志（含完整 Prompt/Response）需**提前开启并投递至 SLS**，开启前的历史调用无法补录，审计日志仅含元数据（无内容） [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)。
- **临时 Key 权限继承**：临时 Key 继承签发它的长期 Key 的全部权限，若需更小权限，必须先收窄长期 Key 的模型/IP 范围，再签发。
- **安全存储空间依赖强耦合**：OSS Bucket 若被释放，将导致安全存储业务空间**永久不可用且无法恢复**，必须重建 [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md)。
- **数据主权承诺**：百炼**绝不会将您的输入数据用于模型训练**，所有传输数据默认使用 AES-256 加密，符合 SOC 2 保密性要求 [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)。

## 来源文档

- [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)
- [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)
- [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)
- [传输安全](../../raw/model-user-guide/security-and-compliance/transmission-security.md)
- [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)
- [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md)
- [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)
- [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md)
- [私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md)
- [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md)
- [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md)
- [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md)
- [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)
- [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)
- [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md)
- [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)


