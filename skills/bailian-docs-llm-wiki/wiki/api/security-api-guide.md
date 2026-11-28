# security api guide

Security API 是百炼平台提供的安全能力调用接口，用于集成敏感信息识别、内容风险检测、策略执行与告警管理等核心安全功能。开发者可通过 RESTful 接口对接平台内置的多模态安全模型，实现对文本、图像等内容的实时风险评估与防护控制。该 API 需配合平台统一认证机制使用，适用于内容审核、合规检查及自动化风控等场景。

## 支持的模型/功能

- **文本安全检测**：支持 PII（个人身份信息）、涉政、暴恐、色情、违禁品等 12 类敏感内容识别，底层调用 `security-text-v1` 模型  
- **图像安全检测**：支持 OCR 文本提取 + 多维度视觉语义分析，调用 `security-image-v2` 模型，可识别违规图文、水印篡改、不良场景等  
- **策略联动能力**：支持通过 [防护概况](../../raw/security-api-guide/security-api-protection-overview.md) 和 [策略与告警](../../raw/security-api-guide/security-api-policies.md) 接口动态配置响应动作（如拦截、脱敏、打标）  

> **注意**：原始文档中 `security-image-v2` 的输入尺寸限制在 4096×4096 像素内，但 [概览](../../raw/security-api-guide/security-api-overview.md) 中示例请求未体现该约束，实际调用时需主动缩放或裁剪，否则返回 `400 Bad Request`。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `input` | object | 是 | 内容输入对象，含 `text`（string）或 `image_url`（string）字段；二者不可同时为空 |
| `risk_level` | string | 否 | 风险阈值，取值 `low`/`medium`/`high`，默认 `medium`；影响检测灵敏度与召回率平衡 |
| `policy_id` | string | 否 | 关联策略 ID，若指定则强制应用该策略的处置规则（覆盖账户级默认策略） |
| `trace_id` | string | 否 | 用于链路追踪的唯一标识，建议由客户端生成并透传 |

## 使用方式

1. **认证**：所有请求需携带 `Authorization: Bearer <access_token>`，[Token](../concepts/token.md) 通过 OAuth2.0 获取，详见 [认证](../../raw/security-api-guide/security-api-authentication.md)  
2. **请求示例**（文本检测）：
   ```bash
   curl -X POST https://dashscope.aliyuncs.com/api/v1/security/detect \
     -H "Authorization: Bearer sk-xxx" \
     -H "Content-Type: application/json" \
     -d '{
           "input": {"text": "我的身份证号是11010119900307299X"},
           "risk_level": "high",
           "policy_id": "pol-abc123"
         }'
   ```
3. **响应结构**：统一返回 `result` 字段，含 `risk_score`（0.0–1.0）、`categories`（命中风险类型列表）、`actions`（触发的处置动作）

## 限制和注意事项

- 单次请求最大文本长度为 65536 字符；图像 URL 必须可公开访问且响应头含 `Content-Type`（如 `image/jpeg`）  
- QPS 限制：免费版 5 次/秒，企业版按配额调整，超限返回 `429 Too Many Requests`  
- 图像检测不支持 Base64 直传，仅接受公网可访问 URL —— 此要求在 [错误码](../../raw/security-api-guide/security-api-errors.md) 中明确列出，但部分旧版 SDK 示例仍包含 base64 兼容逻辑，已过时，请勿参考  
- 所有检测结果不含人工复核结论，仅作为机器判断输出，最终业务决策需结合上下文自主判定

## 来源文档

- [Security API](../../raw/application-api-reference/security-api-guide.md)


