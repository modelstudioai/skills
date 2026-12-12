# security and compliance

阿里云百炼的安全合规能力覆盖四个层面：**身份与权限**（RAM 角色 + 业务空间隔离 + API Key 权限收窄）、**传输与网络**（input 字段混合加密、PrivateLink 私网调用、安全存储业务空间）、**内容安全**（AI 安全护栏输入输出检测）、**合规备案**（SOC 2 资质、算法/大模型备案号、应用上架材料）。本文按开发者接入视角汇总各能力的开关位置、关键参数与限制，多数能力需要在控制台一次性授权后才在 API 侧生效。

## 能力总览

| 能力 | 作用 | 地域限制 | 生效方式 |
| --- | --- | --- | --- |
| 业务空间权限管理 | 模型调用/训练/部署授权、限流、用户与页面权限 | 空间不跨地域 | 控制台全局管理菜单 |
| API Key 权限收窄 | IP 白名单、模型范围、临时 Key | 各地域 Key 独立 | Key 创建/编辑面板 |
| 请求体加密 | 对 `input` 做 AES+RSA 混合加密 | — | SDK 开关或 HTTP 请求头 |
| PrivateLink 私网调用 | 流量不经公网 | 见下文地域表 | 控制台网络配置 + 关联业务空间 |
| 安全存储业务空间 | 数据落到自有 OSS/ADB/ES | 仅华北2（北京），需商务开通 | 反向终端节点 + MSE 网关 |
| AI 安全护栏 | 输入输出违规内容检测 | 仅华北2（北京） | 请求头或业务空间开关 |

## 身份与权限管理

详见 [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)。

**三种角色：**

- **超级管理员**：阿里云主账号，或拥有 `AliyunBailianFullAccess` 系统策略的 RAM 用户。可跨地域、跨空间管理模型授权与限流、用户、API Key，并可通过 ModelStudio OpenAPI 管理业务空间。
- **业务空间管理员**：在业务空间「编辑权限 → 其他」中勾选**管理员**的 RAM 用户，可管理本空间用户、页面权限与 API Key，但不能改模型授权与限流。
- **普通用户**：仅使用被授权的资源。

**业务空间是精细化权限与分账的最小单元**，关键约束：

- 单个业务空间不能跨地域，各地域的默认业务空间是彼此独立的空间。
- **默认业务空间无法做模型调用/训练/部署限制，也无法限流**；需要隔离时必须新建非默认业务空间。
- 限流在「模型列表 → 当前空间限流」中分别设置请求数与 Token 数，时间单位支持 1、2、3、5、10、30、60 秒；未设置时共享账号级总配额。

> **注意**：权限对照表将「OpenAPI 接口权限」标为三种角色均"不支持"，但同一文档正文又说明超级管理员可通过 ModelStudio OpenAPI 管理业务空间、且 OpenAPI 接口权限需由阿里云主账号添加。以正文为准：OpenAPI 权限属于需主账号单独授予的项，不在业务空间角色体系内。

## API Key 安全

### 防泄漏配置

参见 [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)。

| 手段 | 关键参数/上限 | 说明 |
| --- | --- | --- |
| 临时 API Key（`st-` 前缀） | `expire_in_seconds`：1~1800，默认 60 | 由后端用长期 Key 通过 OpenAPI 签发，前端直连使用；到期自动失效，**不支持提前删除**；继承签发它的长期 Key 的全部权限 |
| IP 白名单 | 最多 50 个 IP/网段 | 权限设为**自定义**后可配；默认放通全部 IPv4，需填百炼看到的公网出口地址（NAT/代理场景不是内网地址） |
| 访问模型范围 | 最多 30 个模型 | 受业务空间已授权模型约束，防止泄漏后被用于高成本模型 |
| 预算与告警 | 账号/业务空间/单 Key 维度 | 开启「达到预算后立即停止」后耗尽返回 **429** |
| 私网连接 | — | Key 泄漏后外部网络不连通即无法调用 |

