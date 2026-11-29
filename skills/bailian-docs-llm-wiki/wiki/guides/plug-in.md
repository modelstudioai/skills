# plug in

插件是百炼平台用于扩展大模型能力的核心机制，通过将外部工具（API）集成到大模型工作流中，弥补其在实时信息获取、精确计算、代码执行、图像生成等场景下的固有局限。开发者可选用官方插件、三方插件或自定义插件，按需增强应用功能。插件调用由大模型自主规划（Agent 模式）或由工作流显式编排，支持灵活的参数配置与权限管理。

## 支持的模型/功能

当前插件能力仅在以下通义千问系列模型上正式支持：  
- `qwen-plus`（通义千问-Plus）  
- `qwen-max`（通义千问-Max）  

> **注意**：文档 1 中“支持的模型”章节明确列出仅 `qwen-plus` 和 `qwen-max` 支持插件；但未提及 `qwen-turbo` 或其他衍生模型。实际兼容性请以控制台运行结果为准，详见 [插件概述](../../raw/application-user-guide/plug-in/plug-in-overview.md)。

插件按来源分为三类，均提供开箱即用的工具集合：  
- **官方插件**：预置于组件广场，免配置即可调用，包括 `code_interpreter`（Python 代码解释器）、`calculator`（计算器）、`text_to_image`（图片生成）、`quark_search`（夸克搜索）、`generate_qrcode`（生成二维码）、`github_search`（GitHub 搜索）等，详见 [官方和第三方插件](../../raw/application-user-guide/plug-in/plugins.md)。  
- **三方插件**：覆盖商业服务、图像视频、学习教育等领域，需开通后使用，无需额外配置。  
- **自定义插件**：支持开发者接入自有 API，通过定义插件 URL、工具路径、输入/输出参数及鉴权方式实现深度定制，完整流程见 [自定义插件](../../raw/application-user-guide/plug-in/custom-plug-ins.md)。

## 关键参数

插件调用依赖以下核心参数，尤其在自定义插件和 API 集成中必须准确配置：  
- **工具 ID（tool_id）**：唯一标识一个工具，如 `calculator`，用于 Assistant API 或工作流节点配置。可通过插件详情页的工具卡片图标一键复制。  
- **插件 URL**：自定义插件的根域名（如 `https://example.com`），所有工具路径均以此为前缀拼接。  
- **工具路径（path）**：相对路径（必须以 `/` 开头），如 `/query`，与插件 URL 组合成完整请求地址。  
- **输入参数（in-params）**：  
  - `传参方式`：`大模型识别`（从用户输入自动提取）或 `业务透传`（由外部通过 `biz_params` 或 `user_defined_params` 传入）；  
  - `类型` 与 `参数描述` 必须准确，直接影响大模型参数解析精度。  
- **鉴权配置**：支持 `Header`（如 `Authorization: Bearer <TOKEN>`）或 `Query`（如 `?api_key=xxx`）方式，需指定 `Type`（`basic`/`bearer`/`appcode`）及 `Token`。

## 使用方式

插件可通过三种方式集成：  
1. **控制台可视化集成**：  
   - 在 [插件市场](https://bailian.console.aliyun.com/#/plugin-market) 页面，对官方/三方插件单击 **添加至智能体**，选择目标智能体应用并确认；  
   - 对自定义插件，需先发布为 MCP 服务，再在智能体编排页的 **MCP 区块** 中添加；  
   - 最多支持单个智能体关联 10 个工具，系统根据输入自动选择调用。  
2. **工作流应用节点**：在工作流编排中，将插件作为独立节点拖入画布，显式配置触发条件与参数传递逻辑。  
3. **API 调用**：  
   - 通过 [Assistant API](https://help.aliyun.com/zh/model-studio/quick-start-of-assistant-api) 的 `tools` 字段声明可用工具列表；  
   - 若含 `业务透传` 参数或用户级鉴权，需在请求体中通过 `biz_params` 传入对应值；  
   - 具体字段格式与示例见 [官方和第三方插件](../../raw/application-user-guide/plug-in/plugins.md) 的“调用插件”章节。

## 限制和注意事项

- **权限依赖**：首次使用插件需主账号或具备 `ram:CreateServiceLinkedRole` 权限的 RAM 用户授权服务关联角色 `AliyunServiceRoleForSFMAccessCloudAPI`，否则无法访问插件市场或导入云市场 API（详见 [官方和第三方插件](../../raw/application-user-guide/plug-in/plugins.md)）。  
- **调用范围限制**：  
  - 官方插件仅能与**同业务空间**内的智能体应用关联；  
  - Python 代码解释器插件**不支持网络访问**及**本地文件上传**，可用依赖版本已固化（如 `matplotlib`, `pandas`, `requests~=2.31.0` 等）；  
  - 夸克搜索与 GitHub 搜索插件**仅返回网页标题、关键词、摘要**，不支持抓取网页正文或项目源码。  
- **自定义插件发布要求**：工具必须处于 **已发布** 且 **调试成功** 状态才可被调用；编辑后需重新测试并发布，否则变更不生效。  
- > **注意**：文档 2 中“组合使用插件”示例提到“夸克搜索+图片生成+生成二维码”可协同完成任务，但文档 1 的表格中未体现该能力；实际支持多工具串联调用，但需确保各工具在同一个智能体中启用且参数无冲突。

## 来源文档

- [插件概述](../../raw/application-user-guide/plug-in/plug-in-overview.md)
- [官方和第三方插件](../../raw/application-user-guide/plug-in/plugins.md)
- [自定义插件](../../raw/application-user-guide/plug-in/custom-plug-ins.md)


