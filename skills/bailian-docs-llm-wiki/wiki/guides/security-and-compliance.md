# security and compliance

阿里云百炼平台提供多层次的安全合规能力，涵盖基于业务空间的精细化权限管理、API Key 全生命周期防护、传输层加密与私网连接，以及符合国内法规要求的模型备案与应用上架指引。开发者可通过配置安全护栏、预算告警及审计日志，构建从身份认证到数据流转的完整安全闭环。

## 1. 权限管理与身份控制

百炼采用“业务空间”作为最小权限管理单元，支持跨地域的多组织架构需求。权限体系分为超级管理员、业务空间管理员和普通用户三种角色，详见 [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)。

*   **超级管理员**：拥有 `AliyunBailianFullAccess` 策略的主账号或 RAM 用户，可跨空间管理模型授权、限流、API Key 及全局设置。
*   **业务空间管理员**：仅能管理特定空间内的用户权限和资源，无法修改模型调用限制或进行 OpenAPI 接口权限配置。
*   **普通用户**：根据分配权限访问被授权的空间、页面及资源。

> **注意**：默认业务空间无法设置模型调用限制和限流，该空间部署范围内的所有模型均可调用且共享账号级总配额。如需精细化控制，必须创建非默认业务空间。

## 2. API Key 安全最佳实践

API Key 是调用服务的核心凭证，需遵循“最小权限”与“定期轮换”原则。具体防泄漏措施参见 [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)。

### 关键参数与使用方式
*   **临时 API Key**：适用于浏览器、移动端等不可信环境。通过后端签发短有效期（默认 60 秒，最长 1800 秒）的 `st-` 前缀 Key，继承长期 Key 权限但到期自动失效。
*   **IP 白名单**：在创建或编辑 Key 时开启自定义权限，最多配置 50 个公网出口 IP。经 NAT 或代理调用时，需填写百炼实际看到的公网 IP。
*   **模型范围限制**：单个 Key 最多授权调用 30 个模型，防止泄漏后被用于高成本模型。
*   **预算告警**：为 Key 设置月度预算阈值，开启“达到预算后立即停止”可在耗尽时返回 429 错误（存在生效延迟）。

### 限制与注意事项
*   **硬编码禁止**：严禁将 Key 写入代码仓库、前端脚本或公开文档。生产环境应使用密钥管理服务（KMS）或环境变量注入。
*   **轮换机制**：新 Key 不会自动继承旧 Key 的权限与预算配置，需重新设置。2026 年 3 月 25 日后创建的 Key，删除归属 RAM 用户不会级联删除 Key，需单独回收。
*   **泄漏排查**：若发现异常，应立即重置或删除 Key，并通过模型用量、审计日志及操作审计（ActionTrail）定位异常时段与来源，流程参见 [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)。

## 3. 传输安全与网络隔离

为保障数据在传输过程中的机密性与完整性，百炼支持应用层加密与网络层私网连接两种方案。

### 应用层加密 (AES + RSA)
针对敏感信息，可对请求体中的 `input` 字段进行混合加密。DashScope SDK 已封装此逻辑，只需设置 `enableEncrypt(true)` (Java) 或 `enable_encryption=True` (Python) 即可自动完成 AES 密钥生成、RSA 公钥获取及加解密处理，详见 [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)。

*   **前提条件**：需安装最新版 DashScope SDK。
*   **限制**：SDK 自动加密模式不支持自定义密钥；其他语言需手动调用 `/api/v1/public-keys/latest` 获取公钥并实现加解密逻辑。

### 私网连接 (PrivateLink)
对于高安全要求场景，建议在 VPC 与百炼之间建立 PrivateLink，使流量全程走阿里云内网，避免公网暴露风险。配置步骤包括添加终端节点、关联业务空间及获取私网域名 `{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com`，详见 [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)。

*   **地域支持**：北京控制台支持上海、杭州、深圳等地域的 VPC 私网接入；新加坡控制台支持弗吉尼亚等地域。
*   **安全组配置**：需确保安全组入方向允许 443 (HTTPS) 端口访问。

## 4. 内容安全与 AI 护栏

百炼支持接入 AI 安全护栏服务，对输入输出内容进行涉黄、涉政、广告等违规检测。该功能目前仅华北2（北京）地域可用，详见 [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)。

*   **启用方式**：需在控制台开通服务并授权，然后在 API 请求头中添加 `X-DashScope-DataInspection: {"input":"cip","output":"cip"}`。
*   **拦截行为**：检测到违规内容时，API 将返回 `data_inspection_failed` 错误码，阻断后续推理。

## 5. 合规资质与备案指引

### 模型备案信息
百炼平台公示了所接入大模型的算法备案号与大模型备案号，供开发者查询。例如千问模型的算法备案号为 `网信算备330110507206401230035号`，详见 [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)。

### 应用上架合规
开发者将接入百炼模型的应用上架至应用市场时，需根据《生成式人工智能服务管理暂行办法》履行备案义务。典型场景包括：
1.  **C端非舆论属性**：需提供算法备案信息及与阿里云的合作协议。
2.  **C端舆论属性**：除上述材料外，还需自主完成安全评估报告及算法备案。
3.  **企业内部使用**：虽不直接适用公众服务备案要求，但仍需关注内部数据安全合规。

具体申请流程及材料获取方法参见 [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md)。

### 隐私保护承诺
阿里云百炼已通过 SOC 2 审计，承诺绝不将用户数据用于模型训练。数据传输过程中采用 AES-256 标准加密，相关条款详见 [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)。

## 来源文档

- [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/permission-management-overview)
- [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-prevention)
- [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-investigation)
- [传输安全](../../raw/model-user-guide/security-and-compliance/transmission-security.md) · [官网](https://help.aliyun.com/zh/model-studio/transmission-security)
- [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/encrypted-access-to-model-inference)
- [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md) · [官网](https://help.aliyun.com/zh/model-studio/model-interface-aes-encryption)
- [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md) · [官网](https://help.aliyun.com/zh/model-studio/access-model-studio-through-privatelink)
- [私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md) · [官网](https://help.aliyun.com/zh/model-studio/secure-storage)
- [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-an-endpoint-and-initiate-a-connection)
- [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-zone-ip)
- [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-resources-in-private-network)
- [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-mse)
- [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md) · [官网](https://help.aliyun.com/zh/model-studio/content-security)
- [安全合规](../../raw/model-user-guide/security-and-compliance.md) · [官网](https://help.aliyun.com/zh/model-studio/security-and-compliance)
- [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md) · [官网](https://help.aliyun.com/zh/model-studio/model-filing-information-publicity)
- [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md) · [官网](https://help.aliyun.com/zh/model-studio/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model)
- [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/privacy-notice)


