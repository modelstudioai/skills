# preparations

`preparations` 是调用百炼平台模型 API 前必需完成的基础配置步骤，涵盖身份认证、环境准备和请求基础设施设置。开发者需依次完成 API Key 获取、SDK 安装与初始化、Base URL 配置等环节，方可发起合法请求。所有操作均需严格遵循 [使用 API (raw/model-api-reference/preparations.md)](../../raw/model-api-reference/preparations.md) 中定义的流程规范。

## 支持的模型/功能

当前 `preparations` 流程适用于全部百炼平台公开模型（如 qwen-max、qwen-plus、qwen-turbo）及配套能力（文本生成、多模态推理、Function Calling 等）。不区分模型类型，统一采用相同的认证与传输层配置机制。SDK 封装已覆盖全部模型的通用请求结构，详见 [SDK Expert (raw/preparations/dashscope-sdk-expert.md)](../../raw/preparations/dashscope-sdk-expert.md)。

## 关键参数

- `api_key`：必填，用于服务端鉴权，须通过控制台申请并安全存储  
- `base_url`：可选，默认为 `https://dashscope.aliyuncs.com/api/v1`；如需私有部署或灰度环境，需显式指定，参考 [Base URL总览 (raw/preparations/base-url.md)](../../raw/preparations/base-url.md)  
- `timeout`：建议设为 60s 以上，避免因大模型响应延迟导致客户端超时中断  

> **注意**：`api_key` 不支持在请求头中以 `Authorization: Bearer <key>` 形式传递（该格式仅适用于部分旧版内部服务），必须使用 `Authorization: Bearer <api_key>` 或 SDK 自动注入方式，否则将返回 `401 Unauthorized` —— 此处与部分过时示例文档存在不一致，请以 [使用 API (raw/model-api-reference/preparations.md)](../../raw/model-api-reference/preparations.md) 的最新要求为准。

## 使用方式

1. 访问 [获取与配置 API Key (raw/preparations/get-api-key.md)](../../raw/preparations/get-api-key.md)，在百炼控制台创建并复制有效密钥  
2. 安装对应语言 SDK（推荐 v2.x）：`pip install dashscope`（Python）、`npm install @alibaba/dashscope`（Node.js）等  
3. 初始化客户端时传入 `api_key` 和（可选）`base_url`，无需手动拼接请求 URL 或签名  

## 限制和注意事项

- 单个 `api_key` 默认限流 5 QPS（按项目维度聚合），超出将返回 `429 Too Many Requests`  
- `api_key` 严禁硬编码在前端代码或公开仓库中；生产环境应通过服务端代理或密钥管理服务（如 KMS）注入  
- SDK 1.x 已停止维护，其初始化方式与错误处理逻辑与当前 v2.x 不兼容，历史项目迁移请参考 [SDK 1.x 历史用法参考 (raw/preparations/dashscope-1x-legacy-reference.md)](../../raw/preparations/dashscope-1x-legacy-reference.md) 并尽快升级

## 来源文档

- [使用 API](../../raw/model-api-reference/preparations.md)


