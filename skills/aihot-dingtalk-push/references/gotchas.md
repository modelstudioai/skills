# 问题索引

## A. 百炼托管 Agent

- **A1 托管 Agent 全部接口返回 404**：基础地址错误，应使用 `https://<workspace_id>.<region>.maas.aliyuncs.com/api/v1/agentstudio`
- **A2 AGENT_010 模型不存在**：`qwen3.7-flash` 不在托管 Agent 可用模型列表，改用 `qwen3.8-flash` 等
- **A3 沙箱内报找不到文件**：文件资源应声明在 Deployment 的 `resources` 字段，而非 Agent 的 `files` 字段
- **A4 部署触发全部 failed 且 session_id 为空**：`mount_path` 须填 `/uploads/...`，不可用 `/mnt/...`
- **A5 创建部署返回 PARAMS_ILLEGAL**：`initial_events` 须用 API 结构 `[{type:"message", role:"user", content:[{type:"text", text:"…"}]}]`
- **A6 推送内容缺少模型精选结果**：沙箱将 `DASHSCOPE_API_KEY` 预定义为空字符串，载入逻辑须覆盖空字符串
- **A7 运行若干轮后群内不再收到消息**：平台连续失败后自动暂停部署，须配置巡检
- **A8 运行历史或会话事件读取结果为 0 条**：列表接口 `data` 字段直接为数组，单资源查询返回顶层对象
- **A9 上传文件后取不到 id**：`POST /files` 返回的 `id` 位于顶层，无 `data` 包装
- **A10 约 30 天后部署开始失败**：百炼 File 资源保存时效为 30 天，须约每 25 天续期
- **A11 project publish 反复返回 404**：固定使用 `apply --file .openagentpack/build/agents.yaml --yes`
- **A12 报错 Project Build is missing or stale**：修改源码后须重新执行 `bl managed-agent project build`
- **A13 沙箱无法访问外网**：Environment 须声明 `networking: { type: "unrestricted" }`
- **A14 使用 Vault 保存钉钉 secret 后无法生成签名**：需本地加密的凭证应作为 File 资源挂载，不得使用 Vault

## B. 钉钉

- **B1 返回 310000**：加签实现错误（密钥位置、待签字符串、时间戳单位、base64 未 URL 编码）
- **B2 返回 -1 system error**：feedCard 图片地址无法公网访问，改用纯 markdown
- **B3 发送被限流**：机器人每分钟上限 20 条，超出后限流 10 分钟
- **B4 表格字段显示 `[object Object]`**：singleSelect 单元格读取结果为对象，须提取 name 属性
- **B5 批量建字段仅部分成功**：批量提交中不合法项导致整批不落，每批不超过 3 个
- **B6 新建字段或记录无法立即读取**：最终一致性延迟，字段约 10 秒，记录约 15 秒

## C. 去重与时效

- **C1 同一内容不同来源导致重复推送**：指纹取值对象与比较对象不一致，须同时保存两组指纹
- **C2 单一事件集中报道时某轮仅推送 1 条**：向量语义去重拦截同一事件的多条报道，须实现补位
- **C3 日报跨天去重未生效**：历史数据结构不一致，须统一使用归一化指纹比较
- **C4 实时推送包含非近期内容**：RSS 源无时效控制，须解析发布时间并按窗口过滤
- **C5 个别 RSS 源解析结果恒为 0 条**：解析器仅匹配 RSS 2.0，须同时支持 Atom
- **C6 个别源持续返回 401**：源站改为需要鉴权，从 SOURCES 中移除
- **C7 台账已载入但每轮候选全部判为新增**：`日期` 字段须建成单行文本；字段名须逐字一致；按日期逐天查询
- **C8 同一事件跨源推送多条**：依靠语义排除清单，把已推标题附在提示词后由模型判断

## D. 工程操作

- **D1 文件修改后内容未生效**：写入后须读回校验，失败则重试或改用追加写入
- **D2 环境变量修改未生效**：须重新上传并取得 file_id，再通过 API 更新部署的 resources
- **D3 多处副本不一致**：以 skill 内 runtime 目录为唯一来源
