# 资源替换与 CLI

命令示例核对于 `bl 2.11.0`；`--biz-from` 自 2.11.0 起为全局参数，更早版本去掉该参数。实际执行先看对应 `--help`；配置名和大写 ID 换成当前任务真实值，不把示例当作可用资源。此参考不自动执行云端命令。不要在命令参数、报告或日志中明文打印 Key。

## MCP候选

```bash
bl mcp list --type OFFICIAL --name "视频" --page 1 --page-size 30 --workspace-id WORKSPACE_ID --console-region cn-beijing --config PROFILE --biz-from coze --output json
bl mcp list --type PRIVATE --name "视频" --page 1 --page-size 30 --workspace-id WORKSPACE_ID --console-region cn-beijing --config PROFILE --biz-from coze --output json
bl mcp tools --server SERVER_CODE --config PROFILE --biz-from coze --output json
```

列表是该身份已激活服务，不是全市场。按返回的分页信息读取全部相关页；帮助或列表没有总数时读至空页，并记录范围。关键词至少包含业务动词及输出类型，不能一次搜索无结果就判平台无能力。结果中有失败／权限错误时不作为空目录。

`mcp list` 用 Console，`mcp tools/call` 用 API Key。后两者没有 `--workspace-id`／`--console-region`，不要照抄列表参数；确认其 API Key 与profile的服务范围。必要时到控制台市场查询未激活候选或登记远程服务。开通、购买或新建资源须属于用户授权范围，优先把候选、费用及契约准备好。

选择时保存输入必填项、类型、枚举、单位、最大批量、输出字段、异步终态和认证类型。调用真实工具前通过当前工具 Schema 构造最小输入，评估是否收费、创建资源或发送数据；测试授权不足时先做离线契约检查。已授权真实调用可使用：

```bash
bl mcp call --target SERVER_CODE.TOOL_NAME --json '{"ACTUAL_FIELD":"ACTUAL_VALUE"}' --config PROFILE --biz-from coze --output json
```

不要只换serverCode；必须同步toolName、参数、响应提取、错误分支和下游引用。API不等于MCP：可使用工作流API节点，或以真实后端和网关转成MCP；本地stdio服务需可用托管／远程适配，不能填本机路径当云端服务地址。

## 业务 Skill

```bash
bl managed-agent skill search --query "视频" --source all --page-limit 10 --file /ABS/PATH/agents.yaml --config PROFILE --biz-from coze --output json
bl managed-agent skill list --source all --all --file /ABS/PATH/agents.yaml --config PROFILE --biz-from coze --output json
bl managed-agent skill get --skill-id SKILL_ID --file /ABS/PATH/agents.yaml --config PROFILE --biz-from coze --output json
bl managed-agent skill versions --skill-id SKILL_ID --all --file /ABS/PATH/agents.yaml --config PROFILE --biz-from coze --output json
```

Managed Agent走API Key与实际agents.yaml；不要把Console的workspace参数套在这些命令上。search有page-limit，范围不足时扩大或查完整list，报告实际扫描范围。仅对Managed Agent目标做云端Skill挂载。普通工作流把对应能力实现为代码／MCP／API或调用具备该Skill的Agent服务。

`managed-agent` 必须指向工作空间的 agentstudio 根：`--base-url https://<workspace-id>.<console-region>.maas.aliyuncs.com/api/v1`（实测 `https://llm-xxx.cn-beijing.maas.aliyuncs.com/api/v1`）。默认 base（dashscope）没有 agentstudio 路径，报 HTTP 404；`bailian.aliyuncs.com` 也不对——它对任何路径都回 HTTP 200 + `{"Code":"100016"}`，CLI 会解析成空列表，空列表不能当作“没有 skill”。`source=official` 的 skill 改不了也删不了（409 `11500017 官方skill不支持此操作`）；自定义 skill 的更新是改声明 + `bl managed-agent apply --yes`，删除是移除声明 + `apply --yes`，`skill create` 只负责首次创建（已 tracked 会拒绝）。

检查源包包含SKILL.md及真实脚本、引用和依赖，没有宿主绝对路径或源平台专属工具残留。百炼业务Skill包要求和上传命令按当前入口核实；本次入口观察为ZIP根部SKILL.md、总包不超过10MB，审查checking→active／rejected。不要把本地Codex技能包格式和云端入口混为一谈。以工具帮助和目标样例生成配置，不能猜agents.yaml私有字段。

挂载具体版本；不使用latest掩盖差异。新上传版本不证明已有Agent已更新。审查通过、目标启用、真实触发和执行产物要分别确认。

## 画布保存

```bash
bl flow-agent create --name 我的_workflow --type workflow --workspace-id WORKSPACE_ID --console-region cn-beijing --config PROFILE --biz-from coze --output json
bl flow-agent workflow get --app-id APP_ID --workspace-id WORKSPACE_ID --console-region cn-beijing --config PROFILE --output-file /ABS/PATH/work/before.canvas.json --biz-from coze --output json
bl flow-agent workflow save --app-id APP_ID --config-file /ABS/PATH/work/adapted.canvas.json --flow-version CURRENT_VERSION --workspace-id WORKSPACE_ID --console-region cn-beijing --config PROFILE --dry-run --biz-from coze --output json
```

CURRENT_VERSION取当前草稿响应中的版本，确认含义后使用；不要只从日期或文件名推断。get的`--flow-version`读取发布版本，不用于指定草稿版本。保存是全量替换；`--config-file`接收真实画布JSON，不接收ZIP或template.yml。dry-run也可能需要Console登录。

预览后，在已有授权范围内去掉dry-run保存；检查内层响应，再get当前草稿到readback.canvas.json，用脚本compare。冲突时重新读取并合并当前目标变化，不能改版本强行覆盖或无上限重试。保留原备份及源SHA。

2.10.1未提供flow-agent workflow import。v3 的 `scripts/import-bailian.js` 走已有草稿的 get → 版本锁预览/save → 完整回读，默认离线 dry-run；不调用旧 app workflow，不发布。**默认不自动创建**；加 `--create-app`（可选 `--name`）时先 `flow-agent create --type workflow` 建应用取得 appId，新应用无草稿可备份，跳过备份 get、直接以首版版本锁（默认 1，可 --flow-version 覆盖）保存。也可先从控制台正常创建可见草稿再提供 app-id。创建不可用时报告阻塞，不猜私有 Console 字段或改 status。新旧 ID 变化记录映射，旧草稿不自动删除。

## 凭据与权限

清单分别记录Console会话、API Key、PAT、供应商Key／OAuth、数据库／存储凭据的“已配置／未配置／未验证”和受控引用。源ZIP里的脱敏值不可恢复。平台登录成功不证明供应商授权成功。

401／403／APIKEY错误先确定实际返回该错误的服务，再核对凭据类型、服务开通、地域、额度、有效期和网络限制。不输出Key值，不把Key嵌入节点代码或交付ZIP；若目标确需Header凭据，通过目标受控配置绑定并限制共享。
