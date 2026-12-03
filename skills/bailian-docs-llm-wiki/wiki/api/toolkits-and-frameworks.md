# toolkits and frameworks

百炼平台提供多种主流工具包与框架的兼容接口，支持开发者快速集成大模型能力。核心覆盖 OpenAI 兼容 API（含 Chat、Vision、Embedding、Batch 等子模块）及 LangChain 等流行编排框架。所有接口均基于百炼统一认证与配额体系，无需额外部署模型服务。

## 支持的模型/功能

- **[OpenAI 兼容接口](../concepts/openai-compatibility.md)**：完整支持 `chat/completions`、`embeddings`、`images/generations`（Qwen-VL）、`files`、`batches`、`conversations` 等端点，底层调用百炼托管的 Qwen 系列模型（如 qwen-max、qwen-plus、qwen-vl）。  
- **LangChain 集成**：提供 `BailianChatModel` 和 `BailianEmbeddings` 类，可直接替换 LangChain 中的 `ChatOpenAI` 或 `OpenAIEmbeddings`，详见 [LangChain](../../raw/toolkits-and-frameworks/use-bailian-in-langchain.md)。  
- **多模态扩展**：视觉理解（Qwen-VL）和文件解析（PDF/DOCX）能力通过 [OpenAI兼容-Vision](../../raw/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) 与 [OpenAI兼容-File](../../raw/toolkits-and-frameworks/openai-file-interface.md) 实现标准化接入。

## 关键参数

- `model`：必须指定，如 `"qwen-max"`、`"qwen-vl"`；不支持 OpenAI 的 `gpt-3.5-turbo` 等模型名别名。  
- `api_key`：使用百炼平台生成的 API Key（非 OpenAI Key），需通过请求头 `Authorization: Bearer <your_api_key>` 传递。  
- `base_url`：固定为 `https://dashscope.aliyuncs.com/compatible-mode/v1`（注意路径末尾 `/v1`）。  
- `batch` 接口需配合 [OpenAI兼容-Batch（文件输入）](../../raw/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) 中定义的 `input_file_id` 和 `endpoint` 字段使用。

## 使用方式

1. 安装客户端（以 Python 为例）：  
   ```bash
   pip install openai  # 使用标准 openai SDK
   ```
2. 初始化客户端并调用：  
   ```python
   from openai import OpenAI
   client = OpenAI(api_key="sk-xxx", base_url="https://dashscope.aliyuncs.com/compatible-mode/v1")
   response = client.chat.completions.create(model="qwen-plus", messages=[{"role": "user", "content": "你好"}])
   ```
3. LangChain 用户可直接导入 `BailianChatModel`，其初始化方式与 `ChatOpenAI` 一致，但自动适配百炼认证与路由逻辑 —— 参考 [LangChain](../../raw/toolkits-and-frameworks/use-bailian-in-langchain.md) 文档。

## 限制和注意事项

- 所有 [OpenAI 兼容接口](../concepts/openai-compatibility.md)**不支持 streaming 响应中的 `delta` 字段增量解析**（仅返回完整 `choices[0].message.content`），该行为与 [OpenAI兼容-Chat](../../raw/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) 中声明的“兼容性”存在偏差。  
> **注意**：`/v1/batches` 接口当前仅支持 `chat/completions` 类型任务，不支持 `embeddings` 批处理；而 [OpenAI兼容-Batch Chat](../../raw/toolkits-and-frameworks/openai-compatible-batch-chat.md) 文档未明确此限制，实际调用将返回 `400 Unsupported endpoint` 错误。  
- 文件上传（`/files`）最大单文件体积为 100 MB，且仅支持 PDF、DOCX、TXT、MD 格式；图像类文件需走 `/images/generations` 或 `/vision` 路径，不可混用。  
- `conversations` 接口为实验性功能，暂不保证长期向后兼容，建议生产环境优先使用标准 `chat/completions` + 自维护 conversation history。

## 来源文档

- [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md)