基础实践：凭证从环境变量或 KMS/Secret 注入读取，禁止硬编码；CI/CD 接入 gitleaks 等凭证扫描；维护含 Key ID、用途、负责人、最近轮换时间的台账（台账不存完整 Key）；一业务一 Key、生产与测试分离。

**轮换要点**：新 Key 不会继承旧 Key 的权限与预算，也不会自动使旧 Key 失效，必须单独删除旧 Key 并验证其无法调用。

> **注意**：**2026 年 3 月 25 日及之后创建的 API Key，不会因归属 RAM 用户被删除而级联删除，仍可继续使用**。离岗回收必须显式清点并删除/轮换该用户名下的 Key。

> **注意**：「达到预算后立即停止」存在生效延迟，延迟期间仍计费；预置吞吐（PTU）溢出部分与应用产生的调用暂不支持自动停止。生产关键业务建议只做预警 + 人工处置。

### 泄漏后的排查路径

参见 [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)，五步：定位并重置/删除 Key 止损 → 用量与费用锁定异常时段 → 调用日志确认行为 → ActionTrail 核对管理操作 → 定损、轮换、修复泄漏源。

| 信息源 | 能得到什么 | 边界 |
| --- | --- | --- |
| API Key 管理页 | Key ID、脱敏值、描述、归属账号、创建时间；重置/编辑/删除 | 各地域 Key 独立，不可跨地域混用 |
| 模型用量（按 API Key 分组） | 调用次数、Token、金额 | 粒度：分钟≤1 天、小时≤7 天、天≤31 天、月≤12 月；调用次数延迟约 1 分钟，Token/费用约 10 分钟 |
| 审计日志（默认开启） | Request ID、时间、模型、Token、延迟、状态码、错误码 | 最长查 30 天，**不含输入输出内容** |
| 推理日志（需预先开启） | 完整 Prompt/Response 及中间步骤，上限 128K | 需投递到自有 SLS（涉及授权与费用）；**只对未来数据生效，历史不可追溯** |
| 操作审计 ActionTrail | Key 的创建、删除等管理事件 | 北京服务名为 `百炼管控(BailianControl)`，其他地域为 `大模型服务平台百炼(SFM)`，需展开 `requestParameters.Api` 定位具体操作 |

易踩坑：删除 Key **不会取消已关联的异步任务**，未执行完的任务继续计费，需另行终止；境外 IP、用量突增只是核查信号，不是泄漏定案证据。

> **注意**：关于完整 Key 能否再次查看，两篇文档口径不同——防泄漏文档称"新建 Key 仅创建时完整显示一次"，排查文档补充"部分旧版 Key 仍可在列表中直接复制"。以控制台列表实际提供的能力为准，新接入一律按"仅显示一次"设计凭证保存流程。

## 传输安全

### 请求体加密（混合加密）

参见 [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)。数据用 AES 对称密钥加密 `input`（含 `messages`），AES 密钥再用平台托管的 RSA 公钥加密，随请求头 `X-DashScope-EncryptionKey` 传入；平台在向量召回与推理时解密，并用同一 AES 密钥加密返回结果，客户端解密得到明文。

**SDK 方式（推荐）**：仅支持 Java 与 Python，且不支持自定义密钥。

```java
GenerationParam param = GenerationParam.builder()
    .model("qwen-plus")
    .enableEncrypt(true)   // Java
    .build();
```

```python
resp = dashscope.Generation.call(
    model='qwen-plus',
    messages=[{'role': 'user', 'content': '你好'}],
    enable_encryption=True,   # Python
)
```

**HTTP / 其他语言**：需自行管理密钥，先调用 [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md) 接口取最新公钥：

```bash
curl -X GET 'https://dashscope.aliyuncs.com/api/v1/public-keys/latest' \
  --header 'Authorization: Bearer $DASHSCOPE_API_KEY'
```

