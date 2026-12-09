# security and compliance

阿里云百炼的安全合规能力覆盖权限管理、传输加密、私网访问、内容安全护栏以及法规备案五个层面。本文面向开发者，汇总各能力的适用范围、关键配置参数与使用方式，并标注地域限制和易踩的坑。完整目录见 [安全合规](../../raw/model-user-guide/security-and-compliance.md)。

## 能力总览

| 能力 | 作用 | 主要限制 |
| --- | --- | --- |
| 权限管理 | 业务空间级模型授权、限流、用户与 API Key 管理 | 业务空间不能跨地域；默认空间不可限流 |
| API Key 防泄漏 / 泄漏排查 | 临时 Key、IP 白名单、模型范围、预算止损、日志取证 | 推理日志需事先开启，历史不可追溯 |
| 传输加密 | 对 `input` 字段做 AES + RSA 混合加密 | SDK 自动加密仅 Java / Python |
| PrivateLink 私网调用 | VPC 内直连百炼 API，流量不经公网 | 仅部分控制台地域支持 |
| 安全存储业务空间 | 数据落到客户自有 OSS / ADB / ES | 需商务开通，仅华北2（北京） |
| AI 安全护栏 | 输入输出违规内容检测 | 仅华北2（北京），文本与图片模型 |
| 备案与合规资质 | 算法备案号、大模型备案号、SOC 2 | 第三方模型备案由提供方负责 |

## 权限管理与身份模型

[权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md) 以**业务空间**为精细化管理和账单分账的最小单元，单个业务空间不能跨地域存在——各地域的"默认业务空间"也是彼此独立的空间。

三种角色的能力边界：

- **超级管理员**：阿里云主账号，或拥有 `AliyunBailianFullAccess` 系统策略的 RAM 用户。可跨空间管理模型调用/调优/部署授权、限流、用户、API Key。
- **业务空间管理员**：在编辑权限弹窗的**其他**页签勾选**管理员**。只能管理本空间的用户、页面权限和 API Key，**不能**设置模型授权与限流。
- **普通用户**：仅使用被授权的空间、页面和资源。

关键参数：

- 模型限流分为**请求数限流**与 **Token 限流**，时间单位支持 1、2、3、5、10、30、60 秒。未设置时共享账号级总配额。
- 默认业务空间无法设置模型调用/训练/部署限制，也无法限流。需要隔离时使用非默认业务空间。
- OpenAPI 接口权限三类角色均不支持自助授予，需主账号处理。

> **注意**：AI 安全护栏、模型监控、应用观测等功能的首次授权与开通建议使用**阿里云主账号**完成，RAM 超级管理员在部分入口（如中国香港地域的空间管理）权限受限。

## API Key 安全

### 防泄漏三层实践

[API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) 将风险拆为暴露时间、权限范围、异常持续时长三个因子分别压缩：

**缩短暴露时间**

- 长期 Key 仅在创建时完整显示一次，之后只能重置或重建。创建后直接写入 KMS 或部署平台 Secret，禁止经截图、聊天工具、Notebook 输出、Prompt/知识库上下文、URL 查询参数、访问日志中转。
- 客户端场景（浏览器、App、小程序）由后端签发临时 Key：前缀 `st-`，默认有效期 60 秒，`expire_in_seconds` 可设 1~1800 秒，到期自动失效且不支持提前删除。**临时 Key 继承签发它的长期 Key 的全部权限**，需要更小权限必须先收窄长期 Key。
- 定期轮换：新建 → 更新引用 → 验证 → 删除旧 Key → 更新台账。新 Key 不继承旧 Key 的权限与预算配置。

> **注意**：**2026 年 3 月 25 日及之后创建的 API Key，不会因归属 RAM 用户被删除而级联删除，仍可继续调用**。人员离岗必须单独清点并删除其名下 Key，不能以"RAM 用户已删除"认定凭证已回收。

**收窄权限范围**（Key 权限设为**自定义**后可用）

| 配置项 | 上限 | 说明 |
| --- | --- | --- |
| IP 白名单 | 50 个 IP/网段 | 默认放通全部 IPv4；填公网出口地址，不是内网地址 |
| 访问模型范围 | 30 个模型 | 受所属业务空间已授权模型约束 |

一业务一 Key、生产/测试/调试分离；高安全场景叠加 PrivateLink，使外部攻击者即使拿到 Key 也无法连通。

**预警与止损**

为账号、业务空间或单个 Key 设置月度预算与告警阈值，开启"达到预算后立即停止"后预算耗尽返回 `429`。

