# security and compliance

百炼平台提供端到端的安全与合规能力，覆盖模型调用、数据传输、访问控制及内容安全等关键环节，满足国内AI监管要求（如《生成式人工智能服务管理暂行办法》）和企业级数据治理需求。所有能力均通过统一API接口或控制台配置生效，无需额外部署。开发者需结合自身业务场景选择并启用对应策略。

## 支持的模型/功能

以下安全与合规能力适用于全部百炼托管模型（含Qwen系列、Qwen-VL、Qwen-Audio等）及自定义微调模型，但**不适用于用户上传的私有推理容器（BYOC）**。核心功能包括：  
- 权限管理（RBAC细粒度策略）  
- TLS 1.2+ 传输加密与双向mTLS可选支持  
- 私网VPC内访问隔离（需在[私网访问配置](../../raw/security-and-compliance/secure-storage.md)中启用）  
- 输入/输出实时AI安全护栏（基于规则+模型双引擎）  
- 模型备案信息自动同步与公示（参见[模型备案信息公示](../../raw/security-and-compliance/model-filing-information-publicity.md)）  
- AI应用上线前合规备案引导（详见[应用合规备案](../../raw/security-and-compliance/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model.md)）

> **注意**：原始文档中将“私网访问配置”归类在 `secure-storage.md` 文件下，但该路径实际描述的是存储加密而非网络隔离；正确配置入口应为控制台「网络与安全」→「私网接入」，此为文档命名歧义，建议以控制台实际路径为准。

## 关键参数

调用API时可通过请求头或参数启用部分安全策略：  
- `X-Bailian-Security-Policy: strict`：触发输入清洗+输出重写双模式（默认为`basic`）  
- `X-Bailian-Private-Access: true`：强制走私网通道（需提前完成[私网访问配置](../../raw/security-and-compliance/secure-storage.md)）  
- `enable_content_moderation=true`：显式开启内容安全护栏（默认关闭，仅对`/v1/chat/completions`等支持）  
- `compliance_mode=app_filing`：启用应用备案校验流程（需已提交备案号）

## 使用方式

1. **控制台配置**：进入「安全中心」→「合规策略」，勾选启用项并保存；权限策略需在「访问控制（RAM）」中单独配置。  
2. **API调用**：在请求头中添加上述关键参数，或在请求体中传入`extra_parameters`对象（如OpenAI兼容接口）。  
3. **备案操作**：模型备案由平台自动完成；应用备案需开发者在「AI应用管理」中填写备案信息并提交审核，审核依据见[应用合规备案](../../raw/security-and-compliance/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model.md)。

## 限制和注意事项

- 安全护栏对非文本模态（如图像base64输入）仅做元数据扫描，不执行像素级检测。  
- 私网访问配置生效后，公网Endpoint将拒绝新连接（已有长连接可维持至超时），切换前需确认客户端DNS缓存已刷新。  
- 启用`X-Bailian-Security-Policy: strict`会导致平均延迟增加80–120ms，高并发场景建议压测验证。  
- 所有日志审计保留周期为90天，超出后自动清除；如需长期留存，请对接[合规资质与隐私说明](../../raw/security-and-compliance/privacy-notice.md)中声明的日志导出API。

## 来源文档

- [安全合规](../../raw/model-user-guide/security-and-compliance.md)


