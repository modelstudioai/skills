---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-templates
---

# 模版管理

模版定义沙箱的基础镜像、Harness 类型、资源规格、文件挂载、网络策略、环境变量与生命周期。基于模版可创建多个隔离实例。

模版是创建沙箱实例的前提。一个模版可创建多个实例，实例继承模版的运行环境配置。在 [Harness Sandbox > 我的模版](https://bailian.console.aliyun.com/cn-beijing/sandbox/my-template) 管理全部模版。

模版分为两类：

-   **基础模版**：从代码解释器、浏览器、全能型三类基础镜像创建。
-   **Harness 模版**：基于 Harness 镜像创建，内置 DeepSeek Harness、OpenClaw、Codex、Hermes Agent 等全托管运行时。

> **说明**
>
> 通过 Harness 模版创建的实例最长运行 7 天；7 天内未手动暂停或恢复实例时，到期自动释放。

<a id="创建模版"></a>

<a id="h-sandbox-tpl-create"></a>

## 创建模版

在 [Harness Sandbox > 我的模版](https://bailian.console.aliyun.com/cn-beijing/sandbox/my-template) 点击**创建模板**，选择创建方式：

| 创建方式 | 说明 |
| --- | --- |
| 创建 Harness 模板 | 基于 Harness 镜像创建全托管模板，内置 Agent 运行时、工具与调度能力 |
| 创建基础模板 | 从基础镜像中选择，配置资源规格与运行环境 |

<a id="创建-harness-模版"></a>

<a id="h-sandbox-tpl-harness"></a>

### 创建 Harness 模版

选择 Harness 类型：

| Harness 类型 | 说明 |
| --- | --- |
| DeepSeek Harness | DeepSeek 官方开源的通用智能体，面向办公与编程任务，支持通过对话创建插件、扩展能力，将日常需求转化为可复用的专属工具。 |
| OpenClaw | 可自托管、常驻运行的开源个人助理，支持从聊天软件接收任务，操作浏览器、读写文件和执行命令，也能按计划处理周期性事务。 |
| Codex | OpenAI 开源的编程智能体，能够理解项目代码、修改文件并执行命令，协助完成功能开发、代码重构、问题修复与测试验证。 |
| Hermes Agent | Nous Research 开源的个人智能体，具备跨会话记忆与技能积累能力，能将任务经验整理为可复用技能，并在后续使用中持续改进。 |

配置以下字段：

| 字段 | 说明 |
| --- | --- |
| 模版名称 | 必填，自定义 |
| 模型 | 必选，选择 Harness 使用的模型 |
| API Key | 必选，Harness 调用模型使用的 API Key |
| 资源配置 | 必选。选择基础款、进阶款或旗舰款，价格与规格见[计费说明](../../../agent-billing/sandbox-billing.md) |
| Agent Infra（可选） | 通过 MCP 连接内部或第三方服务；使用 Agent Infra 需要百炼 API Key |
| 高级配置 | 按需配置文件挂载、网络配置、密钥库引用和环境变量 |

Harness 模版预置以下能力：

-   **技能学习闭环**：从经验中创建技能，在使用中自动优化迭代。
-   **内置工具**：终端、浏览器、文件、Python RPC 等工具集。
-   **多平台消息**：支持 Telegram、Discord、Slack、WhatsApp、Signal 等。
-   **定时自动化**：内置 Cron 调度器，支持自然语言定义定时任务。
-   **Sandbox 预装工具**：Shell、Browser、File、VNC、VSCode Server。

高级配置说明：

| 配置项 | 说明 |
| --- | --- |
| 文件挂载 | 选择本地文件初始化到 `/home/user/workspace/uploads/`，最多上传 5 个文件 |
| 网络配置 | 设置访问白名单规则与黑名单规则 |
| 密钥库引用 | 选择已有密钥，多个模版可以复用同一引用。密钥只保存引用，实例启动时生效 |
| 环境变量 | 以键值对形式注入环境变量 |

<a id="创建基础模版"></a>

<a id="h-sandbox-tpl-image"></a>

<a id="h-sandbox-tpl-basic-template"></a>

### 创建基础模版

从三种基础镜像中选择其一：

| 镜像 | 说明 | 适用场景 |
| --- | --- | --- |
| 代码解释器 | 轻量代码执行环境，支持 Python / Node.js | 代码执行、数据分析、脚本运行 |
| 浏览器 | 浏览器执行环境，可进行 UI 操作 | 网页自动化、截图、UI 测试 |
| 全能型 | 集成多种运行时的镜像 | 需要多语言或综合能力的任务 |

<a id="基础配置"></a>

<a id="h-sandbox-tpl-basic"></a>

#### 基础配置

| 字段 | 说明 |
| --- | --- |
| 模版名称 | 必填，自定义 |
| 资源配置 | 必选。选择基础款、进阶款或旗舰款，价格与规格见[计费说明](../../../agent-billing/sandbox-billing.md) |

<a id="高级配置"></a>

<a id="h-sandbox-tpl-advanced"></a>

#### 高级配置

按需展开高级配置，设置以下能力。

| 配置项 | 说明 |
| --- | --- |
| 文件挂载 | 选择本地文件初始化到 `/home/user/workspace/uploads/`，最多上传 5 个文件 |
| 网络配置 | 设置访问白名单规则与黑名单规则 |
| 环境变量 | 以键值对形式注入环境变量 |
| 生命周期控制 | 空闲超时与最大存活时间二选一，最长保持 7 天 |

-   **空闲超时（秒）**：无请求超时后自动休眠，不恢复状态，最长保持 7 天后释放。
-   **最大存活时间（秒）**：实例首次创建或恢复后最长运行 7 天。

> **说明**
>
> 通过 API 创建模版时，`mntConfig.mountPath` 必须以 `/home/user/workspace/uploads/` 开头。路径不在该目录下时，接口接受配置，但实例中不会出现文件。详见[文件上传](../../../../application-api-reference/sandbox-api/sandbox-api-overview.md#h-sandbox-api-file-upload)。

填写完成后点击**创建**。创建成功后模版出现在列表中。

<a id="查看与编辑模版"></a>

<a id="h-sandbox-tpl-edit"></a>

## 查看与编辑模版

在模版列表中点击目标模版，查看基本信息并编辑资源规格、网络策略、环境变量等配置。每次更新后模版版本递增。

<a id="删除模版"></a>

<a id="h-sandbox-tpl-delete"></a>

## 删除模版

在模版列表中删除不再使用的模版。

> **说明**
>
> 若模版仍存在运行中或已暂停的实例，将无法删除，需先释放这些实例。释放实例的操作详见[实例管理与使用](sandbox-instance-management.md)。

<a id="通过-api-管理模版"></a>

<a id="h-sandbox-tpl-api"></a>

## 通过 API 管理模版

除控制台外，还可通过 API 创建和管理基础模版与 Harness 模版。Harness 模版在 API 中对应 MANAGED 模版，创建时需指定 `harnessType`。详见 [模版管理 API](../../../../application-api-reference/sandbox-api/sandbox-api-templates/sandbox-api-template-create.md)。
