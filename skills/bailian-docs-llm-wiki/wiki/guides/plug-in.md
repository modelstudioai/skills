# plug in

插件（Plugin）是百炼平台为大模型应用扩展能力的工具集合，一个插件下可包含多个工具（API），每个工具实现一项具体功能。通过插件，应用可以执行 Python 代码、精确计算、联网搜索、生成图片等模型自身难以完成的任务。百炼提供官方插件、三方插件和自定义插件三类，可在智能体应用、工作流应用或 Assistant API 中调用。

## 概念与调用机制

- **插件 = 工具集合**：插件定义域名与鉴权，工具定义具体的 API 路径、入参与出参。
- **智能体应用 / Assistant API**：大模型根据「用户输入 + 工具名称 + 工具描述」自主判断是否调用工具；调用后，工具返回结果与用户内容合并再次输入模型，生成最终回复。
- **工作流应用**：插件作为工作流中的一个节点，按编排顺序执行，不由模型主动规划。

详见 [插件概述](../../raw/application-user-guide/plug-in/plug-in-overview.md)。

## 支持的模型

| 模型 | 模型标识符 |
| --- | --- |
| 通义千问-Plus | `qwen-plus` |
| 通义千问-Max | `qwen-max` |

> **注意**：文档明确说明各模型对插件的兼容性存在差异，最新兼容性以控制台实际执行结果为准；上表可能滞后于线上支持范围。

## 官方插件

组件广场预置，无需配置输入/输出参数即可直接调用。

| 插件名称 | 工具 ID | 能力 | 计费 |
| --- | --- | --- | --- |
| Python 代码解释器 | `code_interpreter` | 执行 Python 片段：计算、数据分析与可视化 | 免费 |
| 计算器 | `calculator` | 复杂数学计算 | 免费 |
| 图片生成 | `text_to_image` | 文生图 | 限时免费，需申请开通 |
| 夸克搜索 | `quark_search` | 检索实时公开网络信息 | 限时免费，需申请开通 |
| 生成二维码 | `generate_qrcode` | 根据 URL 生成二维码 | 免费 |
| GitHub 搜索 | `github_search` | 搜索 GitHub 项目列表 | 免费 |

能力边界（见 [官方和第三方插件](../../raw/application-user-guide/plug-in/plugins.md)）：

- `quark_search`：仅返回网页标题、关键词、摘要，**不支持访问网页详情**。
- `github_search`：仅返回项目标题、链接、摘要，**不支持访问项目详情**。
- `code_interpreter`：**不支持外网访问和本地文件上传**；可用依赖为白名单，包括 `matplotlib`、`pandas`、`scipy`、`seaborn`、`sympy`、`pillow`、`pypdf`、`pdfminer-six`、`python-pptx`、`wordcloud`、`json5`、`requests`、`oss2` 等。
- 支持在同一任务中组合调用多个工具（如「夸克搜索 + 图片生成 + 生成二维码」）。

**夸克搜索 vs `enable_search`**：插件调用会直接返回搜索结果文本并用于生成输出；`enable_search` 同样基于夸克搜索，但模型仅参考互联网信息丰富生成内容，不返回搜索结果本身。

## 三方插件

覆盖商业服务、图像视频、学习教育等领域，均经过效果测试。在插件页面「查看详情 → 选择套餐 → 免费试用/立即购买」开通后即可调用，无需额外配置。

## 自定义插件

### 流程

创建/导入插件 → 添加工具（云市场导入无需此步）→ 在线调试 → 发布 → 在应用中使用。只有**已发布**（云市场导入还需**启用**且调试成功）的工具才能被调用。

### 插件级关键参数

| 参数 | 说明 |
| --- | --- |
| 插件名称 | 语义化名称，支持中英文 |
| 插件描述 | 自然语言描述功能与场景，供模型判断是否召回 |
| 插件 URL | 插件域名，如 `https://xxx.com`；同插件下所有工具共用该域名 |
| Header 列表 | 可选，自定义请求头 |
| 是否鉴权 | 取决于 API 提供方安全策略 |
| 鉴权类型 | 服务级鉴权（平台统一 Token）/ 用户级鉴权（调用时传入） |
| 位置 | `Header`（默认参数名 `Authorization`）或 `Query`（需自定义参数名，如 `api_key`） |
| Type | `basic`（原样）/ `bearer`（前缀 `Bearer`）/ `appcode`（前缀 `APPCODE`） |
| Token | 服务级鉴权时由 API 提供方下发的密钥 |

### 工具级关键参数

