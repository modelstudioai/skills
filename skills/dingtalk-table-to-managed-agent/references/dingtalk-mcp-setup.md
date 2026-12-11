# 钉钉 AI 表格 MCP 接入（前置条件之一）

## 1. 安装 mcporter

```bash
npm install -g mcporter      # 推荐 >= 0.8.1（本项目用 0.9.0 验证）
mcporter --version
```

`mcporter` 是 MCP 服务器的统一 CLI。本流程所有钉钉读写都通过它。

## 2. 获取并注册「钉钉 AI 表格」MCP Server

1. 打开 <https://mcp.dingtalk.com/#/detail?mcpId=9555&detailType=marketMcpDetail>
2. 点右侧 **「获取 MCP Server 配置」**，复制 **Streamable HTTP URL**（URL 内含 access token，等同密码，不要外泄）
3. 注册到 mcporter：

```bash
mcporter config add dingtalk-ai-table --url "<Streamable_HTTP_URL>"
mcporter list dingtalk-ai-table --schema | head -40     # 确认能取到 tools
```

> 若你的机器上存在项目级 `./config/mcporter.json`，注册会写到项目级；否则写到用户级 `~/.mcporter/mcporter.json`。
> 本 skill 支持在 `pipeline.config.json` 里用 `mcporterConfig` 显式指定配置文件路径。

## 3. schema 守门，必做一次

在开始任何表格操作前，确认拿到的是**新版 AI 表格 schema**：

```bash
mcporter list dingtalk-ai-table --schema | grep -E "function (list_bases|get_tables|get_fields|query_records|create_records|update_records)"
```

- 出现 `list_bases / get_base / get_tables / get_fields / query_records / create_records / update_records / prepare_attachment_upload` → ✅ 新版，可继续
- 出现 `get_root_node_of_my_document / list_base_tables / add_base_record / search_base_record / fieldIdOrName` → ❌ 旧版，必须回第 2 步**重新获取 URL 并替换**注册地址

`scripts/check_env.js` 已内置这项检查。

## 4. 核心概念与常用调用

| 层级 | 标识 | 说明 |
|---|---|---|
| Base | `baseId` | 一个 AI 表格文件 |
| Table | `tableId` | Base 内的表（如「任务表」「上架表示例」） |
| Field | `fieldId` | 列 |
| Record | `recordId` | 行 |

```bash
mcporter call dingtalk-ai-table list_bases limit=20
mcporter call dingtalk-ai-table get_tables --args '{"baseId":"<baseId>"}'
mcporter call dingtalk-ai-table get_fields --args '{"baseId":"<baseId>","tableId":"<tableId>"}'
mcporter call dingtalk-ai-table query_records --args '{"baseId":"<baseId>","tableId":"<tableId>","limit":100}'
mcporter call dingtalk-ai-table create_records --args '{"baseId":"...","tableId":"...","records":[{"cells":{...}}]}'
```

## 5. 重要限制与注意点

- **附件是签名 URL，约 2 小时过期**（`alidocs2.oss-cn-zhangjiakou.aliyuncs.com`，带 `Expires=`）。到点后再下载会拿到 `<Error><Code>AccessDenied</Code><Message>Request has expired</Message>` 的 XML。
  → 每次批量前重跑 `scripts/discover.js` 刷新链接。 （`scripts/prepare.js` 内置了失败重取逻辑）
- **单选/多选写入可传 option name**（会按名匹配，不存在则新增选项）；但**过滤时只能传 option id**。
- `list_bases` 的 `baseName` **可能滞后于 `get_base`**（改过名的 Base 会返回旧名字）。`resolveBaseId()` 已内置逐个 `get_base` 复核的兜底。
- 单次调用上限：`create_fields` ≤ 15、`get_tables`/`get_fields` ≤ 10、`create/update/delete_records` ≤ 100。
- **Windows 命令行长度限制**：批量写行时 payload 过大会 `ENAMETOOLONG`，必须分块（`lib.dt.createRecords` 默认按 20KB 分块）。
- 返回体是标准 JSON；`mcporter` 高版本可直接解析，低版本可能需要 `--output text`。