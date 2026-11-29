# security and compliance

阿里云百炼平台提供覆盖身份权限、传输加密、内容安全、模型合规与数据隐私的全栈安全能力，满足企业级AI应用在等保、GDPR及国内生成式AI监管框架下的核心要求。所有安全机制均深度集成于控制台与API，开发者可通过配置而非代码改造快速启用。

## 支持的模型/功能

- **AI安全护栏**：仅在北京地域（华北2）可用，支持文本与图片类模型的输入/输出内容检测，可拦截涉黄、涉政、广告等违规内容 [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)。  
- **加密传输**：支持RSA+AES混合加密，对`input`字段端到端加密，适用于敏感数据公网传输场景；DashScope SDK 提供开箱即用的 `enable_encryption=True` 配置 [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)。  
- **私网访问**：通过 PrivateLink 实现VPC内网直连，流量全程不经过公网；支持北京、上海、杭州、深圳、乌兰察布、张家口六地 [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)。  
- **安全存储业务空间**：面向高合规要求客户，支持在客户VPC内配置OSS/ADB/ES等私有存储资源，并通过MSE网关统一管控访问路径 [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md)。  
- **模型备案信息**：所有接入百炼的模型（含千问、万相、DeepSeek、Moonshot等16个主流模型）均完成国家网信办算法备案与大模型备案，备案号实时公示并可溯源至[互联网信息服务算法备案系统](https://beian.cac.gov.cn) [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)。

> **注意**：文档9与文档7描述的私网连接机制存在定位差异——文档9专指“安全存储业务空间”的反向终端节点（需手动创建并关联百炼安全存储服务），而文档7描述的是通用模型/API调用的PrivateLink正向连接（在百炼控制台网络配置中直接添加）。二者适用场景、控制台入口和网络流向均不同，不可混用。

## 关键参数

| 参数 | 说明 | 位置/约束 |
|------|------|-----------|
| `X-DashScope-DataInspection` | 启用AI安全护栏的请求头，值为JSON字符串 `{"input":"cip","output":"cip"}` | 必须显式设置，或通过[业务空间维度开关](../../raw/model-user-guide/security-and-compliance/content-security.md#h2-workspace-switch)全局启用 |
| `X-DashScope-EncryptionKey` | AES密钥经RSA公钥加密后的Base64编码值，由SDK自动注入 | HTTP调用需手动构造；SDK启用 `enable_encryption=True` 后自动处理 |
| `public_key_id` & `public_key` | 用于加密AES密钥的RSA公钥ID及对应值，通过 `/api/v1/public-keys/latest` 接口获取 | 公钥定期轮换，客户端应每次调用前获取最新公钥 [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md) |
| `expire_in_seconds` | 临时API Key有效期，取值范围1–1800秒，默认60秒 | 仅对通过OpenAPI签发的临时Key生效，且继承签发Key的全部权限 |

## 使用方式

- **权限隔离**：使用业务空间作为最小管理单元，超级管理员可在全局管理菜单中为各空间独立授权模型调用、调优与部署权限；普通用户仅能访问被分配的空间 [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)。  
- **凭证管理**：生产环境必须使用一业务一Key原则，配合IP白名单（最多50个）、模型范围限制（最多30个）及预算告警；前端场景强制使用后端签发的临时Key（st-开头），有效期按需设为最短必要时长。  
- **加密调用**：Python/Java SDK启用 `enable_encryption=True` 即可自动完成公钥获取、AES密钥生成、input加密与响应解密；HTTP调用需先调用 `/api/v1/public-keys/latest` 获取公钥，再手动实现混合加密流程。  
- **私网调用**：完成PrivateLink配置后，将API `base_url` 中的公网域名（如 `{WorkspaceId}.{RegionId}.maas.aliyuncs.com`）替换为私网域名（格式：`{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com`），无需修改业务逻辑。

## 限制和注意事项

- **地域限制**：AI安全护栏仅北京地域可用；私网连接支持地域以控制台下拉列表为准（当前6个）；安全存储业务空间仅限华北2（北京）开通 [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)。  
- **Key生命周期**：2026年3月25日后创建的API Key**不会因归属RAM用户被删除而级联失效**，必须单独重置或删除Key；临时Key到期自动作废，但无法提前撤销 [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)。  
- **日志追溯**：推理日志（含完整Prompt/Response）需**提前开启并投递至SLS**，开启前的历史调用无法追溯；审计日志默认开启，保留30天，可用于定位异常调用来源 [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)。  
- **合规责任边界**：阿里云提供模型备案号与合作协议模板，但应用/小程序开发者作为《生成式人工智能服务管理暂行办法》定义的“服务提供者”，须独立承担内容审核、用户保护、算法备案（如具舆论属性）等全部法定义务 [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md)。  
- **数据隐私承诺**：百炼绝不会将客户调用数据用于模型训练；所有传输数据默认经AES-256加密；平台已通过SOC 2 Type II无保留意见审计 [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)。

## 来源文档

- [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)
- [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)
- [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)
- [传输安全](../../raw/model-user-guide/security-and-compliance/transmission-security.md)
- [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md)
- [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)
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


