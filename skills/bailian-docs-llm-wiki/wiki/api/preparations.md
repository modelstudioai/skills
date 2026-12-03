# preparations

`preparations` 是调用百炼平台模型 API 前必需完成的初始化步骤，涵盖身份认证、环境配置与依赖安装。开发者需按顺序完成 API Key 获取、SDK 安装及基础参数设置，方可发起合法请求。所有操作均以安全、可复现和兼容性为前提。

## 支持的模型/功能

当前 `preparations` 流程适用于全部百炼平台公开模型（如 qwen-max、qwen-plus、qwen-turbo）及配套能力（如异步任务、流式响应、文件上传）。不支持仅限控制台试用的内部灰度模型。具体模型列表请参考 [使用 API](../../raw/model-api-reference/preparations.md) 中的 Base URL 总览部分。

## 关键参数

- `api_key`：必填，通过 [获取与配置 API Key](../../raw/preparations/get-api-key.md) 获取，建议通过环境变量 `DASHSCOPE_API_KEY` 注入  
- `base_url`：可选，默认为 `https://dashscope.aliyuncs.com/api/v1`；若使用私有部署或特定区域节点，需显式指定，详见 [Base URL总览](../../raw/preparations/base-url.md)  
- `timeout`：推荐设为 60 秒以上（尤其对长上下文或大文件请求），避免因网络抖动导致 `RequestTimeout` 错误  

> **注意**：文档 [SDK 1.x 历史用法参考](../../raw/preparations/dashscope-1x-legacy-reference.md) 中的 `dashscope.api_key = "xxx"` 全局赋值方式已废弃，新版 SDK（2.x+）强制要求在 Client 初始化时传入 `api_key`，否则抛出 `AuthenticationError`。

## 使用方式

1. **获取并配置 API Key**：访问 [获取与配置 API Key](../../raw/preparations/get-api-key.md)，完成实名认证与密钥生成  
2. **安装 SDK**：执行 `pip install dashscope>=2.0.0`（Python）或对应语言最新稳定版，详见 [安装SDK](../../raw/preparations/install-sdk.md)  
3. **初始化 Client**：  
   ```python
   from dashscope import Generation
   client = Generation(api_key="YOUR_API_KEY", base_url="https://dashscope.aliyuncs.com/api/v1")
   ```

## 限制和注意事项

- 单个 API Key 默认 QPS 限制为 5，可通过控制台申请提升；超出将返回 `429 Too Many Requests`（参见 [错误码](../../raw/preparations/error-code.md)）  
- API Key 不可硬编码于客户端代码或前端项目中，必须服务端托管  
- SDK Expert 模式（如自动重试、指标上报）需额外启用，详见 [SDK Expert](../../raw/preparations/dashscope-sdk-expert.md)  
- 中国大陆境外用户需确认网络可达性，部分区域需配置代理或切换 `base_url` 域名

## 来源文档

- [使用 API](../../raw/model-api-reference/preparations.md)


