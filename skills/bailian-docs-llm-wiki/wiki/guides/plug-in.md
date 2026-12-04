# plug in

百炼平台的插件（Plugin）是工具的集合，一个插件下可包含多个工具（API），每个工具实现特定功能。通过集成插件，可以弥补大模型在实时信息获取、精确计算、代码执行等方面的局限性。平台支持官方插件、三方插件和自定义插件三种类型。

## 支持的模型

| 模型 | 标识符 |
|------|--------|
| 通义千问-Plus | `qwen-plus` |
| 通义千问-Max | `qwen-max` |

> **注意**：各模型对插件的兼容性可能有差异，以控制台实际执行结果为准。详见 [插件概述](../../raw/application-user-guide/plug-in/plug-in-overview.md)。

## 官方插件列表

| 插件名称 | 工具 ID | 功能 | 计费 |
|----------|---------|------|------|
| Python 代码解释器 | `code_interpreter` | 执行 Python 代码片段（数学计算、数据分析与可视化） | 免费 |
| 计算器 | `calculator` | 复杂数学计算 | 免费 |
| 图片生成 | `text_to_image` | 基于文本生成图片 | 限时免费，需申请开通 |
| 夸克搜索 | `quark_search` | 搜索实时网络信息（仅返回标题、关键词和摘要，不支持访问网页详情） | 限时免费，需申请开通 |
| 生成二维码 | `generate_qrcode` | 根据 URL 生成二维码 | 免费 |
| GitHub 搜索 | `github_search` | 搜索 GitHub 项目列表（仅返回标题、链接和摘要） | 免费 |

Python 代码解释器不支持对外访问网络及上传本地文件，可用依赖包括 matplotlib、pandas、scipy、seaborn、sympy、pillow 等。完整列表参见 [官方和第三方插件](../../raw/application-user-guide/plug-in/plugins.md)。

## 调用机制

大模型根据**用户输入内容**、**工具名称**和**工具描述**判断是否需要调用工具：

1. 若需要调用 → 选择合适工具 → 应用内部完成调用 → 将工具返回结果与用户内容合并后再次输入大模型 → 生成最终输出。
2. 若无需调用 → 直接生成结果输出。

在工作流应用中，插件作为节点按编排顺序执行，而非由大模型主动规划调用。

## 使用方式

### 方式一：智能体应用（Agent 1.0）

在插件页面将工具添加至智能体应用，或在应用编排页面中选择插件。单个智能体最多支持添加 **10 个工具**。

### 方式二：工作流应用

将插件作为工作流节点，按编排逻辑执行。

### 方式三：Assistant API

通过 `tools` 参数传入工具 ID 进行调用。工具 ID 可在插件详情页获取。

### 方式四：发布为 MCP 服务（自定义插件）

自定义插件可发布为 MCP 服务，然后在智能体应用的 MCP 区块中添加使用。详见 [自定义插件](../../raw/application-user-guide/plug-in/custom-plug-ins.md)。

## 自定义插件关键参数

创建自定义插件时需配置：

| 参数 | 说明 |
|------|------|
| 插件 URL | API 的域名地址，同一插件下所有工具共享此域名 |
| 工具路径 | 以 `/` 开头的相对路径，拼接到插件 URL 构成完整请求地址 |
| 请求方法 | GET 或 POST |
| 提交方式 | `application/json` 或 `application/x-www-form-urlencoded` |
| 输入参数传参方式 | **大模型识别**（从用户输入提取）或 **业务透传**（通过 `biz_params` / `user_defined_params` 外部传入） |
| 鉴权类型 | 服务级鉴权（固定 Token）或用户级鉴权（每次对话传入） |
| 鉴权位置 | Header（默认参数名 Authorization）或 Query（自定义参数名） |
| 鉴权 Type | `basic`（原样）、`bearer`（前缀 Bearer）、`appcode`（前缀 APPCODE） |

工具必须经过**在线调试成功**并**发布**后才能在应用中被调用。

## 权限与授权

首次访问插件页面需授权服务关联角色 `AliyunServiceRoleForSFMAccessCloudAPI`。RAM 子账号需主账号先授予 `ram:CreateServiceLinkedRole` 权限：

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

在子业务空间调用官方插件时，需先在插件详情页为该子业务空间单独授权。

## 限制和注意事项

- 官方插件只能与**同一业务空间**内的智能体应用关联。
- 夸克搜索插件与联网搜索（`enable_search`）不同：前者直接返回搜索结果文本供模型使用；后者让模型尝试利用互联网信息丰富生成内容，但不完全依赖搜索结果。
- 删除插件会同时删除其下所有工具，已关联的应用将失效，操作不可撤回。
- 编辑插件 URL、Header 或鉴权信息后，需重新测试并发布工具才能生效。
- 从云市场导入的插件自动填充出入参，但可能存在信息缺失，发布前需检查并修正。

## 来源文档

- [插件概述](../../raw/application-user-guide/plug-in/plug-in-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in-overview)
- [插件](../../raw/application-user-guide/plug-in.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in)
- [官方和第三方插件](../../raw/application-user-guide/plug-in/plugins.md) · [官网](https://help.aliyun.com/zh/model-studio/plugins)
- [自定义插件](../../raw/application-user-guide/plug-in/custom-plug-ins.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-plug-ins)


