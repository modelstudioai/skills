# plug in

插件是百炼平台为大模型应用提供的工具扩展机制，用于弥补大模型在实时信息获取、精确计算、代码执行等方面的局限。一个插件可包含多个工具（API），每个工具实现特定功能；百炼支持官方插件、三方插件和自定义插件三种类型。本文汇总插件的支持范围、关键参数与调用方式，供开发者集成时参考。

## 支持的模型与调用入口

根据 [插件概述](../../raw/application-user-guide/plug-in/plug-in-overview.md)，当前文档列出的支持模型为：

| 模型 | 模型标识符 |
| --- | --- |
| 通义千问-Plus | `qwen-plus` |
| 通义千问-Max | `qwen-max` |

各模型对插件的兼容性可能存在差异，以控制台实际执行结果为准。

插件可通过以下入口调用：

- **智能体应用（Agent 1.0）**：由大模型根据用户输入、工具名称和工具描述自主判断是否调用工具；调用后将工具返回结果与用户内容合并再次输入模型，生成最终回复。
- **工作流应用**：插件作为工作流节点，按编排顺序执行，不由大模型主动规划。
- **Assistant API**：通过 `tools` 字段传入工具 ID 调用。

> **注意**：[插件概述](../../raw/application-user-guide/plug-in/plug-in-overview.md) 中仅列出 Agent 1.0、工作流和 Assistant API 三种调用方式，而 [自定义插件](../../raw/application-user-guide/plug-in/custom-plug-ins.md) 已提供"发布为 MCP 服务"并在智能体应用 MCP 区块中添加的新路径。两处描述的调用形态不完全一致，集成前请以控制台当前版本为准。

## 官方插件列表

组件广场预置了官方插件，无需配置输入输出参数即可直接调用：

| 插件名称 | 工具 ID | 功能 | 计费 |
| --- | --- | --- | --- |
| Python 代码解释器 | `code_interpreter` | 执行 Python 代码片段（数学计算、数据分析与可视化） | 免费 |
| 计算器 | `calculator` | 复杂数学计算 | 免费 |
| 图片生成 | `text_to_image` | 基于文本生成图片 | 限时免费，需申请开通 |
| 夸克搜索 | `quark_search` | 检索实时网页标题、关键词和摘要 | 限时免费，需申请开通 |
| 生成二维码 | `generate_qrcode` | 根据 URL 生成二维码 | 免费 |
| GitHub 搜索 | `github_search` | 检索 GitHub 项目标题、链接和摘要 | 免费 |

三方插件覆盖商业服务、图像视频、学习教育等领域，经效果测试后开通即可调用，无需额外配置。详见 [官方和第三方插件](../../raw/application-user-guide/plug-in/plugins.md)。

## 关键参数

### 自定义插件配置

创建自定义插件时的核心字段（来自 [自定义插件](../../raw/application-user-guide/plug-in/custom-plug-ins.md)）：

- **插件 URL**：插件访问域名。同一插件下所有工具共用该域名，不同工具通过工具路径区分（如 `https://xxx.com` + `/query`、`/delete`）。
- **工具路径**：必须以 `/` 开头，拼接到插件 URL 构成完整 API 地址。
- **请求方法**：GET 或 POST。
- **提交方式**：`application/json` 或 `application/x-www-form-urlencoded`。
- **输入参数传参方式**：
  - `大模型识别`：参数值由大模型从用户输入中提取；
  - `业务透传`：参数值由外部主动传入，不做处理。通过 DashScope SDK / HTTP 调用时，经 `biz_params` 和 `user_defined_params` 传递。
- **输出参数**：全部必填；大模型会依据出参定义对 API 返回结果做筛选重组。Object 类型的子属性不能为空，嵌套层级尽量少。
- **高级配置**：提供 Query → 入参的调用示例，降低漏召回/误召回，适用于入参复杂的场景。

### 鉴权配置

| 项 | 说明 |
| --- | --- |
| 位置 | Header（默认参数名 `Authorization`）或 Query（需自定义参数名，如 `api_key`） |
| Type | `basic`（Token 原样）、`bearer`（前缀 `Bearer `）、`appcode`（前缀 `APPCODE `） |
| Token | 服务级鉴权时填写 API 提供方下发的凭证；用户级鉴权在对话/API 调用时传入 |

