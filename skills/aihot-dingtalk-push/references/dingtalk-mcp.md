# 钉钉 MCP 作为去重台账

## A1 安装 CLI 并获取 MCP URL

### 安装 mcporter

```bash
npm install -g mcporter  # 建议 0.8.1+
```

### 获取 Streamable HTTP URL

1. 打开 `https://mcp.dingtalk.com/#/detail?mcpId=9555&detailType=marketMcpDetail`
2. 点击「获取 MCP Server 配置」
3. 复制 **Streamable HTTP URL**（含访问令牌，不得外泄）

### 配置与校验

```bash
mcporter config add dingtalk-ai-table --url "<Streamable_HTTP_URL>"
mcporter list dingtalk-ai-table --schema  # 须包含 list_bases、create_records 等
```

旧版工具集包含 `get_root_node_of_my_document`、`dentryUuid` 等，须重新获取地址。

### 连通性验证

```bash
mcporter call "$MCP" list_bases limit=5
```

## A2 使用纯 Node 调用 MCP

```js
async function call(tool, args) {
  const url = process.env.DINGTABLE_MCP_URL;
  const post = (body) => fetch(url, {
    method: "POST",
    headers: { "content-type": "application/json", accept: "application/json, text/event-stream" },
    body: JSON.stringify(body),
  }).then((r) => r.text());

  await post({ jsonrpc: "2.0", id: 1, method: "initialize",
    params: { protocolVersion: "2024-11-05", capabilities: {}, clientInfo: { name: "aihot", version: "1" } } });
  await post({ jsonrpc: "2.0", method: "notifications/initialized" });

  const text = await post({ jsonrpc: "2.0", id: 2, method: "tools/call", params: { name: tool, arguments: args } });
  return unwrap(text);
}
```

**实现要求**：
1. 不需要维护 mcp-session-id
2. 响应可能为纯 JSON 或 SSE 格式，须兼容两种
3. `tools/call` 结果位于 `result.content[].text`，内容为 JSON 字符串，须再次解析

## A3 建立表与字段

### 建立 base

```bash
mcporter call "$MCP" create_base baseName='AIHOT 去重台账'
```

### 字段定义

| 字段 | 类型 | 用途 |
|---|---|---|
| 标题 | text（主字段，自动建立） | 供人工阅读，用于语义去重 |
| URL指纹 | text | 归一化链接 |
| 标题指纹 | text | 归一化标题 |
| 来源 | text | 追溯 |
| 通道 | singleSelect（日报/实时） | 区分推送链路 |
| 日期 | text（YYYY-MM-DD） | 按天查询 |
| 记录时间 | text（ISO） | 审计 |

**硬约束**：
1. `日期` 必须是文本类型，不得是日期类型（字符串匹配）
2. `通道` 取值须恰为 `日报`/`实时`
3. `标题` 为主字段，自动建立，不得重复创建

**批量建字段**：每批不超过 3 个，不合法项导致整批不落。新建字段有约 10 秒最终一致性延迟。

## A4 读写记录

### 查询

过滤条件：`{operator:"and"|"or", operands:[{operator:"eq", operands:[fieldId, value]}]}`

```js
for (const d of dates) {
  const filters = { operator: "and", operands: [{ operator: "eq", operands: [FLD.date, d] }] };
  const res = await call("query_records", { baseId, tableId, filters, limit: 100 });
}
```

**限制**：
- `meta` 为空对象，不返回游标，传入 cursor 无效
- 多日期 or 条件只返回表中最旧的一批行，须按日期逐天查询
- singleSelect 过滤应传入选项 ID 而非名称

### 写入

```js
await call("create_records", { baseId, tableId, records: [
  { cells: { [FLD.title]: "标题…", [FLD.urlFp]: "https://…", [FLD.titleFp]: "标题指纹",
             [FLD.source]: "量子位", [FLD.channel]: "实时", [FLD.date]: "2026-10-22",
             [FLD.time]: new Date().toISOString() } }
]});
```

单次上限 100 条。singleSelect 可直接写入选项名称。写入有约 15 秒最终一致性延迟。

### 单元格取值

singleSelect 读取结果为对象，须实现统一取值函数：

```js
const c = rec.cells;
c[FLD.channel].name  // 正确
String(c[FLD.channel])  // 错误，产生 [object Object]
```

### 删除

单次上限 100 条，超出须分批。

## A5 作为去重台账的用法

- **读取**：向前推算 7 天，构造 OR 过滤条件，组装为 URL 指纹集合、标题指纹数组、可读标题数组
- **写入**：推送成功后按行写入，失败时不写入
- **清理**：按日期升序查询，遇到第一条不早于截止日期的记录即停止，删除此前记录，每批不超过 100 条

台账规模稳定在约 350 行（每日约 50 行、保留 7 天）。

## A6 常见问题

| 现象 | 原因 | 处置 |
|---|---|---|
| list_bases 返回旧版工具 | 地址为旧版服务 | 重新获取地址 |
| 批量建字段仅部分成功 | 存在不合法项 | 减小批量至 3 个 |
| 新建字段无法读取 | 最终一致性 | 等待 10 秒 |
| 写入成功但查询为空 | 最终一致性 | 等待 15 秒 |
| 字段值为 `[object Object]` | singleSelect 为对象 | 读取 name 属性 |
| 过滤条件未生效 | singleSelect 传入名称 | 获取选项 ID |
