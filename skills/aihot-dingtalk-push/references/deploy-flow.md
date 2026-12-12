# 部署流程：命令与成功判定

## 阶段 0 连通性验证

```bash
export BASE="https://<workspace_id>.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"
export KEY="<DASHSCOPE_API_KEY>"

bl config show | grep -E '^(workspace_id|console_region):'
curl -s -H "Authorization: Bearer $KEY" "$BASE/deployments" | head -c 200
```

判定：返回部署列表。404 为基础地址错误，401 为密钥错误。

## 阶段 1 建立台账

```bash
npm install -g mcporter  # 建议 0.8.1+
mcporter config add dingtalk-ai-table --url "<Streamable_HTTP_URL>"
mcporter list dingtalk-ai-table --schema  # 须包含 list_bases、create_records 等

MCP="<钉钉 MCP URL>"
mcporter call "$MCP" create_base baseName='AIHOT 去重台账'

# 小批建立字段（每批≤3个）
mcporter call "$MCP" create_fields --args '{"baseId":"<baseId>","tableId":"<tableId>","fields":[
  {"fieldName":"URL指纹","type":"text"},{"fieldName":"标题指纹","type":"text"}]}'
mcporter call "$MCP" create_fields --args '{"baseId":"<baseId>","tableId":"<tableId>","fields":[
  {"fieldName":"来源","type":"text"},{"fieldName":"日期","type":"text"}]}'
mcporter call "$MCP" create_fields --args '{"baseId":"<baseId>","tableId":"<tableId>","fields":[
  {"fieldName":"通道","type":"singleSelect","config":{"options":[{"name":"日报"},{"name":"实时"}]}},
  {"fieldName":"记录时间","type":"text"}]}'

mcporter call "$MCP" get_fields --args '{"baseId":"<baseId>","tableId":"<tableId>"}'
```

判定：列出七个字段，名称逐字一致。新建字段有约 10 秒延迟。

## 阶段 2 配置

```bash
cp templates/env.example .env
# 填入：DING_WEBHOOK_URL / DING_SECRET / DASHSCOPE_API_KEY
#       DINGTABLE_MCP_URL / DINGTABLE_BASE_ID / DINGTABLE_TABLE_ID
#       STATE_BACKEND=table
```

判定：`node -e "require('./runtime/src/config.js').loadConfig()"` 无报错。

## 阶段 3 打包与生成工程

```bash
node scripts/build-bundle.js
node scripts/init-managed-project.js
bl managed-agent project validate --project managed-agent
bl managed-agent project build --project managed-agent
```

判定：
- `dist/aihot-bundle.js` 可执行
- `validate` 输出 `Project is valid`
- `build` 输出 `organization_moves: []`

## 阶段 4 创建 Agent 与部署

```bash
bl managed-agent apply --file managed-agent/.openagentpack/build/agents.yaml --yes
node scripts/deploy-managed.js
```

沿用已有名称：`REALTIME_NAME="<已有>" DAILY_NAME="<已有>" MONITOR_NAME="<已有>" node scripts/deploy-managed.js`

判定：
- apply 输出 `create agent.<key>` 或全部 `no-op`
- deploy 输出三项部署，`status` 为 `active`

## 阶段 5 验证

```bash
curl -s -X POST "$BASE/deployments/<deploy_id>/run" -H "Authorization: Bearer $KEY"
sleep 90
curl -s -H "Authorization: Bearer $KEY" "$BASE/deployments/<deploy_id>/runs"
curl -s -H "Authorization: Bearer $KEY" "$BASE/sessions/<session_id>/events?order=asc&limit=100"
```

判定：事件中包含：
```
已从挂载文件载入配置项: N
[bundle] 启动模式: <模式>
candidates N → fresh M
[bundle] 结果: {"ok":true,...,"sent":"sent"}
```

## 阶段 6 交付与运维

```bash
node scripts/ops-healthcheck.js            # 巡检
node scripts/ops-renew-files.js --check    # 检查文件剩余天数
node scripts/ops-renew-files.js            # 续期
node scripts/privacy-audit.js              # 外发前检查
```

## 常见失败处置

| 失败位置 | 症状 | 处置 |
|---|---|---|
| 阶段 0 | 所有接口 404 | 基础地址须为工作空间专属域名 |
| 阶段 1 | 批量建字段仅部分成功 | 减小批量 |
| 阶段 3 | validate 报错 | 检查 templates 的 agent.json 与 environment.json |
| 阶段 4 | apply 报 404 | 固定使用 `apply --file` |
| 阶段 4 | PARAMS_ILLEGAL | initial_events 须为 message/role/content 结构 |
| 阶段 5 | 找不到文件 | 文件资源须挂在 Deployment 的 resources |
| 阶段 5 | 缺少模型精选 | 密钥被沙箱空环境变量覆盖 |
| 阶段 5 | session_id 为空 | 挂载路径写成 `/mnt/...` |
| 阶段 6 | 部署变为 paused | 查看 paused_reason |
| 阶段 6 | 约 30 天后失败 | File 资源过期，执行续期 |