> **注意**：自动停止存在生效延迟，延迟期间费用仍计取；预置吞吐（PTU）溢出部分与应用产生的调用暂不支持自动停止。生产关键业务建议只做预警 + 人工处置。

### 泄漏后的排查路径

按 [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md) 的五步推进：定位并重置/删除 Key 止损 → 用量与费用锁定异常时段 → 审计日志确认调用行为 → ActionTrail 核对管理操作 → 定损取证与轮换。

排查时的数据边界：

- **模型用量**：按 API Key 分组；分钟粒度最多查 1 天、小时 7 天、天 31 天、月 12 个月。调用次数延迟约 1 分钟，Token 与费用延迟约 10 分钟。
- **审计日志**：默认开启，含 Request ID、时间、模型、Token、延迟、状态码、错误码，**不含输入输出内容**，最长查 30 天。
- **推理日志**：含完整 Prompt/Response（上限 128K），需事先在日志投递中开启并投递到自有 SLS，**只对未来数据生效，关闭期间不补录**。
- **ActionTrail**：北京地域服务名为 `百炼管控(BailianControl)`，事件名直接可读；其他地域为 `大模型服务平台百炼(SFM)`，需展开 `requestParameters.Api` 字段定位具体操作。按"百炼"筛选时两个服务名都要覆盖。

> **注意**：删除 Key 不会取消已关联的异步任务，未执行完的任务仍会继续执行并计费，需另行终止；仅创建新 Key 也不会使旧 Key 自动失效。

## 传输安全

### input 字段加密

[以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) 采用混合加密：AES 对称密钥加密 `input`（含 `messages`），RSA 公钥加密该 AES 密钥并封装在 `X-DashScope-EncryptionKey` 请求头中传输；平台在向量召回与推理时解密，并用同一 AES 密钥加密返回结果。

DashScope SDK 已封装全部逻辑，开箱即用：

```python
response = dashscope.Generation.call(
    model="qwen-plus",
    messages=[...],
    enable_encryption=True   # Java 对应 .enableEncrypt(true)
)
```

约束：SDK 自动加密**仅支持 Java 和 Python**，且不支持自定义密钥；其他语言或需自管密钥时走 HTTP 手动流程，先调用 [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md) 接口 `GET /api/v1/public-keys/latest`（Header 传 `Authorization: Bearer <API-KEY>`），响应返回 `public_key` 与 `public_key_id`。使用 SDK 时无需手动调用该接口。

### PrivateLink 私网调用

[通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md) 在客户 VPC 与百炼之间建立单向私网连接，百炼无法反向访问客户 VPC。

配置四步：

1. 控制台**设置 > 网络配置**，授权服务关联角色 `AliyunServiceRoleForBackrouterAccessNet` 并开通 PrivateLink，添加 VPC、可用区与交换机（最多 2 组，建议 2 组实现高可用）、安全组（入方向须放通 443）。创建后 1~3 分钟生效。
2. 在业务空间的**高级配置**中关联该私网连接。已关联的连接需先解绑才能删除。
3. 获取私网域名，格式 `{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com`，仅在所选 VPC 内可解析。
4. 把 `base_url` 中的公网域名替换为私网域名即可，路径不变：

```bash
curl -X POST https://{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"qwen-flash","messages":[{"role":"user","content":"你是谁？"}]}'
```

支持范围以控制台**添加私网连接**面板的地域下拉为准：北京控制台覆盖北京、上海、杭州、深圳、乌兰察布、张家口；新加坡控制台覆盖新加坡、弗吉尼亚。

> **注意**：此处的 PrivateLink 是"客户 VPC → 百炼"的正向连接，与下文安全存储业务空间使用的**反向终端节点**方向相反、用途不同，不要混用配置文档。

### 安全存储业务空间

[私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md) 系列面向已通过商务开通**安全存储业务空间**的用户，让百炼把数据读写到客户自有的 OSS、AnalyticDB PostgreSQL 和 Elasticsearch 中。整体链路：

1. [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md)：新建空间类型选**安全存储空间**，在 VPC 控制台创建**反向终端节点**，选择服务资源类型为 VPC NAT 网关的反向服务，再回百炼点击**连接**。
2. [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md)：创建 MSE 云原生网关（2核4G、2 节点、私网、启用 TLS 硬件加速），从 NLB 获取各可用区 VIP 与交换机网段填入百炼，并把 VIP 加入反向终端节点安全组入方向。
3. [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md)：OSS Bucket 必须打标签 `bailian-safe-workspace-oss-access: ReadAndWrite` 并配置 CORS 来源 `*bailian.console.aliyun.com`；ADB 选 6.0 标准版、开启向量引擎优化，授权角色 `AliyunServiceRoleForSFMAccessADB`。
4. [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md)：以 DNS 域名方式登记 ES 私网地址与端口（TLS 模式关闭），创建路由后回到资源配置页**激活**空间。

