# security and compliance

阿里云百炼平台提供覆盖身份权限、传输加密、内容安全、模型合规与数据隐私的全栈安全能力，满足企业级AI服务在等保、GDPR及《生成式人工智能服务管理暂行办法》等监管框架下的核心要求。所有安全机制均深度集成于控制台与API，开发者可通过配置化方式快速启用，无需改造业务逻辑。

## 支持的模型/功能

- **AI 安全护栏**：仅在北京地域可用，支持文本与图片类模型的输入/输出内容实时检测（涉政、涉黄、广告等），需通过请求头 `X-DashScope-DataInspection` 或业务空间开关启用 [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)。
- **加密传输**：支持对 `input` 字段端到端AES-256加密，使用平台托管RSA公钥完成密钥交换，SDK（Java/Python）提供开箱即用的 `enable_encryption=True` 接口 [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)。
- **私网访问**：支持通过 PrivateLink 建立VPC到百炼的内网通道，流量全程不经过公网；同时支持“安全存储业务空间”专属架构，将OSS/ADB/ES等后端资源完全隔离在客户私有网络内 [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)。
- **模型备案**：所有上架模型均完成国家网信办算法备案与大模型备案，备案号公示可查，涵盖千问、万相、DeepSeek、Moonshot等16+模型 [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)。

> **注意**：文档9与文档10中描述的“安全存储业务空间”配置流程（如反向终端节点、MSE网关）与文档7的通用PrivateLink方案存在架构差异：前者为定制化高隔离场景（需商务开通），后者为标准VPC直连方案。开发者应根据实际安全等级需求选择，二者不可混用。

## 关键参数

| 参数 | 说明 | 取值示例 | 文档依据 |
|------|------|----------|----------|
| `X-DashScope-DataInspection` | 启用AI安全护栏的请求头，JSON字符串格式 | `{"input":"cip","output":"cip"}` | [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md) |
| `enable_encryption` | SDK加密开关（Python/Java） | `True` / `true` | [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) |
| `expire_in_seconds` | 临时API Key有效期（秒） | `60`（1~1800） | [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) |
| `X-DashScope-EncryptionKey` | 手动加密时携带AES密钥的请求头 | Base64编码的密钥 | [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) |

## 使用方式

### 权限与凭证管理
- 使用**超级管理员**（主账号或拥有 `AliyunBailianFullAccess` 策略的RAM用户）统一管理多业务空间的模型授权、限流与API Key；业务空间管理员仅能管理本空间内用户与页面权限 [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)。
- 生产环境必须使用**一业务一Key**原则：为不同应用、环境（生产/测试）分配独立API Key，并绑定至非默认业务空间，实现权限与成本隔离。
- 敏感场景强制启用**临时API Key**（`st-`前缀），由后端用长期Key调用OpenAPI签发，有效期严格按需设置（≤1800秒），避免前端硬编码凭证。

### 加密与网络配置
- **SDK调用**：直接设置 `enable_encryption=True`（Python）或 `.enableEncrypt(true)`（Java），SDK自动获取RSA公钥、生成AES密钥并加解密 [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md)。
- **HTTP调用**：先调用 `/api/v1/public-keys/latest` 获取公钥，再用该公钥加密AES密钥，最后将加密后的`input`和密钥头一并发送。
- **私网访问**：在百炼控制台「网络配置」中添加PrivateLink，关联目标业务空间，获取私网域名（格式：`{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com`），替换原公网base_url后调用 [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)。

## 限制和注意事项

- **地域限制**：AI安全护栏仅北京地域可用；PrivateLink支持北京、上海、杭州等6个地域，但“安全存储业务空间”仅限北京（华北2）[输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)。
- **Key生命周期**：2026年3月25日后创建的API Key**不会因归属RAM用户被删除而级联失效**，必须显式重置或删除Key本身 [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)。
- **日志追溯**：推理日志（含完整Prompt/Response）需**提前开启**并投递至SLS，开启前的历史调用无法追溯；审计日志默认开启，但不含输入输出内容 [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)。
- **数据隐私承诺**：百炼**绝不会将您的调用数据用于模型训练**，所有传输数据默认经AES-256加密；但模型调用产生的日志与用量数据会按《服务协议》存储 [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)。
- **备案责任主体**：使用百炼接入大模型的应用/小程序，其开发者是《生成式人工智能服务管理暂行办法》定义的“服务提供者”，须独立承担内容审核、用户保护等法定义务，阿里云仅提供算法备案信息与合作协议支持 [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md)。

## 来源文档

- [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)
- [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)
- [传输安全](../../raw/model-user-guide/security-and-compliance/transmission-security.md)
- [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)
- [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)
- [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md)
- [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)
- [私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md)
- [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md)
- [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md)
- [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md)
- [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md)
- [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)
- [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)
- [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md)
- [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)


