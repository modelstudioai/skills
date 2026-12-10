# security and compliance

阿里云百炼（Model Studio）的安全合规能力覆盖身份与权限管理、API Key 凭证保护、传输加密与私网接入、输入输出内容安全护栏，以及模型备案与合规资质公示。本页面向开发者，汇总各能力的适用地域、关键参数、接入方式与已知限制，便于在应用设计与上线前完成安全基线配置。整体索引见 [安全合规](../../raw/model-user-guide/security-and-compliance.md)。

## 能力总览

| 能力 | 作用 | 地域限制 | 主要入口 |
| --- | --- | --- | --- |
| 权限管理 | 业务空间级模型授权、限流、用户与 API Key 管理 | 全地域（空间不跨地域） | 控制台全局管理 / 业务空间管理 |
| API Key 防泄漏与排查 | 临时 Key、IP 白名单、模型范围、预算止损、日志取证 | 全地域 | API Key 管理、模型用量、模型监控、ActionTrail |
| 推理内容加密 | 对 `input` 做 AES+RSA 混合加密 | 见 SDK/HTTP 支持 | DashScope SDK / HTTP |
| PrivateLink 私网调用 | VPC 内经内网调用模型/应用 API | 北京、新加坡、弗吉尼亚、法兰克福、中国香港等控制台地域 | 控制台 **设置 > 网络配置** |
| 安全存储业务空间 | 数据落在客户自有 OSS/ADB/ES | 仅华北2（北京），需商务开通 | 业务空间管理（空间类型=安全存储空间） |
| AI 安全护栏 | 输入输出违规内容检测 | 仅华北2（北京） | 安全管理页面 / 请求头 |
| 备案与合规资质 | 算法备案号、大模型备案号、SOC 2、隐私说明 | — | 文档公示页 |

## 身份与权限管理

依据 [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)，**业务空间是精细化权限管理与账单分账的最小单元**，且不能跨地域存在（各地域的“默认业务空间”是彼此独立的空间）。

三种角色：

- **超级管理员**：阿里云主账号，或拥有 `AliyunBailianFullAccess` 系统策略的 RAM 用户；可跨空间管理模型授权/限流、用户、API Key。
- **业务空间管理员**：在“编辑权限 > 其他”中勾选**管理员**的 RAM 用户；管理本空间用户、页面权限与 API Key，隐含该空间全部页面访问权。
- **普通用户**：仅使用被授权的空间、页面与资源。

模型维度的授权（仅超级管理员可配置）：

| 授权项 | 说明 |
| --- | --- |
| 模型调用 | 控制该模型在本空间可否经控制台/API 调用，并设置请求数限流与 Token 限流 |
| 模型训练 | 控制该模型可否在本空间调优及调优后部署 |
| 模型部署 | 控制该模型可否在本空间直接部署 |

限流时间单位支持 1、2、3、5、10、30、60 秒；**未设置限流时该空间共享账号级总配额**。

> **注意**：默认业务空间无法设置模型调用/训练/部署限制，也无法限流。需要权限隔离或独立成本核算的业务，必须新建非默认业务空间。

> **注意**：文档中的权限对照表将 “OpenAPI 接口权限” 标为三种角色均“不支持”，但同一文档正文又说明超级管理员可通过 ModelStudio OpenAPI 创建/查询/删除业务空间并配置模型授权与限流。两处口径不一致，实际以控制台与 OpenAPI 授权页面的当前能力为准。

## API Key 安全

### 防泄漏基线

[API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) 将风险拆为泄漏概率、暴露时间、单次权限范围、异常持续时长四个因子，对应三层手段：

**1. 缩短暴露时间**

