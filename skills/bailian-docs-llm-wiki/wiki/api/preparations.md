# preparations

在调用百炼平台模型服务前，开发者需完成 API Key 获取与配置、SDK 安装、Base URL 选择等基础准备。这些步骤直接影响鉴权、路由、功能可用性及错误排查效率，是所有模型调用的前提条件。

## 支持的模型/功能

百炼支持通过 DashScope SDK（Python/Java）或 OpenAI 兼容 SDK（Python/Node.js/Java/Go）调用全系列模型，包括文本生成（如 `qwen-plus`、`qwen-max`）、多模态对话（`qwen3-vl-plus`）、图像/视频生成（`wanx2.1-t2i-turbo`、`wan3.0-video`）、语音识别与合成（`paraformer-v2`、`cosyvoice-v3-flash`）、向量嵌入（`qwen3.7-text-embedding`）及[重排序](../concepts/rerank.md)（`bge-reranker-large-zh`）等。具体模型清单与能力详见[各地域接入信息](../../model-user-guide/get-started-with-models/regions.md#h2_cc92e61c)。> **注意**：文档 5 中提到的 Assistants / Threads / Runs 系统 API 已随 DashScope SDK 1.x 下线，服务端不再支持，新项目请勿使用 [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md) 中的相关接口。

## 关键参数

核心参数包括：
- `api_key`：必须通过环境变量 `DASHSCOPE_API_KEY` 或客户端构造参数传入，**不可硬编码**；
- `base_url`：必须与 API Key 所属地域和计费方案严格匹配，否则触发 `401 InvalidApiKey` 错误（见 [错误码](../../raw/model-api-reference/preparations/error-code.md)）；
- `model`：模型名需与当前地域可用模型一致，例如 `qwen-plus` 在华北2（北京）可用，但在未开通该模型的地域将返回 `404 ModelNotFound`；
- `stream`：部分模型（如思考模式模型）**仅支持[流式输出](../concepts/streaming-output.md)**，设置 `stream=false` 将报错 `This model only support stream mode`（见 [错误码](../../raw/model-api-reference/preparations/error-code.md)）；
- `max_tokens`、`temperature`、`top_p` 等采样参数有明确取值范围（如 `temperature ∈ [0.0, 2.0)`），越界将触发 `400 InvalidParameter`。

## 使用方式

1. **获取并配置 API Key**：在控制台对应地域的 [API Key 页面](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 创建，选择归属账号（主账号或 RAM 用户）、业务空间及权限；创建后立即复制完整密钥，新版密钥关闭弹窗后不可再次查看 [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)。
2. **安装 SDK**：推荐使用 DashScope SDK 2.0+（`pip install -U "dashscope>=2.0.1"`）或 OpenAI SDK（`pip install -U openai`），Java/Node.js/Go 用户按文档配置对应依赖 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)。
3. **设置 Base URL**：根据部署场景选择域名——生产环境推荐业务空间专属域名（`https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1`），测试可选试用域名，中心化调用可用 DashScope 域名；**必须确保 Base URL 与 API Key 地域一致** [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)。
4. **快速排障**：使用 DashScope SDK Expert（`pip install -U "dashscope[acli]"`）可直接提问生成可运行代码、诊断报错或解释代码逻辑，支持 `/skill error-code Throttling.RateQuota` 等精准技能调用 [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)。

## 限制和注意事项

- **地域隔离**：API Key、Base URL、模型列表均按地域独立，跨地域混用必然失败；
- **密钥安全**：禁止在客户端（浏览器、移动 App）或不可信环境暴露长期 API Key，应使用临时 API Key（最长 1800 秒）；
- **环境变量生效**：设置 `DASHSCOPE_API_KEY` 后需重启 IDE、命令行或应用进程，`sudo` 执行时需加 `-E` 参数传递环境变量；
- **配额与限流**：单账号+地域最多 50 个 API Key；自定义权限下最多勾选 30 个模型；IP 白名单最多 50 个地址；触发 `Throttling.RateQuota` 时需降低请求频率或申请配额提升；
- **SDK 版本兼容性**：DashScope SDK 2.0 与 1.x 并存，但 1.x 已冻结维护，新项目必须使用 2.0；迁移时注意错误处理（2.0 默认抛异常）、[流式输出](../concepts/streaming-output.md)（2.0 默认增量）、响应结构（2.0 扁平化）等行为差异。

## 来源文档

- [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)
- [错误码](../../raw/model-api-reference/preparations/error-code.md)
- [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)
- [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)
- [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)
- [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)