开启用户级鉴权或存在业务透传参数时，API 调用需通过 `biz_params` 传递鉴权信息与透传值。

### 工具 ID

API 调用必须正确传递工具 ID。获取方式：插件页面 → 目标插件 **查看详情** → **插件工具** 下复制工具 ID（如 `calculator`）。

## 使用方式

### 前置授权

首次访问插件页面或从云市场导入插件，需创建服务关联角色 `AliyunServiceRoleForSFMAccessCloudAPI`（权限策略 `AliyunServiceRolePolicyForSFMAccessCloudAPI`）。RAM 子账号无创建权限时会报错（错误码 140052），需主账号先在 RAM 控制台创建并授予如下自定义策略：

```json
{
    "Action": ["ram:CreateServiceLinkedRole"],
    "Resource": "*",
    "Effect": "Allow",
    "Condition": {
        "StringEquals": {
            "ram:ServiceName": "cloundapi-access.sfm.aliyuncs.com"
        }
    }
}
```

### 官方/三方插件接入流程

1. **授权业务空间**：在子业务空间调用官方插件前，需在插件详情页单击 **授权** 并选择目标子业务空间；默认业务空间无需此步。
2. **开通三方插件**：插件详情页选择套餐，**免费试用** 或 **立即购买**。
3. **关联应用**，三种方式任选：
   - 插件页面 **添加至智能体** → 选择工具 → 选择智能体应用；
   - 应用管理页面，在智能体/工作流编排中添加插件节点；
   - Assistant API 的 `tools` 字段传入工具 ID。

### 自定义插件工作流程

创建/导入插件 → 添加工具（云市场导入自动填充，可跳过）→ 在线调试（**测试工具** → **开始运行**）→ **发布** → 关联应用。只有 **已发布且启用**、调试状态为成功的工具才能被调用。

自定义插件还可 **发布为 MCP 服务**，在智能体应用编排页的 **MCP** 区块 → **自定义 MCP** 页签中添加；也可点击 **从插件转MCP** 直接转换未发布的插件。

## 限制和注意事项

- **工具数量上限**：单个智能体应用最多添加 10 个工具。
- **业务空间隔离**：官方插件只能关联同一业务空间内的智能体应用。
- **Python 代码解释器**：不支持对外访问网络、不支持上传本地文件；可用依赖限定为固定清单（matplotlib、pandas、scipy、sympy、seaborn、pillow~=9.4.0、pydantic~=1.10.8、requests~=2.31.0、pypdf、python-pptx、wordcloud 等）。
- **搜索类插件深度限制**：夸克搜索仅返回网页标题、关键词和摘要，不访问网页详情；GitHub 搜索仅返回项目标题、链接和摘要，不访问项目详情。
- **夸克搜索 vs `enable_search`**：夸克搜索插件将搜索结果以文本返回并直接参与生成；联网搜索（`enable_search`）同样基于夸克，但模型仅用互联网信息丰富生成内容，不完全依赖或直接返回搜索结果。
- **工具名称长度**：不超过 20 字符，超限时无法发布（云市场导入的自动填充信息可能超限或缺失，需人工修正）。
- **修改生效规则**：编辑插件信息保存后立即生效，但修改 URL、Header、鉴权信息后需重新测试并发布工具；编辑工具后必须重新测试并发布才生效。
- **删除不可撤回**：删除插件会连带删除其下所有工具，删除工具或插件都会导致引用它的应用失效。
- **计费变动**：图片生成与夸克搜索标注为"限时免费，需申请开通"，后续计费策略以控制台为准。

## 来源文档

- [插件概述](../../raw/application-user-guide/plug-in/plug-in-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in-overview)
- [插件](../../raw/application-user-guide/plug-in.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in)
- [官方和第三方插件](../../raw/application-user-guide/plug-in/plugins.md) · [官网](https://help.aliyun.com/zh/model-studio/plugins)
- [自定义插件](../../raw/application-user-guide/plug-in/custom-plug-ins.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-plug-ins)