响应 `data` 中返回 `public_key`（RSA 公钥值）与 `public_key_id`（公钥 ID），二者需随加密请求一并提交。使用 DashScope SDK 时无需手动调用该接口。

### PrivateLink 私网调用

参见 [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)。连接为**单向**：仅允许您的 VPC 主动访问百炼。

配置流程：控制台「设置 → 网络配置」→ 授权服务关联角色 `AliyunServiceRoleForBackrouterAccessNet` 并开通 PrivateLink → 添加私网连接（地域、VPC、可用区与交换机、安全组）→ 在业务空间「高级配置 → 私网连接」中关联 → 获取私网域名 → 替换 `base_url` 验证。

关键参数：

- 可用区+交换机**最多 2 组**，建议配 2 组实现故障切换；每组占用交换机一个内网 IP。
- 安全组入方向必须放通 **443/HTTPS**。
- 创建成功后约 **1~3 分钟**生效；已关联业务空间的私网连接需先解绑才能删除。
- 域名：公网 `{WorkspaceId}.{RegionId}.maas.aliyuncs.com` → 私网 `{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com`，仅在所选 VPC 内可解析。

支持地域（以控制台面板下拉为准）：北京控制台支持北京、上海、杭州、深圳、乌兰察布、张家口；新加坡控制台支持新加坡、弗吉尼亚；中国香港控制台支持中国香港。

> **注意**：加密调用与 AI 安全护栏的示例使用 `dashscope.aliyuncs.com`，而私网调用示例使用 `{WorkspaceId}.{RegionId}.maas.aliyuncs.com` 形态的域名。切换到私网时只替换域名部分，路径（如 `/compatible-mode/v1`）与请求头保持不变，并确认所在地域/网关是否同时支持加密与护栏能力。

### 安全存储业务空间（反向终端节点）

面向需将数据落到自有存储的场景，需商务申请开通，**仅华北2（北京）**。链路与上面的正向 PrivateLink 方向相反：百炼侧通过反向终端节点访问您 VPC 内的 OSS/ADB/ES。

顺序为：[配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md) → [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md) → [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md) → [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md) → 在资源配置页「激活」。

要点：

- 反向终端节点服务资源类型为 VPC NAT 网关、服务类型「反向」、IPv4；创建后需在百炼侧点「连接」，状态变为「已连接」。
- MSE 云原生网关：2 核 4G、2 节点、启用 TLS 硬件加速、网络访问类型「私网」、与反向终端节点同 VPC；从 NLB 获取各可用区 VIP，填入百炼「可用区 IP 配置」，并将 VIP 加入反向终端节点安全组入方向（端口全部 1/65535）。
- OSS Bucket 必须打标签 `bailian-safe-workspace-oss-access: ReadAndWrite`，百炼只访问已授权且带该标签的 Bucket；CORS 来源 `*bailian.console.aliyun.com`，Methods 含 GET/POST/PUT/DELETE。
- ADB PostgreSQL：6.0 标准版、开启向量引擎优化、建议高可用版；授权角色 `AliyunServiceRoleForSFMAccessADB`。
- **OSS Bucket 停服会导致安全存储空间、知识库、审计日志、历史记录不可用；Bucket 被释放则不可恢复，只能重建安全存储空间。**

> **注意**：可用区要求在不同文档中不一致——终端节点文档要求 VPC 覆盖可用区 G/H/L 中任意两个，而 ADB 购买指引给出的是 G/H/I。实际以控制台可选可用区与交换机为准，核心约束是「反向终端节点、MSE 网关、存储实例位于同一 VPC 且可用区尽量对齐」。

## 输入输出 AI 安全护栏

参见 [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)。在模型自身合规机制之外，叠加对输入/输出违规内容（涉黄、涉政、广告等）的检测，目前支持**文本与图片类型模型**，按模型自动匹配对应护栏服务。