- 长期 Key 仅创建时完整展示一次，直接写入 KMS 或部署平台 Secret，不经截图/聊天/文档中转；禁止出现在前端产物、代码仓库、Notebook 输出、Prompt/知识库/Agent 上下文、URL 查询参数、日志与异常堆栈中。
- 客户端（浏览器/App/小程序）场景由后端签发**临时 API Key**（`st-` 前缀）：默认有效期 60 秒，`expire_in_seconds` 可设 1~1800 秒，到期自动失效，**不支持提前删除**，且**继承签发用长期 Key 的全部权限**。
- 定期轮换：新建 → 更新引用 → 验证 → 删除旧 Key → 更新台账。**新 Key 不继承旧 Key 的权限与预算配置**。

**2. 收窄权限范围**

- 一业务一 Key、一环境一 Key；Key 的调用范围受归属业务空间约束。
- 权限设为**自定义**后可配置：IP 白名单（最多 50 个，默认放通全部 IPv4，需填公网出口地址）、访问模型范围（最多 30 个，受空间已授权模型约束）。
- 高安全场景叠加 PrivateLink 私网调用。

**3. 预警与止损**

- 为账号/业务空间/单个 Key 设置月度预算与阈值；开启“达到预算后立即停止”后耗尽将返回 `429`。

> **注意**：“达到预算后立即停止”存在生效延迟，延迟期间仍计费；预置吞吐（PTU）溢出部分与应用调用暂不支持自动停止，生产关键业务不建议开启自动停止。

> **注意**：2026 年 3 月 25 日及之后创建的 API Key **不会因归属 RAM 用户被删除而级联删除**，仍可继续调用。人员离岗必须单独清点并删除/轮换其名下 Key。

### 泄漏排查路径

[API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md) 给出五步法：

1. **定位并止损**：API Key 管理页面执行**重置**（换发新值，旧值失效）或**删除**（不可恢复）；仅在观察期才用“编辑”收窄权限。
2. **查用量与费用**：模型用量页面按 **API Key** 分组。粒度限制：分钟最多 1 天、小时最多 7 天、天最多 31 天、月最多 12 个月；调用次数延迟约 1 分钟，Token 与费用延迟约 10 分钟。
3. **查调用日志**：
   - **审计日志**默认开启，含 Request ID、时间、模型、Token、延迟、状态码、错误码，**不含输入输出内容**，最长查询 30 天。
   - **推理日志**含完整 Prompt/Response（上限 128K），需事先在“日志投递”开启并投递到自有 SLS，**只对未来数据生效，历史不可追溯**。
4. **查管理操作**：ActionTrail 中北京地域服务名为 `百炼管控(BailianControl)`，其他地域为 `大模型服务平台百炼(SFM)`（需展开 `requestParameters.Api` 定位具体操作），按「百炼」筛选时两个服务名都要覆盖。
5. **定损、取证、轮换与修复泄漏源**。

> **注意**：删除 Key 不会取消已关联的异步任务，未完成任务仍会继续执行并计费，需另行终止；仅创建新 Key 不会使旧 Key 自动失效。

> **注意**：关于 Key 明文可见性两篇文档口径不同——防泄漏文档称“仅创建时完整显示一次”，排查文档补充“部分旧版 Key 仍可在列表中直接复制”。以控制台列表实际提供的能力为准。

## 传输安全

### 推理内容加密（AES + RSA 混合加密）

[以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) 描述的流程：客户端生成 AES 密钥加密 `input`（含 `messages`），用平台托管的 RSA 公钥加密该 AES 密钥并封装在 `X-DashScope-EncryptionKey` 请求头；平台在向量召回与推理时解密，并用同一 AES 密钥加密返回结果，客户端解密得到明文。

**SDK 方式（推荐）**：仅支持 Java 与 Python，不支持自定义密钥。

```python
response = dashscope.Generation.call(
    model="qwen-plus",
    messages=[...],
    enable_encryption=True,   # Java: .enableEncrypt(true)
)
```

**HTTP 方式（手动密钥管理）**：先获取最新公钥，再自行完成加解密。