| 参数 | 说明 |
| --- | --- |
| 工具名称 / 描述 | 描述影响模型召回准确率，建议给出使用示例；名称有 20 字符上限 |
| 工具路径 | 必须以 `/` 开头，拼接到插件 URL 构成完整 API 地址 |
| 请求方法 | `GET` / `POST` |
| 提交方式 | `application/json` 或 `application/x-www-form-urlencoded` |
| 输入参数 | 名称、描述、类型、传入位置（如 Body）、是否必填、传参方式 |
| 传参方式 | **大模型识别**：模型从用户输入中抽取；**业务透传**：外部原样传入，不做处理 |
| 输出参数 | 全部必填；模型据此对 API 结果筛选重组，描述应精简、嵌套层级尽量少 |
| 高级配置 | 提供 Query → 入参样例（如 `{"city":"杭州","date":"2025-04-25"}`），降低漏召回/误召回 |

Object 类型入参/出参的子属性不能为空，需显式新增子属性。完整参数说明见 [自定义插件](../../raw/application-user-guide/plug-in/custom-plug-ins.md)。

### 从云市场导入

在「插件管理 → 从云市场导入」中选择已开通的 API，系统自动填充入参/出参（可能缺失，需按发布报错补全）。鉴权所需的 AppKey / AppSecret / AppCode 在云市场「我的服务」页面获取。导入后为草稿状态，必须调试并发布。

## 使用方式

### 前置授权

首次访问插件页面或首次从云市场导入，需授权服务关联角色 `AliyunServiceRoleForSFMAccessCloudAPI`（策略 `AliyunServiceRolePolicyForSFMAccessCloudAPI`）。RAM 用户会报错 `140052`，需主账号先授予创建 SLR 的权限：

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

### 控制台

1. **插件页面 → 添加至智能体**：选择工具 → 选择智能体应用 → 确认添加 → 对话测试 → 发布应用。官方插件只能关联**同一业务空间**内的智能体应用；在子业务空间使用官方插件需先在插件详情页「授权」给该空间。
2. **应用管理 → 应用编排页**：在智能体或工作流应用中添加插件/插件节点，测试后发布。
3. **自定义插件 → 发布为 MCP 服务**：在插件卡片上点击「发布为MCP服务」，随后在智能体编排页的 **MCP** 区块 →「自定义MCP」页签添加。对话前需按提示配置鉴权 Token（云市场导入的插件除外）与业务透传变量值。

> **注意**：[官方和第三方插件](../../raw/application-user-guide/plug-in/plugins.md) 描述的是「选择插件」直接关联智能体的旧路径，而 [自定义插件](../../raw/application-user-guide/plug-in/custom-plug-ins.md) 中自定义插件已改为「插件转 MCP 服务 → 在 MCP 区块添加」。两者入口不一致，自定义插件请以转 MCP 的方式为准，官方/三方插件按控制台当前界面操作。

### API

- 通过应用调用 API（DashScope SDK / HTTP）：应用中若存在**业务透传**参数或开启了**用户级鉴权**，需通过 `biz_params`（配合 `user_defined_params`）传入透传值或鉴权信息。
- 通过 Assistant API：在请求的 `tools` 字段中声明工具。
- **工具 ID** 必须准确传递：在插件详情页「插件工具」下查看，或悬浮工具名称旁的图标复制。官方工具 ID 见上表（如 `calculator`）。

## 限制与注意事项

- 单个智能体应用最多添加 **10 个工具**，模型可一次调用一个或多个。
- 官方插件与智能体应用必须处于**同一业务空间**；子业务空间需单独授权。
- 工具/插件信息修改后需**重新测试并发布**才生效；插件 URL、Header、鉴权信息修改会影响已有工具调用。
- **删除插件会连带删除其下所有工具**，删除工具或插件都会导致引用它的应用失效，且不可撤回。
- 图片生成、夸克搜索为限时免费且需申请开通，计费策略可能变化，以控制台为准。
- 工具描述与参数描述质量直接决定召回准确率，复杂入参务必配置高级配置样例。

更多入口与目录结构参见 [插件](../../raw/application-user-guide/plug-in.md)。

## 来源文档

- [插件](../../raw/application-user-guide/plug-in.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in)
- [插件概述](../../raw/application-user-guide/plug-in/plug-in-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in-overview)
- [官方和第三方插件](../../raw/application-user-guide/plug-in/plugins.md) · [官网](https://help.aliyun.com/zh/model-studio/plugins)
- [自定义插件](../../raw/application-user-guide/plug-in/custom-plug-ins.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-plug-ins)


