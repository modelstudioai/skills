# preparations

在调用百炼模型服务前，开发者需完成 API Key 获取与配置、SDK 安装、Base URL 选择等基础准备。这些步骤直接影响鉴权、路由、功能可用性及错误排查效率，是所有模型调用的前提条件。

## 支持的模型/功能

百炼支持通过 DashScope 原生 API 或 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)调用全系列模型，包括文本生成（如 `qwen-plus`、`qwen-max`）、多模态（`qwen3-vl-plus`）、图像/视频生成（`wanx2.1-t2i-turbo`、`wan3.0-video`）、语音识别与合成（`paraformer-v2`、`cosyvoice-v3-flash`）、向量与重排序（`qwen3.7-text-embedding`、`bge-reranker-v2-m3`）等。具体模型清单及能力详见控制台或 [模型列表文档](../../model-user-guide/get-started-with-models/models.md)。  
> **注意**：部分模型仅支持[流式输出](../concepts/streaming.md)（如思考模式模型），若未启用 `stream=true` 将返回 `This model only support stream mode` 错误；相关限制详见 [错误码文档](../../raw/model-api-reference/preparations/error-code.md) 中的 `stream-only-model` 条目。  
此外，DashScope SDK Expert 提供对全部能力域（文本、多模态、语音、检索、Agent 等）的 CLI 智能支持，可自动生成校验过版本的可运行代码并诊断问题 [原文标题](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)。

## 关键参数

核心参数包括：
- `api_key`：必须通过环境变量 `DASHSCOPE_API_KEY` 设置，或显式传入 SDK Client 构造函数；**严禁硬编码或暴露于客户端**。
- `base_url`：必须与 API Key 所属地域和计费方案严格匹配，否则触发 `401 InvalidApiKey`；推荐生产环境使用业务空间专属域名（形如 `https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1`），其吞吐与隔离性优于共享的 DashScope 域名 [原文标题](../../raw/model-api-reference/preparations/base-url.md)。
- `model`：模型名称需与当前地域可用模型一致，且受 API Key 所属业务空间的授权范围约束；调用未授权模型将返回 `403 AccessDenied`。
- 关键采样参数：`temperature`（范围 `[0.0, 2.0)`）、`top_p`（范围 `(0.0, 1.0]`）、`max_tokens`（范围 `[1, 模型最大输出 Token 数]`）等，超限将触发 `400 InvalidParameter` 错误 [原文标题](../../raw/model-api-reference/preparations/error-code.md)。

## 使用方式

1. **获取与配置 API Key**：在控制台对应地域的 [API Key 页面](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 创建，注意归属账号（主账号或 RAM 用户）、归属业务空间及权限设置；创建后立即复制完整密钥，新版密钥仅显示一次 [原文标题](../../raw/model-api-reference/preparations/get-api-key.md)。  
2. **安装 SDK**：推荐使用 DashScope Python SDK（≥2.0.1）或 OpenAI 多语言 SDK（Python/Node.js/Java/Go）。Python 示例：`pip install -U "dashscope>=2.0.1"`；Java 项目需添加 Maven 依赖 `com.alibaba:dashscope-sdk-java` [原文标题](../../raw/model-api-reference/preparations/install-sdk.md)。  
3. **初始化客户端**：  
   - DashScope SDK 2.0：`client = dashscope.Client(api_key=..., workspace="...", region="...")`；  
   - OpenAI SDK：设置 `OPENAI_API_KEY` 和 `OPENAI_BASE_URL` 环境变量后，直接使用 `openai.OpenAI()`。  
4. **调用示例**（流式文本生成）：  
   ```python
   response = client.chat.completions.create(
       model="qwen-plus",
       messages=[{"role": "user", "content": "写一首诗"}],
       stream=True
   )
   for chunk in response:
       if chunk.choices[0].delta.content:
           print(chunk.choices[0].delta.content, end="", flush=True)
   ```

## 限制和注意事项

- **地域与密钥绑定**：API Key 与地域强绑定，跨地域使用将导致 `401 InvalidApiKey`；各地域接入域名、模型列表均独立 [原文标题](../../raw/model-api-reference/preparations/get-api-key.md)。  
- **环境变量生效时机**：临时环境变量仅对当前终端会话有效；IDE、后台服务（如 systemd）需重启才能加载新变量；使用 `sudo` 运行时需加 `-E` 参数传递环境变量。  
- **SDK 版本兼容性**：DashScope SDK 1.x 已冻结维护，新项目必须使用 2.0+；1.x 与 2.0 接口差异显著（如 `Generation.call` → `client.chat.completions.create`），迁移需参考 [历史用法对照文档](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)。  
- **安全红线**：长期 API Key **禁止**用于浏览器、移动 App 等不可信环境；应使用临时 API Key（最长 1800 秒）替代。  
- **额度与限流**：触发 `429 Throttling.RateQuota` 时需降低请求频率或并发；免费额度耗尽后需开通按量付费或申请配额。

## 来源文档

- [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)
- [错误码](../../raw/model-api-reference/preparations/error-code.md)
- [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)
- [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)
- [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)
- [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)


