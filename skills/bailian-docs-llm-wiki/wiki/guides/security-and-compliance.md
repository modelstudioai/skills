# security and compliance

百炼平台提供端到端的安全与合规能力，覆盖模型调用、数据传输、访问控制及内容安全等关键环节，满足国内AI监管要求（如《生成式人工智能服务管理暂行办法》）和企业级安全治理需求。所有能力均通过统一API接口或控制台配置生效，无需额外部署。开发者需结合自身业务场景启用对应策略，并关注模型备案与应用备案的强制性要求。

## 支持的模型/功能

- **全量托管模型**（含Qwen系列、Qwen2系列、Qwen3系列及第三方接入模型）均默认启用输入输出 AI 安全护栏 [输入输出 AI 安全护栏](../../raw/security-and-compliance/content-security.md)  
- **私网访问**支持VPC内网直连调用，适用于对网络隔离有强要求的金融、政务类客户，配置入口见 [私网访问配置](../../raw/security-and-compliance/secure-storage.md)  
- **权限管理**基于RAM实现细粒度策略控制，支持按模型、项目、API Key维度授权，详见 [权限管理](../../raw/security-and-compliance/permission-management-overview.md)  

## 关键参数

- `enable_content_moderation`: 布尔值，控制是否启用输入/输出内容安全检测（默认 `true`），影响响应延迟与返回结构（可能插入 `moderation_result` 字段）  
- `vpc_endpoint`: 字符串，指定私网调用Endpoint（仅在开通VPC访问后生效），需与控制台中配置的VPC ID一致  
- `compliance_mode`: 枚举值（`standard` / `strict`），决定敏感词识别强度与拦截策略，`strict` 模式下将阻断高风险请求并返回 `400 Bad Request`  

## 使用方式

1. **启用内容安全**：在请求Header中添加 `X-Enable-Content-Moderation: true`，或在SDK初始化时设置 `enable_content_moderation=True`  
2. **私网调用**：使用VPC Endpoint替代公网Endpoint（如 `https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation` → `https://dashscope-vpc.aliyuncs.com/...`），并确保ECS实例已绑定对应VPC安全组  
3. **权限配置**：通过RAM策略声明 `dashscope:InvokeModel` 动作，并限制 `Resource` 为具体模型ARN（例如 `acs:dashscope:cn-shanghai:1234567890:model/qwen-max`）  

## 限制和注意事项

- 私网访问不支持跨地域调用，且仅限华东1（杭州）、华北2（北京）、华南1（深圳）三地可用区 [私网访问配置](../../raw/security-and-compliance/secure-storage.md)  
- `compliance_mode=strict` 下，部分合法但含模糊语义的请求（如医疗建议类泛化表述）可能被误拦截，建议灰度验证后上线  
- > **注意**：原始文档中 [传输安全](../../raw/security-and-compliance/transmission-security.md) 提到“默认启用TLS 1.2+”，但实际API网关当前强制要求TLS 1.3，旧客户端需升级；该信息已在最新控制台文档中修正。  
- 模型备案信息与应用合规备案为独立流程，二者不可互相替代：模型备案由百炼平台完成，而AI应用上线前必须单独完成 [应用合规备案](../../raw/security-and-compliance/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model.md)

## 来源文档

- [安全合规](../../raw/model-user-guide/security-and-compliance.md)


