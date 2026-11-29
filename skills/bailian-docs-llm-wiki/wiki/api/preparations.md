# preparations

`preparations` 是调用百炼平台模型 API 前必需完成的基础配置步骤，涵盖身份认证、环境准备和请求基础设施设置。开发者需正确获取并管理 API Key，选择适配的 SDK 版本，并确认 Base URL 等网络参数。所有操作均以安全、可复现和符合当前版本规范为前提。

## 支持的模型/功能

本阶段不直接涉及具体模型调用，但为后续所有模型（如 `qwen-max`、`qwen-plus`、`qwen-turbo` 及多模态模型）的 API 调用提供统一接入能力。SDK 封装覆盖同步/异步调用、流式响应、重试与超时控制等通用功能。历史 SDK 1.x 的用法已逐步弃用，新项目应优先参考 [SDK Expert](../../raw/preparations/dashscope-sdk-expert.md) 文档。

## 关键参数

- `api_key`：必填，用于身份鉴权，须通过 [获取与配置 API Key](../../raw/preparations/get-api-key.md) 流程生成并妥善保管  
- `base_url`：可选，用于私有化部署或调试场景，默认值由 SDK 内置；完整列表见 [Base URL总览](../../raw/preparations/base-url.md)  
- `timeout` / `max_retries`：建议显式设置，避免因网络波动导致静默失败  

> **注意**：部分旧版文档（如 [SDK 1.x 历史用法参考](../../raw/preparations/dashscope-1x-legacy-reference.md)）中 `dashscope.api_key` 的全局赋值方式已被废弃，当前 SDK（2.x+）要求通过 `DashScopeAPIKeyAuth(api_key=...)` 或构造函数参数传入，否则将触发鉴权错误。

## 使用方式

1. 安装最新 SDK：`pip install dashscope`（确保 ≥ 2.0.0）  
2. 获取并配置 API Key（推荐使用环境变量 `DASHSCOPE_API_KEY`）  
3. 初始化客户端（如 `dashscope.Generation()` 或 `dashscope.MultiModalConversation()`），传入必要参数  
4. 发起请求（支持 `call()`、`async_call()`、`stream()` 等模式）  

详细安装指引参见 [安装SDK](../../raw/preparations/install-sdk.md)。

## 限制和注意事项

- 单个 API Key 默认受速率限制（QPS/TPM），超出将返回 `429 Too Many Requests` 错误，具体策略见 [错误码](../../raw/preparations/error-code.md)  
- API Key 不可跨区域复用（如中国站 key 无法用于国际站），且不支持子账号继承主账号密钥权限  
- 本地调试时若遇到 `ConnectionError`，需首先验证 `base_url` 是否匹配目标环境（例如国际站应使用 `https://api.dashscope.ai/v1`）  
- 所有敏感凭证严禁硬编码或提交至代码仓库，生产环境应通过密钥管理系统注入

## 来源文档

- [使用 API](../../raw/model-api-reference/preparations.md)