```bash
curl -X GET 'https://dashscope.aliyuncs.com/api/v1/public-keys/latest' \
  --header 'Authorization: Bearer $DASHSCOPE_API_KEY'
```

返回 `data.public_key` 与 `data.public_key_id`（详见 [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md)）。使用 DashScope SDK 时无需手动调用该接口。

### PrivateLink 私网调用

[通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md) 适用于普通业务空间，流量全程走阿里云内网，连接为**单向**（百炼不能反向访问您的 VPC）。

配置四步：

1. 控制台 **设置 > 网络配置**：授权服务关联角色 `AliyunServiceRoleForBackrouterAccessNet`、开通 PrivateLink，添加 VPC、可用区与交换机（最多 2 个，建议 2 个以实现高可用）、安全组（入方向放通 443）。创建成功后约 1~3 分钟生效。
2. 在业务空间**高级配置**中关联该私网连接（解绑后才能删除私网连接）。
3. 获取私网域名：`{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com`，仅在所选 VPC 内可解析。
4. 替换 `base_url` 中的公网域名 `{WorkspaceId}.{RegionId}.maas.aliyuncs.com` 后在 VPC 内发起调用：

```bash
curl -X POST https://{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"qwen-flash","messages":[{"role":"user","content":"你是谁？"}]}'
```

### 安全存储业务空间（数据落在客户自有资源）

[私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md) 系列面向**已申请开通安全存储业务空间**的用户（需联系商务），与上面的 PrivateLink 方向相反：使用**反向终端节点**，让百炼访问您 VPC 内的 OSS / AnalyticDB PostgreSQL / Elasticsearch。

配置顺序：

1. [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md)：新建空间类型选“安全存储空间”，在 VPC 控制台创建反向终端节点（服务资源类型 VPC NAT 网关、服务类型反向、IPv4），回到百炼点击“连接”。
2. [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md)：创建 MSE 云原生网关（2核4G、2 节点、私网、启用 TLS 硬件加速），从 NLB 获取各可用区 VIP 与交换机网段并回填；将 VIP 加入反向终端节点安全组入方向。
3. [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md)：
   - OSS Bucket 需打标签 `bailian-safe-workspace-oss-access: ReadAndWrite`，并配置 CORS 来源 `*bailian.console.aliyun.com`（GET/POST/PUT/DELETE）。
   - ADB PostgreSQL：6.0 标准版、建议高可用版、开启向量引擎优化，授权角色 `AliyunServiceRoleForSFMAccessADB`。
   - Elasticsearch：同 VPC 内实例。
4. [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md)：以 DNS 域名方式登记 ES 私网地址与端口（TLS 模式关闭），创建路径 `/` 的单服务路由并发布，最后在资源配置页点击**激活**。

> **注意**：安全存储链路的可用区要求在不同文档中不一致——终端节点文档要求可用区 G/H/L 中任选两个，而 ADB 购买指引给出 G/H/I。请以控制台实际可选可用区为准，并保证反向终端节点、MSE 网关与存储实例落在同一 VPC 且可用区可对齐。

> **注意**：OSS Bucket 停服会导致安全存储空间、知识库、审计日志、历史记录等模块不可用；Bucket 被释放则**不可恢复**，只能重建安全存储空间。

## 输入输出 AI 安全护栏

[输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md) 在模型自有合规检查之外，接入 AI 安全护栏服务对输入/输出做违规内容识别，目前支持文本与图片类模型，按模型自动匹配对应护栏服务。

接入步骤：购买页开通服务并创建服务关联角色 → 在**安全管理**页面“去授权” → 调用时设置请求头，或改用业务空间维度开关（由超级管理员在全局管理中开启输入/输出检测，免改代码）。

```json
{"X-DashScope-DataInspection": "{\"input\":\"cip\",\"output\":\"cip\"}"}
```

**参数值必须是 JSON 字符串，而非嵌套 JSON 对象。** OpenAI 兼容模式通过 `extra_headers` 传入；DashScope SDK 可通过自定义 `http_client` 的默认 headers 传入。

