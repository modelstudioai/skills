# security and compliance

阿里云百炼平台提供多层次的安全合规保障，涵盖基于业务空间的精细化权限管理、API Key 全生命周期防护、传输层加密与私网连接、以及符合中国法规要求的算法备案与内容安全护栏。开发者可通过配置最小权限原则、启用临时凭证及接入 AI 安全服务，构建安全可控的大模型应用体系。

## 1. 权限管理与身份控制

百炼采用“超级管理员-业务空间管理员-普通用户”的三级角色体系，以**业务空间**为最小权限隔离单元。不同地域的业务空间相互独立，即使默认空间也不跨地域共享 [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)。

*   **超级管理员**：拥有 `AliyunBailianFullAccess` 策略的主账号或 RAM 用户，可跨空间管理模型授权、限流、API Key 及全局设置。
*   **业务空间管理员**：仅能管理特定空间内的用户、页面权限及 API Key，无法修改模型调用限制或进行 OpenAPI 接口级授权。
*   **模型级控制**：超级管理员可在非默认业务空间中开启或关闭特定模型的调用、调优及部署权限，并设置请求数与 Token 限流。默认业务空间不支持此类精细化限制。

> **注意**：OpenAPI 接口权限目前不支持通过控制台直接分配给普通用户或空间管理员，需通过 RAM 策略在阿里云账号层面进行更底层的访问控制。

## 2. API Key 安全最佳实践

API Key 是调用服务的核心凭证，其安全管理应遵循“缩短暴露时间、收窄权限范围、配置预警止损”三大原则 [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)。

### 关键参数与使用方式
*   **临时 API Key**：适用于浏览器、移动端等不可信客户端场景。后端签发 `st-` 开头的临时 Key，默认有效期 60 秒（可设 1~1800 秒），继承长期 Key 权限但到期自动失效。
*   **IP 白名单**：创建或编辑 Key 时，可将权限设为“自定义”，限制仅允许特定公网 IP 或网段访问（最多 50 个）。经 NAT/代理调用时需填写实际出口 IP。
*   **模型范围限制**：自定义权限下可勾选该 Key 仅能调用的模型列表（最多 30 个），防止泄漏后被用于高成本模型。
*   **轮换机制**：长期 Key 应定期轮换。**2026 年 3 月 25 日及之后创建的 API Key 不会因归属 RAM 用户删除而级联删除**，必须手动清理 [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)。

### 泄漏排查流程
若怀疑 Key 泄漏，应立即重置或删除 Key 止损，并通过以下路径取证 [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)：
1.  **定位 Key**：在控制台查看 Key ID、归属账号及创建时间。
2.  **查用量**：在“模型用量”页面按 API Key 分组，对比历史基线锁定异常时段。
3.  **查日志**：利用审计日志（默认开启）查看调用来源、模型及状态码；若已开启推理日志，可追溯具体 Prompt/Response 内容。
4.  **查操作**：通过阿里云操作审计（ActionTrail）核对 Key 的创建、删除等管理事件。

## 3. 传输安全与网络隔离

为保障数据在传输过程中的机密性与完整性，百炼支持多种网络接入方案。

### 混合加密接入
对于敏感数据，可采用 AES+RSA 混合加密机制对请求体中的 `input` 字段进行加密 [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)。
*   **SDK 自动加密**：Java/Python SDK 中设置 `enableEncrypt(true)` 或 `enable_encryption=True`，SDK 自动获取 RSA 公钥、生成 AES 密钥并完成加解密 [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md)。
*   **HTTP 手动加密**：其他语言需先调用 `/api/v1/public-keys/latest` 获取公钥，自行实现 AES 加密 input 及 RSA 加密 AES 密钥，并在 Header `X-DashScope-EncryptionKey` 中传递密钥信息。

### 私网连接 (PrivateLink)
通过建立 VPC 与百炼之间的 PrivateLink，流量全程走阿里云内网，不经过公网 [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)。
*   **配置步骤**：在百炼控制台“网络配置”中添加私网连接 -> 关联业务空间 -> 获取私网域名 `{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com` -> 替换 API Base URL。
*   **适用场景**：高安全要求的企业内网环境，即使 Key 泄漏，外部攻击者也无法通过网络连通性发起调用。

### 安全存储业务空间
针对需要物理隔离数据存储的场景，可申请开通“安全存储业务空间”。该模式需配合反向终端节点、MSE 云原生网关及私有网络资源（OSS/ADB/ES）进行复杂配置，确保百炼平台仅在客户授权的 VPC 内读写数据 [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md)。

## 4. 内容安全与合规备案

### AI 安全护栏
百炼支持接入 AI 安全护栏服务，对输入输出内容进行涉黄、涉政、广告等违规检测 [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)。
*   **地域限制**：仅华北2（北京）地域可用。
*   **启用方式**：需在请求头添加 `X-DashScope-DataInspection: {"input":"cip","output":"cip"}`，或在业务空间级别开启开关。
*   **拦截表现**：检测到违规内容时，API 将返回 `data_inspection_failed` 错误码。

### 算法与大模型备案
根据《生成式人工智能服务管理暂行办法》，上架面向公众的应用需提供算法备案信息及合作协议 [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md)。
*   **备案查询**：开发者可在互联网信息服务算法备案系统查询千问、万相等模型的备案号（如千问：网信算备330110507206401230035号）[模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)。
*   **责任主体**：即使使用阿里云提供的模型及备案信息，应用开发者仍是法定“服务提供者”，需独立承担内容审核、数据安全及标识规范等义务。

## 5. 隐私保护与资质

阿里云百炼已通过 SOC 2 审计，承诺绝不将用户数据用于模型训练。所有数据传输均经过 AES-256 加密 [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)。根据法律法规要求，平台会存储模型与应用调用产生的数据，具体条款参见《阿里云百炼服务协议》。

## 来源文档

- [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/permission-management-overview)
- [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-prevention)
- [传输安全](../../raw/model-user-guide/security-and-compliance/transmission-security.md) · [官网](https://help.aliyun.com/zh/model-studio/transmission-security)
- [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/encrypted-access-to-model-inference)
- [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md) · [官网](https://help.aliyun.com/zh/model-studio/model-interface-aes-encryption)
- [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md) · [官网](https://help.aliyun.com/zh/model-studio/access-model-studio-through-privatelink)
- [私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md) · [官网](https://help.aliyun.com/zh/model-studio/secure-storage)
- [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-an-endpoint-and-initiate-a-connection)
- [安全合规](../../raw/model-user-guide/security-and-compliance.md) · [官网](https://help.aliyun.com/zh/model-studio/security-and-compliance)
- [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-resources-in-private-network)
- [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-mse)
- [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md) · [官网](https://help.aliyun.com/zh/model-studio/content-security)
- [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md) · [官网](https://help.aliyun.com/zh/model-studio/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model)
- [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/privacy-notice)
- [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-zone-ip)
- [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md) · [官网](https://help.aliyun.com/zh/model-studio/model-filing-information-publicity)
- [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-investigation)


