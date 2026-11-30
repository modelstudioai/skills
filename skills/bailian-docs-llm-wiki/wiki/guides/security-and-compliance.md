# security and compliance

阿里云百炼平台提供覆盖模型调用、数据传输、存储、内容安全及合规备案的全链路安全与合规能力，面向企业级开发者支持精细化权限控制、端到端加密、私网隔离、AI安全护栏及算法/大模型备案信息公示。所有能力均基于阿里云统一安全基座，并符合 SOC 2、《生成式人工智能服务管理暂行办法》等国内外主流标准与法规要求。

## 支持的模型/功能

- **模型级安全能力**：输入输出 AI 安全护栏（仅华北2北京地域可用）[输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)，支持对文本、图片类模型的请求/响应内容进行实时违规检测（涉政、涉黄、广告等）。
- **加密传输支持**：所有模型 API 均支持 AES-256 加密传输，通过 DashScope SDK 自动启用或 HTTP 手动集成 RSA 公钥加解密 [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)。
- **网络隔离方案**：
  - 公网调用默认启用 TLS 1.2+ 加密；
  - 私网连接（PrivateLink）支持 VPC 内直连百炼 API，流量全程不经过公网 [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)；
  - 安全存储业务空间支持 MSE 网关 + 反向终端节点 + 专有网络资源（OSS/ADB/ES）的全栈私有化部署 [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md)。
- **合规备案信息**：提供通义千问、万相等内置模型及第三方模型（智谱、DeepSeek、Moonshot 等）的算法备案号与大模型备案号公示，满足上架监管要求 [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)。

> **注意**：文档 14 明确指出 AI 安全护栏“仅华北2（北京）地域可用”，但文档 1 中超级管理员在全局管理菜单中提及“中国香港”地域也可开启该开关。该矛盾需以控制台实际功能为准——当前（2025年）仅北京地域支持，其他地域开关不可见或无效，应以 [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md) 为准。

## 关键参数

| 参数 | 说明 | 来源/约束 |
|------|------|-----------|
| `X-DashScope-DataInspection` | 启用 AI 安全护栏的请求头，值为 JSON 字符串，如 `{"input":"cip","output":"cip"}` | [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md) |
| `X-DashScope-EncryptionKey` | AES 密钥经 RSA 公钥加密后的 Base64 编码值，用于加密 `input` 字段 | [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) |
| `enable_encryption=True`（Python） / `enableEncrypt=true`（Java） | DashScope SDK 启用自动加密的布尔开关 | [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) |
| `expire_in_seconds` | 临时 API Key 有效期（秒），取值范围 1–1800，**默认 60 秒** | [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) |
| IP 白名单 | API Key 级别可配置最多 50 个 IPv4 地址或 CIDR 段，限制调用来源 | [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) |

## 使用方式

- **权限控制**：通过业务空间（Workspace）实现最小粒度隔离。超级管理员在全局管理菜单（如 [北京](https://bailian.console.aliyun.com/settings/workspace)）配置模型调用/训练/部署授权及限流；业务空间管理员仅管理本空间内用户与页面权限 [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)。
- **API Key 安全使用**：
  - 生产环境必须使用环境变量或密钥管理服务（KMS）注入 `DASHSCOPE_API_KEY`，禁止硬编码；
  - 客户端场景（Web/App）必须由后端签发短期 `st-` 开头的临时 Key，**继承签发 Key 的全部权限**，不可直接下发长期 Key [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)；
  - 为不同业务/环境分配独立 Key，并绑定专属业务空间以收窄影响面。
- **加密调用**：
  - Python/Java 开发者直接设置 SDK 的 `enable_encryption` 或 `enableEncrypt` 参数；
  - 其他语言需手动调用 `/api/v1/public-keys/latest` 接口获取 RSA 公钥，自行实现混合加密逻辑 [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md)。
- **私网访问**：
  - 在百炼控制台「设置 > 网络配置」开通 PrivateLink，关联目标 VPC 与可用区；
  - 在业务空间高级配置中绑定该私网连接；
  - 将 API 请求的 `base_url` 替换为生成的私网域名（格式：`{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com`）[通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)。

## 限制和注意事项

- **地域限制**：AI 安全护栏、部分私网连接功能（如安全存储业务空间）仅在北京地域可用；其他地域暂不支持，切勿依赖跨地域配置。
- **Key 生命周期**：2026 年 3 月 25 日起创建的 API Key **不会因归属 RAM 用户被删除而级联删除**，仍可继续调用。离岗回收时必须显式重置或删除 Key [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)。
- **日志追溯**：推理日志（含完整 Prompt/Response）需**提前开启并投递至 SLS**，开启前的历史调用无法追溯；审计日志默认开启但不含输入输出内容 [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)。
- **安全存储业务空间**：属于高权限定制化方案，需商务申请开通，且依赖华北2（北京）地域的特定可用区（G/H/L）与专有网络配置，不适用于通用业务空间 [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md)。
- **数据主权承诺**：阿里云明确声明“绝不会将您的数据用于模型训练”，所有传输数据默认 AES-256 加密，但调用日志与用量数据依协议存储于百炼平台 [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)。

## 来源文档

- [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)
- [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)
- [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)
- [传输安全](../../raw/model-user-guide/security-and-compliance/transmission-security.md)
- [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)
- [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md)
- [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)
- [私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md)
- [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md)
- [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md)
- [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md)
- [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md)
- [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)
- [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)
- [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md)
- [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)


