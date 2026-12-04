---
source_url: https://help.aliyun.com/zh/model-studio/cli/connector
---

# Connector

使用阿里云百炼 CLI 发现连接器工具、查看入参并在已授权连接器实例上执行工具。

通过 CLI 调用工作空间中已授权的 Connector 工具，用于查询企业系统数据、读取 SaaS 应用内容或执行已授权操作。

> **重要**
>
> 任意命令追加 `--help` 可查看完整参数说明，例如 `bl connector tools --help`。本文命令明细以 bl 2.15.0 为基准核实。

App 连接与账号授权在控制台完成，概念和授权方式见 [Connector](../../../application-user-guide/agent-context/overview.md)。

<a id="前提"></a>

## 前提

-   已配置 API Key，且 API Key 属于目标工作空间。鉴权方式见[安装与鉴权](../../getting-started/installation.md#%E9%89%B4%E6%9D%83%E9%85%8D%E7%BD%AE)。
-   调用 `bl connector schema` 和 `bl connector call` 前，已在控制台连接 App 并完成账号授权。`bl connector tools` 可在授权前查找匹配工具，并返回授权状态。
-   命令通过工作空间专属 Endpoint 调用，需提供 Workspace ID：`--workspace-id <id>`、环境变量 `BAILIAN_WORKSPACE_ID` 或配置项 `workspace_id`。

<a id="调用流程"></a>

## 调用流程

1.  描述任务，查找匹配工具和已授权实例。
2.  查看目标工具的入参定义。
3.  按入参定义传入 JSON，执行工具。

<a id="1-查找工具与实例"></a>

### 1\. 查找工具与实例

<a id="code-block"></a>

```bash
bl connector tools --query "查明天的会议"
```

-   `--query` 描述任务，可同时指定优先使用的应用或账号。
-   从结果中取得工具引用（`toolRef`）、实例 ID（`recommendedInstanceId` 或 `instances` 中的 ID）和 `traceId`，供后续命令使用。
-   同一任务可能返回多个工具或实例，选择与任务匹配的一项继续。

<a id="2-查看工具入参"></a>

### 2\. 查看工具入参

<a id="code-block-2"></a>

```bash
bl connector schema --tool <toolRef> --instance <instanceId> --trace-id <traceId> --output json
```

-   `--tool`：`bl connector tools` 返回的工具引用。
-   `--instance`：已授权的连接器实例 ID。
-   `--trace-id`：选填；建议沿用发现结果中的 trace ID，便于串联本次调用链路。
-   按返回的入参定义构造下一步的 `--json` 对象。

<a id="3-执行工具"></a>

### 3\. 执行工具

<a id="code-block-3"></a>

```bash
bl connector call --tool <toolRef> --instance <instanceId> --json '{"key":"value"}' --trace-id <traceId> --dry-run
```

-   `--json` 必须是与工具入参定义匹配的 JSON 对象。
-   `--dry-run` 只预览将要发送的请求，不按工具 schema 校验入参。去掉该参数后，CLI 会校验入参并执行工具。
-   执行会读取或写入已授权系统中的数据，请核对工具、实例和参数。

<a id="命令速查"></a>

## 命令速查

全部命令都接受 `--workspace-id <id>` 或环境变量 `BAILIAN_WORKSPACE_ID`。下文参数表不重复 `--api-key`、`--output`、`--dry-run` 等常用参数。

<a id="bl-connector-tools"></a>

### bl connector tools

按意图查找连接器工具及已授权实例。需要 API Key 鉴权。

**语法**

<a id="code-block-4"></a>

```bash
bl connector tools --query <text> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--query <text>` | string | 是 | 描述任务，以及优先使用的应用或账号 |

**示例**

<a id="code-block-5"></a>

```bash
bl connector tools --query "查询明天的会议"
```

-   返回匹配的工具及工作空间内已授权的实例。`instances` 为空且 `authorizationRequired` 为 true 时，需先在控制台完成授权。
-   结果中的工具引用（`toolRef`）、实例 ID（`recommendedInstanceId` 或 `instances` 中的 ID）和 `traceId` 用于 `schema` 和 `call`。

<a id="bl-connector-schema"></a>

### bl connector schema

查看所选工具在指定实例下的入参定义。需要 API Key 鉴权。

**语法**

<a id="code-block-6"></a>

```bash
bl connector schema --tool <toolRef> --instance <instanceId> [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--tool <toolRef>` | string | 是 | 工具发现返回的工具引用 |
| `--instance <instanceId>` | string | 是 | 选定的已授权连接器实例 ID |
| `--trace-id <id>` | string | 否 | 工具发现返回的 trace ID |

**示例**：以 JSON 查看工具入参定义

<a id="code-block-7"></a>

```bash
bl connector schema --tool <toolRef> --instance <instanceId> --output json
```

<a id="bl-connector-call"></a>

### bl connector call

校验入参并在所选实例上执行一个连接器工具。需要 API Key 鉴权。

**语法**

<a id="code-block-8"></a>

```bash
bl connector call --tool <toolRef> --instance <instanceId> --json '<object>' [flags]
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `--tool <toolRef>` | string | 是 | 工具发现返回的工具引用 |
| `--instance <instanceId>` | string | 是 | 选定的已授权连接器实例 ID |
| `--json <object>` | string | 是 | 与所选工具入参定义匹配的 JSON 对象 |
| `--trace-id <id>` | string | 否 | 工具发现返回的 trace ID |

**示例**：预览请求，不执行工具

<a id="code-block-9"></a>

```bash
bl connector call --tool <toolRef> --instance <instanceId> --json '{}' --dry-run
```

-   `--dry-run` 只预览请求，不按工具 schema 校验入参。
-   去掉 `--dry-run` 后，参数不合法会在执行请求发出前报错。
-   实际执行会读取或写入已授权系统中的数据。
-   使用 `--output json` 获取结构化结果，便于脚本或 Agent 解析。