命中拦截时返回 HTTP 400，`code` 为 `data_inspection_failed`（DashScope 侧为 `DataInspectionFailed`），message 提示输入或输出可能包含不当内容。

> **注意**：AI 安全护栏**仅华北2（北京）可用**，其他地域控制台不显示“安全管理”菜单；业务空间维度的输入/输出检测开关同样仅北京地域可配置。跨地域部署的应用需自行实现内容审核。

## 合规备案与资质

- **备案号公示**：[模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md) 列出千问、万相、DeepSeek、Moonshot、MiniMax、可灵等模型的算法备案号与大模型备案号。第三方模型备案信息由提供方负责。
- **应用上架备案**：[千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md) 给出三类场景的材料清单：
  - 面向 C 端、无舆论属性/社会动员能力：模型算法备案信息 + 应用主体与阿里云的合作协议（通过自助申请助手提交）。
  - 面向 C 端、有舆论属性/社会动员能力：上述材料 + 企业自主完成的安全评估报告 + 企业自主完成的算法备案。
  - 企业内部使用：不直接适用向公众提供服务的条款，但仍需满足数据安全与保密要求。
  - 备案截图需在[互联网信息服务算法备案系统](https://beian.cac.gov.cn/#/index)按“备案编号”查询后保存完整页面。
- **资质与隐私**：[合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md) 说明百炼以无保留意见通过 SOC 2 审计；阿里云不会将您的数据用于模型训练，传输数据经 AES-256 加密；同时依据法规要求会存储模型与应用调用产生的数据。

> **注意**：使用百炼模型并不转移合规主体责任——应用/小程序开发者仍是《生成式人工智能服务管理暂行办法》定义的“服务提供者”，需独立履行内容审核、用户保护、数据安全、标识规范等义务。备案号应以备案系统实时查询结果为准，定期核验。

## 落地检查清单

1. 生产业务使用非默认业务空间，按需开启模型授权与限流。
2. 一业务一 Key；自定义权限并配置 IP 白名单与模型范围；凭证托管在 KMS/Secret，CI/CD 加入凭证扫描。
3. 客户端场景改用临时 API Key，签发接口做鉴权与频率限制。
4. 敏感内容调用启用 `enable_encryption` / `X-DashScope-EncryptionKey`；网络敏感场景叠加 PrivateLink。
5. 北京地域接入 AI 安全护栏；其他地域自建审核链路。
6. **提前**开启推理日志投递（SLS），否则事件发生后无法追溯输入输出。
7. 配置预算告警与模型监控告警；离岗/下线时单独回收 Key。
8. 上架前完成备案材料与合作协议准备，并留存备案系统截图。

## 来源文档

- [安全合规](../../raw/model-user-guide/security-and-compliance.md) · [官网](https://help.aliyun.com/zh/model-studio/security-and-compliance)
- [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/permission-management-overview)
- [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-prevention)
- [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-investigation)
- [传输安全](../../raw/model-user-guide/security-and-compliance/transmission-security.md) · [官网](https://help.aliyun.com/zh/model-studio/transmission-security)
- [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md) · [官网](https://help.aliyun.com/zh/model-studio/model-interface-aes-encryption)
- [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/encrypted-access-to-model-inference)
- [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md) · [官网](https://help.aliyun.com/zh/model-studio/access-model-studio-through-privatelink)
- [私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md) · [官网](https://help.aliyun.com/zh/model-studio/secure-storage)
- [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-an-endpoint-and-initiate-a-connection)
- [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-zone-ip)
- [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-resources-in-private-network)
- [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-mse)
- [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md) · [官网](https://help.aliyun.com/zh/model-studio/content-security)
- [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md) · [官网](https://help.aliyun.com/zh/model-studio/model-filing-information-publicity)
- [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md) · [官网](https://help.aliyun.com/zh/model-studio/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model)
- [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/privacy-notice)


