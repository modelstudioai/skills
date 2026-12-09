# plug in

插件是百炼平台为大模型应用提供的工具扩展机制，用于弥补大模型在实时信息获取、精确计算、代码执行等方面的局限。一个插件可包含多个工具（API），每个工具实现特定功能；百炼支持官方插件、第三方插件和自定义插件三种类型。开发者可通过智能体应用、工作流应用或 Assistant API 调用插件，将外部能力集成到大模型的推理流程中。

## 支持的模型

根据 [插件概述](../../raw/application-user-guide/plug-in/plug-in-overview.md)，当前支持插件调用的模型如下：

| 模型 | 模型标识符 |
|------|-----------|
| 通义千问-Plus | `qwen-plus` |
| 通义千问-Max | `qwen-max` |

> **注意**：各模型对插件的兼容性可能存在差异，最新兼容性状态请以控制台实际执行结果为准。

## 官方插件列表

以下官方插件预置于组件广场，无需配置输入输出参数即可直接调用。详见 [官方和第三方插件](../../raw/application-user-guide/plug-in/plugins.md)。

| 插件名称 | 工具 ID | 功能说明 | 计费 |
|---------|---------|---------|------|
| Python 代码解释器 | `code_interpreter` | 执行 Python 代码片段，支持数学计算、数据分析与可视化 | 免费 |
| 计算器 | `calculator` | 完成复杂数学计算 | 免费 |
| 图片生成 | `text_to_image` | 基于文本描述生成图片 | 限时免费，需申请开通 |
| 夸克搜索 | `quark_search` | 搜索实时网络信息（仅返回标题、关键词和摘要，不支持访问网页详情） | 限时免费，需申请开通 |
| 生成二维码 | `generate_qrcode` | 根据 URL 生成二维码图片 | 免费 |
| GitHub 搜索 | `github_search` | 搜索 GitHub 项目列表（仅返回标题、链接和摘要，不支持访问项目详情） | 免费 |

### Python 代码解释器限制

- 不支持对外访问网络及上传本地文件。
- 可用依赖包括：`matplotlib`、`pandas`、`scipy`、`seaborn`、`sympy`、`pillow`、`numpy`（通过 matplotlib 间接可用）、`pdfminer-six`、`pypdf`、`python-pptx`、`wordcloud` 等。完整列表参见原始文档。

### 夸克搜索 vs 联网搜索（enable_search）

两者均基于夸克搜索引擎，但行为不同：
- **夸克搜索插件**：模型直接调用插件执行搜索，搜索结果以文本形式返回并用于生成最终输出。
- **联网搜索（enable_search）**：模型尝试利用互联网信息丰富生成内容，但不会完全依赖或直接返回搜索结果。

## 插件调用机制

插件调用的本质是调用插件下的工具。大模型根据**用户输入内容**、**工具名称**和**工具描述**判断是否需要调用工具：

1. **需要调用**：大模型选择合适的工具 → 应用内部完成工具调用 → 将工具返回结果与用户内容合并后再次输入大模型 → 生成最终结果。
2. **无需调用**：大模型直接生成结果输出。

在工作流应用中，插件作为节点按编排顺序执行，而非由大模型主动规划调用。

## 使用方式

### 方式一：控制台 — 添加至智能体应用

1. 在插件页面找到目标插件，点击**添加至智能体**。
2. 选择工具和目标智能体应用，确认添加。
3. 在应用编排页面测试对话效果，确认后发布应用。

> 单个智能体应用最多支持添加 **10 个工具**。官方插件只能与位于相同业务空间的智能体应用关联。

### 方式二：控制台 — 发布为 MCP 服务

根据 [自定义插件](../../raw/application-user-guide/plug-in/custom-plug-ins.md)，自定义插件还支持转换为 MCP 服务后在智能体中使用：

1. 在插件列表中，将目标插件**发布为 MCP 服务**。
2. 进入智能体应用编排页面，在 MCP 区块中添加该服务。
3. 测试并发布应用。

### 方式三：Assistant API

通过 Assistant API 的 `tools` 参数传入工具 ID 进行调用。工具 ID 可在插件详情页获取（如 `calculator`、`code_interpreter`）。

