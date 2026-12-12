# bl CLI 与 API 构建百炼托管 Agent

## B0 职责划分

- **Agent、Environment、Skill、文件资源**：`bl managed-agent apply --file`
- **部署（Deployment）**：API（命令行工具的挂载路径校验与服务端冲突）
- **文件上传**：API

## B1 鉴权与基础地址

```bash
export KEY="<DASHSCOPE_API_KEY>"
export BASE="https://<workspace_id>.<region>.maas.aliyuncs.com/api/v1/agentstudio"
```

- workspace_id 通过 `bl config show` 读取
- 使用默认 `https://dashscope.aliyuncs.com` 将全部返回 404
- 鉴权顺序：`--api-key` 参数 > `DASHSCOPE_API_KEY` 环境变量 > `bl auth login` 配置

## B2 目录工程结构

```bash
bl managed-agent project init
```

生成 `managed-agent/` 目录，含 `project.json`、`agents/<agent>/agent.json`、`instructions.md`、`environments/`、`files/`、`skills/` 等。

## B3 三项结构要求

1. **tools 须为对象**：`"tools": { "builtin": ["bash", "read", "glob", "grep"] }`，数组会报错
2. **agent.json 不支持 files 字段**：文件资源须声明在 Deployment 的 resources 中
3. **Environment 须声明出网权限**：`"networking": { "type": "unrestricted" }`，模板默认不含

## B4 校验与构建

```bash
bl managed-agent project validate  # 离线执行，不需要鉴权
bl managed-agent project build
```

修改源码后未重新构建将报错 `Project Build is missing or stale`。

## B5 上传文件与技能

```bash
curl -s -X POST "$BASE/files" -H "Authorization: Bearer $KEY" -F "file=@dist/aihot-bundle.js"
```

- 响应中的 `id` 位于顶层，无 `data` 包装
- 文件上传后进入安全审核，约 15-30 秒变为 `available`
- 单文件上限 50MB，工作空间总容量 100GB
- File 资源保存时效 30 天，须定期续期

## B6 创建部署

```bash
curl -s -X POST "$BASE/deployments" \
  -H "Authorization: Bearer $KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "aihot-实时速递",
    "agent": { "id": "<agent_id>", "version": 1 },
    "initial_events": [
      { "type": "message", "role": "user",
        "content": [ { "type": "text", "text": "跑一次实时速递并汇报结果" } ] }
    ],
    "schedule": { "type": "cron", "expression": "0 8-22 * * *", "timezone": "Asia/Shanghai" },
    "resources": [
      { "type": "file", "file_id": "<bundle_id>", "mount_path": "/uploads/aihot-bundle.js" },
      { "type": "file", "file_id": "<secrets_id>", "mount_path": "/uploads/secrets.json" }
    ]
  }'
```

**initial_events 结构**：API 要求 `[{type:"message", role:"user", content:[{type:"text", text:"…"}]}]`，YAML 结构会返回 `PARAMS_ILLEGAL`。

**schedule**：五段式 cron（分时日月周），IANA 时区。三项部署共用同一 agent_id。

## B7 须通过 API 完成的两项操作

1. **resources 的挂载路径**：须用 `/uploads/...`，不可用 `/mnt/...`。容器内实际路径为 `/mnt/session/uploads/...`
2. **修改任何部署字段**：请求体须显式包含 `agent:{id,version}`，否则版本自动升级

## B8 状态记录不一致

- `project publish` 读取 `.openagentpack/state.json`（通常为空）
- `apply --file` 读取 `.openagentpack/build/agents.state.json`（包含记录）

固定使用 `apply --file .openagentpack/build/agents.yaml --yes`。

## B9 运行观测与运维操作

```bash
curl -s -H "Authorization: Bearer $KEY" "$BASE/deployments/<deploy_id>/runs"
curl -s -H "Authorization: Bearer $KEY" "$BASE/sessions/<session_id>/events?order=asc&limit=100"
```

- 单个资源查询返回顶层对象，列表接口 `data` 直接为数组
- 手动触发：`POST /deployments/<id>/run`（暂停下仍可执行）
- 暂停/恢复：`POST /deployments/<id>/pause` 与 `unpause`
- 归档：`POST /deployments/<id>/archive`（不支持 DELETE）

**平台自动暂停**：连续失败后状态变为 `paused`，`paused_reason.type` 为 `error`（官方文档仅记载 `manual`）。平台不发送通知。

## B10 沙箱运行特性

- 每次触发创建新容器，用后销毁，状态须外置存储
- 挂载文件为内部拷贝，修改不回写
- 沙箱内无 OSS 凭证
- 部分环境变量被预定义为空字符串（如 `DASHSCOPE_API_KEY`）
- 内置工具：bash、read、write、edit、glob、grep、web_search、web_fetch、mark_artifacts
- 单区域部署 cn-beijing
- Deployment 不支持挂载 Memory Store

## B11 Vault 密钥库的适用范围

Vault 注入占位符 `BMA_SECRET_PLACEHOLDER_*`，真实值仅在出网请求命中 `allowed_hosts` 时替换 Authorization 头。

- **可使用 Vault**：DASHSCOPE_API_KEY（通过 Authorization 头传递）
- **不可使用 Vault**：钉钉 secret（需本地 HMAC）、OSS 签名

本系统方案：全部配置写入 `secrets.json` 作为 File 资源挂载。