硬性前提：VPC 位于华北2（北京），可用区取 G/H/L 中任意两个且各有交换机；用于反向终端节点的安全组不配置任何出入规则、不放其他云组件。

> **注意**：OSS Bucket 停服会导致安全存储空间、知识库、审计日志、历史记录等模块不可用；Bucket 一旦被**释放**则空间不可恢复，只能重建新的安全存储空间。

## 输入输出 AI 安全护栏

[输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md) 在模型自带合规机制之外，额外识别输入输出中的违规内容，目前支持文本与图片类模型，**仅华北2（北京）地域可用**，其他地域控制台无"安全管理"菜单。

接入方式二选一：

- **请求头开关**：先购买开通并在**安全管理**页完成授权，然后设置 header（值是 JSON **字符串**，不是嵌套对象）：

```python
extra_headers={'X-DashScope-DataInspection': '{"input":"cip","output":"cip"}'}
```

- **业务空间维度开关**：由超级管理员在全局管理中为该空间开启输入/输出检测，无需改调用代码。

命中拦截时返回 HTTP 400，OpenAI 兼容模式错误码 `data_inspection_failed`，DashScope SDK 错误码 `DataInspectionFailed`，建议在业务侧单独捕获并给出兜底回复。

## 合规备案与隐私

### 备案信息

[模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md) 列出平台上各模型的算法备案号与大模型备案号，例如千问 `网信算备330110507206401230035号`、万相图像 `网信算备330110507206401230027号`、万相视频 `网信算备330106003156001240091号`。第三方模型的备案信息由提供方负责。

### 应用上架

[千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md) 给出三类场景的材料清单：

| 场景 | 所需材料 |
| --- | --- |
| C 端、无舆论属性/社会动员能力 | 模型算法备案信息截图 + 与阿里云的合作协议 |
| C 端、有舆论属性/社会动员能力 | 上述材料 + 企业自主安全评估报告 + 企业自主算法备案 |
| 企业内部使用 | 不直接适用公众服务要求，仍需关注数据安全与保密 |

备案截图在[互联网信息服务算法备案系统](https://beian.cac.gov.cn/#/index)按**备案编号**搜索后保存；合作协议通过百炼合作协议备案自助申请助手提交。

> **注意**：即使使用了阿里云已备案的模型，应用开发者仍是法规定义的"服务提供者"，需独立履行内容审核、用户保护、数据安全、标识规范等义务。备案号应以备案系统实时查询结果为准，定期核验。

### 资质与数据处理

[合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md) 说明：百炼以无保留意见通过 SOC 2 审计；客户数据不会用于模型训练；构建应用或训练模型过程中传输的数据经 AES-256 加密。同时，依据法规要求，平台会存储模型与应用调用产生的数据，具体条款见《阿里云百炼服务协议》。

> **注意**：这里的 AES-256 指平台侧的数据加密保障，与上文"input 字段加密"是两回事——后者是端到端的请求体加密，需要显式开启 `enable_encryption`，两者不能相互替代。对留存敏感数据的场景，应结合推理日志投递范围与安全存储业务空间一并评估。

## 来源文档

- [安全合规](../../raw/model-user-guide/security-and-compliance.md) · [官网](https://help.aliyun.com/zh/model-studio/security-and-compliance)
- [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/permission-management-overview)
- [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-prevention)
- [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-investigation)
- [传输安全](../../raw/model-user-guide/security-and-compliance/transmission-security.md) · [官网](https://help.aliyun.com/zh/model-studio/transmission-security)
- [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/encrypted-access-to-model-inference)
- [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md) · [官网](https://help.aliyun.com/zh/model-studio/model-interface-aes-encryption)
- [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md) · [官网](https://help.aliyun.com/zh/model-studio/access-model-studio-through-privatelink)
- [私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md) · [官网](https://help.aliyun.com/zh/model-studio/secure-storage)
- [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-an-endpoint-and-initiate-a-connection)
- [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-zone-ip)
- [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-mse)
- [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md) · [官网](https://help.aliyun.com/zh/model-studio/content-security)
- [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md) · [官网](https://help.aliyun.com/zh/model-studio/model-filing-information-publicity)
- [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-resources-in-private-network)
- [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/privacy-notice)
- [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md) · [官网](https://help.aliyun.com/zh/model-studio/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model)