当应用中关联的插件存在**业务透传参数**或开启了**用户级鉴权**时，需通过 `biz_params` 传递相关信息。

## 自定义插件

当官方和第三方插件无法满足需求时，可创建自定义插件。完整流程参见 [自定义插件](../../raw/application-user-guide/plug-in/custom-plug-ins.md)。

### 创建流程

1. **创建插件**：填写插件名称、描述、URL，按需配置鉴权。
2. **添加工具**：配置工具路径、请求方法（GET/POST）、提交方式、输入/输出参数。
3. **调试与发布**：在线测试 API 连通性，测试通过后发布。只有已发布的工具才能在应用中被调用。
4. **在应用中使用**：关联到智能体或通过 API 调用。

也可从阿里云云市场导入已有 API 作为插件，系统会自动填充参数信息（可能存在缺失，需手动补全）。

### 关键参数说明

**插件级别：**

| 参数 | 说明 |
|------|------|
| 插件名称 | 具有语义的名称，支持中英文 |
| 插件描述 | 自然语言描述功能和使用场景，帮助大模型判断是否需要调用 |
| 插件 URL | 插件的访问域名，同一插件下所有工具共享此域名 |

**工具级别：**

| 参数 | 说明 |
|------|------|
| 工具路径 | 以 `/` 开头的相对路径，拼接到插件 URL 构成完整 API 地址 |
| 请求方法 | GET 或 POST |
| 提交方式 | `application/json` 或 `application/x-www-form-urlencoded` |
| 输入参数 — 传参方式 | **大模型识别**：由大模型从用户输入中提取；**业务透传**：通过 `biz_params` / `user_defined_params` 从外部传入 |
| 输出参数 | 定义 API 返回字段，大模型据此筛选和重组结果作为最终答案 |
| 高级配置 | 提供调用示例（Query + 期望入参），减少漏召回和误召回 |

### 鉴权配置

支持两种鉴权级别：

- **服务级鉴权**：使用固定 Token，由插件配置统一管理。
- **用户级鉴权**：每次调用时由用户传入 Token。

鉴权信息可放在 Header（默认参数名 `Authorization`）或 Query 中。Type 支持 `basic`（原样传递）、`bearer`（前缀 `Bearer`）、`appcode`（前缀 `APPCODE`）。

## 权限与授权

首次访问插件页面或从云市场导入插件时，需完成服务关联角色 `AliyunServiceRoleForSFMAccessCloudAPI` 的授权。

- **主账号**：在插件页面直接确认授权即可。
- **RAM 用户（子账号）**：需主账号先在 RAM 控制台授予 `ram:CreateServiceLinkedRole` 权限，条件为 `ram:ServiceName` 等于 `cloundapi-access.sfm.aliyuncs.com`。

在子业务空间调用官方插件时，还需在插件详情页对目标子业务空间单独授权。

## 限制和注意事项

- 单个智能体应用最多关联 **10 个工具**。
- 删除插件会同时删除其下所有工具，且已关联的应用会失效，操作不可撤回。
- 修改插件 URL、Header 或鉴权信息后，需重新测试并发布工具才能生效。
- 工具名称限制 **20 字符**以内（云市场导入时需注意自动填充的名称可能超限）。
- Object 类型的输入/输出参数必须包含至少一个子属性，不能为空。
- 输出参数应尽可能精简、准确描述，嵌套层级尽量少，以提升大模型对结果的解析质量。

> **注意**：[插件概述](../../raw/application-user-guide/plug-in/plug-in-overview.md) 中列出的支持模型仅为 `qwen-plus` 和 `qwen-max`，但文档同时提示兼容性可能有差异。随着平台迭代，实际支持的模型范围可能已扩大，建议以控制台实测为准。

## 来源文档

- [插件](../../raw/application-user-guide/plug-in.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in)
- [插件概述](../../raw/application-user-guide/plug-in/plug-in-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in-overview)
- [自定义插件](../../raw/application-user-guide/plug-in/custom-plug-ins.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-plug-ins)
- [官方和第三方插件](../../raw/application-user-guide/plug-in/plugins.md) · [官网](https://help.aliyun.com/zh/model-studio/plugins)


