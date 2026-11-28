# plug in

插件是百炼平台用于扩展大模型能力的核心机制，通过将外部工具（如 API）集成到模型推理流程中，弥补其在实时信息获取、精确计算、代码执行、图像生成等方面的固有局限。插件以“工具集合”形式组织，支持官方预置、三方市场及用户自定义三类来源，可被智能体应用、工作流应用或 Assistant API 主动调用或自动规划调用。

## 支持的模型/功能

当前插件功能仅兼容以下通义千问系列模型：  
- `qwen-plus`（通义千问-Plus）  
- `qwen-max`（通义千问-Max）  

> **注意**：文档 1 中声明“各模型对插件的兼容性可能有差异，最新的兼容性状态，请以控制台实际执行结果为准”，但文档 3 未提及兼容性限制，也未列出新增支持模型。建议开发者以 [插件概述](../../raw/application-user-guide/plug-in/plug-in-overview.md) 中明确列出的模型为准，并在控制台实测验证。

插件按来源分为三类，均提供完整功能闭环：  
- **官方插件**：组件广场预置，开箱即用，无需配置参数。包括 `code_interpreter`（Python 代码解释器）、`calculator`（计算器）、`text_to_image`（图片生成）、`quark_search`（夸克搜索）、`generate_qrcode`（生成二维码）、`github_search`（GitHub 搜索）等 [详见官方插件说明](../../raw/application-user-guide/plug-in/plugins.md)。  
- **三方插件**：来自阿里云云市场，覆盖商业服务、图像视频、学习教育等领域，开通后即可调用，无需额外配置 [参见三方插件说明](../../raw/application-user-guide/plug-in/plugins.md)。  
- **自定义插件**：用户自主创建，支持对接任意 HTTP API，需定义插件 URL、工具路径、输入/输出参数及鉴权方式 [详见自定义插件](../../raw/application-user-guide/plug-in/custom-plug-ins.md)。

## 关键参数

插件调用依赖以下核心参数，尤其在自定义插件中需显式配置：

- **插件 URL**：插件服务的根域名（如 `https://example.com`），所有工具路径均以此为前缀拼接。  
- **工具路径**：以 `/` 开头的相对路径（如 `/query`），与插件 URL 拼接构成完整 API 地址。  
- **工具名称 & 描述**：自然语言描述，直接影响大模型是否触发该工具；描述应包含使用示例，例如“根据输入的数字索引查询特定条目的寝室公约内容”。  
- **输入参数（入参）**：  
  - `参数名称` 和 `参数描述` 必须语义清晰，辅助模型准确提取；  
  - `类型`（String/Number/Object 等）和 `传参方式`（“大模型识别”或“业务透传”）必须严格匹配 API 要求；  
  - Object 类型下子属性不可为空，需逐级定义。  
- **输出参数（出参）**：定义 API 返回数据中哪些字段将被模型用于生成最终回复，需精简、扁平化，避免深层嵌套。  
- **鉴权配置**（可选）：支持 Header 或 Query 方式，鉴权类型包括 `basic`、`bearer`、`appcode`；[Token](../concepts/token.md) 值由 API 提供方发放。

## 使用方式

插件可通过三种方式集成与调用：

1. **控制台可视化集成**（推荐快速验证）：  
   - 官方/三方插件：在 [插件页面](https://bailian.console.aliyun.com/#/plugin-market) 找到目标插件 → 单击 **添加至智能体** → 选择工具与目标智能体应用 → 测试并发布。  
   - 自定义插件：创建并发布工具后，在插件列表中单击 **发布为MCP服务** → 进入智能体编排页，在 **MCP 区块** 中添加该服务 [参见自定义插件](../../raw/application-user-guide/plug-in/custom-plug-ins.md)。  

2. **API 集成**：  
   - 通过 DashScope SDK 或 HTTP 接口调用已关联插件的应用时，若含“业务透传”参数或用户级鉴权，需通过 `biz_params` 字段传递；  
   - Assistant API 调用需在请求体 `tools` 数组中传入工具 ID（如 `"id": "calculator"`）及必要元数据 [参考 Assistant API 文档](https://help.aliyun.com/zh/model-studio/quick-start-of-assistant-api)。  

3. **工作流节点调用**：在工作流应用中将插件作为独立节点编排，由用户显式指定执行顺序，而非依赖模型自动规划 [参见插件调用机制](../../raw/application-user-guide/plug-in/plug-in-overview.md)。

## 限制和注意事项

- **模型限制**：仅 `qwen-plus` 和 `qwen-max` 支持插件，其他模型（如 `qwen-turbo`）暂不兼容。  
- **调用上限**：单个智能体应用最多关联 10 个工具（含不同插件下的工具）。  
- **自定义插件调试要求**：工具必须经 **在线测试成功** 并 **发布为“已发布”状态** 后方可调用；草稿或未启用状态的工具无法生效。  
- **鉴权与安全**：  
  - RAM 子账号首次使用插件（含官方/三方/云市场导入）需主账号授权 `AliyunServiceRoleForSFMAccessCloudAPI` 角色，否则无法访问插件市场 [参见官方和第三方插件](../../raw/application-user-guide/plug-in/plugins.md)；  
  - 自定义插件若开启鉴权，Header 中 `Authorization` 字段构造必须与所选 `Type`（`bearer`/`appcode`）严格一致，否则调用失败。  
- **功能边界**：  
  - `code_interpreter` 不支持网络访问及本地文件上传；  
  - `quark_search` 和 `github_search` 仅返回网页标题、关键词、摘要，**不支持抓取网页正文或项目源码**；  
  - 插件组合调用（如搜索+绘图+生成二维码）需确保各工具输出格式能被下游工具正确消费。  
- **错误处理**：发布自定义工具时常见错误 `130040`（参数描述缺失）需补全所有入参/出参的 `参数描述` 字段，否则无法发布。

## 来源文档

- [插件概述](../../raw/application-user-guide/plug-in/plug-in-overview.md)
- [自定义插件](../../raw/application-user-guide/plug-in/custom-plug-ins.md)
- [官方和第三方插件](../../raw/application-user-guide/plug-in/plugins.md)