启用三步：购买页开通并创建服务关联角色 → 控制台「安全管理」页去授权（**授权后不可取消**）→ 调用时带请求头，或由超级管理员在全局设置为业务空间开启输入/输出检测开关（免改代码）。

```python
completion = client.chat.completions.create(
    model="qwen-plus",
    messages=[...],
    extra_headers={
        'X-DashScope-DataInspection': '{"input":"cip","output":"cip"}'
    }
)
```

- `X-DashScope-DataInspection` 的值必须是 **JSON 字符串**，不是嵌套 JSON 对象。
- 命中拦截时：OpenAI 兼容模式返回 HTTP **400**，`code`/`type` 为 `data_inspection_failed`；DashScope 原生返回错误码 `DataInspectionFailed`。业务侧需对该错误做兜底文案，不要按普通 5xx 重试。
- **仅华北2（北京）可用**，其他地域控制台无「安全管理」菜单。

## 合规资质与备案

### 平台侧承诺

参见 [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)：百炼以无保留意见通过 **SOC 2** 审计；**不会将您的数据用于模型训练**；传输数据经 AES-256 加密；同时依据法规要求存储模型与应用调用产生的数据，具体以《阿里云百炼服务协议》数据处理条款为准。

### 模型备案号

[模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md) 列出各模型的算法备案号与大模型备案号，常用示例：

| 模型 | 算法名称 | 算法备案号 |
| --- | --- | --- |
| 千问 | 达摩院交互式多能型合成算法 | 网信算备330110507206401230035号 |
| 万相（图像） | 达摩院图像合成算法 | 网信算备330110507206401230027号 |
| 万相（视频） | 通义万相视频生成算法 | 网信算备330106003156001240091号 |

大模型备案号如通义千问 `ZheJiang-TongYiQianWen-20230901`。**第三方模型的备案信息由提供方负责**，备案状态应以互联网信息服务算法备案系统实时查询结果为准，建议定期核验。

### 应用上架所需材料

参见 [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md)：

- **面向 C 端、无舆论属性/社会动员能力**：模型算法备案系统截图 + 应用主体与阿里云的合作协议（通过百炼合作协议备案自助申请助手提交）。
- **面向 C 端、有舆论属性/社会动员能力**：在上述基础上，企业还需自主完成安全评估报告与算法备案。
- **企业内部使用**：不直接适用向公众提供服务的条款，但仍需关注数据安全与保密要求。

> **注意**：即使使用了阿里云已备案的模型与备案信息，应用/小程序开发者仍是《生成式人工智能服务管理暂行办法》定义的"服务提供者"，需独立履行内容审核、用户保护、数据安全、标识规范等义务并承担法律责任。平台文档不构成法律意见。

## 接入检查清单

1. 需要模型级隔离或独立成本核算 → 新建**非默认业务空间**并配置模型授权与限流。
2. 一业务一 Key，权限设为自定义并配置 IP 白名单与模型范围；客户端场景改用临时 `st-` Key。
3. 敏感请求开启 `enableEncrypt` / `enable_encryption`；高网络要求场景叠加 PrivateLink。
4. 北京地域按需开通 AI 安全护栏，并在代码中处理 `data_inspection_failed`。
5. **提前开启推理日志投递**——泄漏排查时历史输入输出无法补录。
6. 配置预算告警与模型监控告警，建立密钥台账与定期轮换流程。

## 来源文档

- [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/permission-management-overview)
- [安全合规](../../raw/model-user-guide/security-and-compliance.md) · [官网](https://help.aliyun.com/zh/model-studio/security-and-compliance)
- [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-investigation)
- [传输安全](../../raw/model-user-guide/security-and-compliance/transmission-security.md) · [官网](https://help.aliyun.com/zh/model-studio/transmission-security)
- [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/encrypted-access-to-model-inference)
- [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md) · [官网](https://help.aliyun.com/zh/model-studio/model-interface-aes-encryption)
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
- [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-prevention)


