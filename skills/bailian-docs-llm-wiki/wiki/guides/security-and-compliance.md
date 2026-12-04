# security and compliance

阿里云百炼在权限管理、凭证安全、传输加密、内容合规四个层面提供安全能力，覆盖从 API Key 生命周期管理到私网隔离、输入输出内容检测、算法备案的完整链路。本页汇总各能力的适用范围、关键参数与配置方式，供开发者按需接入。

## 能力总览

| 能力 | 作用 | 地域限制 |
| --- | --- | --- |
| 权限管理（业务空间 + RAM） | 模型调用/训练/部署授权、页面权限、限流 | 全地域 |
| API Key 防泄漏与排查 | 临时 Key、IP 白名单、模型范围、预算止损、日志溯源 | 全地域（Key 按地域独立） |
| 请求体加密（AES + RSA） | `input` 字段端到端加密 | 见加密文档 |
| PrivateLink 私网调用 | 流量不经公网 | 北京 / 新加坡 / 中国香港控制台 |
| 安全存储业务空间 | 数据落到自有 OSS / ADB / ES | 仅华北2（北京），需商务开通 |
| AI 安全护栏 | 输入输出违规内容检测 | 仅华北2（北京） |
| 备案与合规资质 | 算法备案号、大模型备案号、SOC 2 | — |

## 权限管理

业务空间是精细化权限管理与账单分账的最小单元，**不能跨地域存在**，各地域的默认业务空间也是彼此独立的空间。详见 [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)。

三种角色的能力边界：

- **超级管理员**：阿里云主账号，或拥有 `AliyunBailianFullAccess` 系统策略的 RAM 用户。可跨空间管理模型授权（调用/调优/部署）、模型限流、用户、API Key。
- **业务空间管理员**：在「编辑权限 → 其他」中勾选**管理员**获得。仅管理本空间的用户、页面权限、API Key，**不能**设置模型授权与限流。
- **普通用户**：使用被授权的资源。

关键约束：

- **默认业务空间无法设置模型授权与限流**，所有模型均可调用/调优/部署。需要隔离时必须新建非默认业务空间。
- 限流支持请求数与 Token 两个维度，时间单位可选 1/2/3/5/10/30/60 秒；未设置时共享账号级总配额。
- 控制台页面权限**不影响** API Key 调用；API Key 的权限由所属业务空间的模型授权决定。
- OpenAPI 接口权限需单独处理，三类角色默认均不具备。

## API Key 安全

### 防泄漏三层实践

参见 [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)：

| 层面 | 手段 | 关键参数 |
| --- | --- | --- |
| 缩短暴露时间 | 临时 API Key（`st-` 前缀） | `expire_in_seconds`：1~1800 秒，默认 60 秒，到期自动失效，不支持提前删除 |
| 收窄权限范围 | IP 白名单 | 最多 50 个 IP/网段，默认放通全部 IPv4 |
| 收窄权限范围 | 访问模型范围 | 最多 30 个模型，受业务空间已授权模型约束 |
| 预警与止损 | 预算告警 / 达预算即停 | 账号、业务空间、单 Key 三个维度；触发后返回 429 |

临时 Key **继承签发它的长期 Key 的全部权限**，需要更小权限时应先收窄长期 Key。签发接口须校验调用方身份并限频。

> **注意**：2026 年 3 月 25 日及之后创建的 API Key，**不会因归属 RAM 用户被删除而级联删除**，仍可继续调用。人员离岗必须单独清点并删除/轮换其名下 Key。

> **注意**：「达到预算后立即停止」存在生效延迟，延迟期间费用照常计取；预置吞吐（PTU）溢出部分与应用产生的调用暂不支持自动停止。生产关键业务建议只做预警 + 人工处置。

基础实践：凭证从环境变量或 KMS 读取，禁止硬编码；CI/CD 接入 gitleaks 等扫描；维护不含完整 Key 明文的密钥台账。环境变量不是加密存储，调试时避免 `set -x`。

### 泄漏排查路径

[API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md) 给出五步法：定位并重置/删除 Key → 用量费用锁定异常时段 → 审计日志确认行为 → ActionTrail 核对管理操作 → 定损取证与轮换。

两类日志的能力边界必须分清：

| | 审计日志 | 推理日志 |
| --- | --- | --- |
| 开启方式 | 默认开启，平台侧存储 | 需事先在「日志投递」开启并投递到自有 SLS |
| 内容 | Request ID、时间、模型、Token、延迟、状态码、错误码 | 完整 Prompt / Response 及中间步骤，上限 128K |
| 时间范围 | 最长 30 天 | **只对未来数据生效**，开启前的历史调用无法追溯 |

用量查询粒度：分钟（≤1 天）、小时（≤7 天）、天（≤31 天）、月（≤12 个月）。调用次数延迟约 1 分钟，Token 与费用延迟约 10 分钟。

ActionTrail 中服务名按地域不同：北京为 **百炼管控(BailianControl)**，事件名直接显示具体操作；其他地域为 **大模型服务平台百炼(SFM)**，需展开事件查看 `requestParameters.Api` 字段。按「百炼」筛选时两个服务名都要覆盖。

其他易踩点：创建新 Key 不会使旧 Key 失效；删除 Key 不会取消已关联的异步任务，需另行终止；百炼 API Key 与阿里云 AccessKey 不是同一种凭据，AK 泄漏走 RAM 流程。

## 传输安全

### 请求体加密

采用混合加密：AES 对称加密 `input` 内容，RSA 公钥加密 AES 密钥并通过 `X-DashScope-EncryptionKey` 请求头传递；平台用同一 AES 密钥加密返回结果。详见 [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)。

SDK 方式（推荐，开箱即用）：

```python
resp = Generation.call(
    model='qwen-plus',
    messages=[{'role': 'user', 'content': '你好'}],
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    enable_encryption=True,   # Java: .enableEncrypt(true)
)
```

- SDK 自动加密**仅支持 Java 和 Python**，且不支持自定义密钥；其他语言或自定义密钥需走 HTTP 手动密钥管理。
- 手动模式先调用 `GET /api/v1/public-keys/latest` 获取 `public_key` 与 `public_key_id`，Header 传 `Authorization: Bearer <API-KEY>`。接口定义见 [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md)。

### PrivateLink 私网调用

在控制台「设置 → 网络配置」添加私网连接，将 base_url 域名替换为私网域名即可，流量全程走内网。连接为**单向设计**，百炼无法反向访问你的 VPC。

- 私网域名格式：`{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com`（公网为 `{WorkspaceId}.{RegionId}.maas.aliyuncs.com`）。
- 需在业务空间「高级配置 → 私网连接」中建立关联，未关联时 Endpoint 列为空。
- 安全组入方向必须放通 **443**；最多添加 2 个可用区与交换机，建议配满以实现故障切换。
- 创建后延迟 1~3 分钟生效；已关联业务空间的私网连接需先解绑才能删除。
- 支持地域：北京控制台覆盖北京/上海/杭州/深圳/乌兰察布/张家口；新加坡控制台覆盖新加坡/弗吉尼亚；中国香港控制台覆盖中国香港。

配置细节见 [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)。

> **注意**：PrivateLink 私网调用与「安全存储业务空间」的反向终端节点是两套不同机制——前者是你的 VPC 主动访问百炼（正向），后者是百炼访问你 VPC 内的 OSS/ADB/ES（反向）。不要混用配置文档。

### 安全存储业务空间

需联系商务开通，仅华北2（北京）。配置顺序为：创建安全存储空间 → 反向终端节点 → 可用区 IP → 私有网络资源 → MSE 网关 → 激活。

- VPC 需位于北京，可用区 G/H/L 中任选两个，每区至少一个交换机；终端节点安全组初始不配任何规则、不放其他云组件。
- MSE 云原生网关：2核4G、2 节点、启用 TLS 硬件加速、网络访问类型选**私网**，VPC 与反向终端节点一致。
- OSS Bucket 必须打标签 `bailian-safe-workspace-oss-access: ReadAndWrite`，百炼只访问已授权且带该标签的 Bucket；CORS 来源 `*bailian.console.aliyun.com`，Methods 含 GET/POST/PUT/DELETE。
- ADB PostgreSQL：6.0 标准版、开启向量引擎优化、建议高可用版，授权角色 `AliyunServiceRoleForSFMAccessADB`。
- 安全组入方向需放通 NLB 各可用区 VIP，端口范围全部（1/65535）。

> **注意**：OSS Bucket 停服会导致安全存储空间、知识库、审计日志、历史记录不可用（恢复 Bucket 可恢复）；Bucket 被**释放则不可恢复**，只能重建安全存储空间。

完整步骤见 [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md) 与 [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md)。

## 内容安全：AI 安全护栏

在模型自带合规检查之外，可接入 AI 安全护栏识别输入输出中的涉黄、涉政、广告等违规内容。**仅华北2（北京）可用**，目前支持文本与图片类模型，按模型自动匹配对应护栏服务。参见 [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)。

开通流程：购买页开通并创建服务关联角色 → 控制台「安全管理」页去授权 → 调用时设置请求头。

```json
{"X-DashScope-DataInspection": "{\"input\":\"cip\",\"output\":\"cip\"}"}
```

- 参数值是 **JSON 字符串**，不是嵌套 JSON 对象。
- OpenAI 兼容模式通过 `extra_headers` 传入；DashScope SDK 可通过自定义 `http_client` 注入。
- 命中拦截返回 HTTP 400，错误码 `data_inspection_failed`（DashScope 侧为 `DataInspectionFailed`）。
- 不想改代码可改用业务空间维度的输入/输出检测开关，由超级管理员在全局管理中开启。

## 合规与备案

### 平台资质与隐私

百炼以无保留意见通过 **SOC 2** 审计。平台承诺不将用户数据用于模型训练，传输数据经 AES-256 加密；同时依据法规要求存储模型与应用调用产生的数据。条款以《阿里云百炼服务协议》为准，见 [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)。

### 应用上架所需材料

按 [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md)：

| 场景 | 所需材料 |
| --- | --- |
| C 端、无舆论属性/社会动员能力 | 模型算法备案信息截图 + 与阿里云的合作协议 |
| C 端、有舆论属性/社会动员能力 | 上述全部 + 企业自主安全评估报告 + 企业自主算法备案 |
| 企业内部使用 | 一般不适用公众服务要求，仍需关注数据安全与保密 |

- 备案截图在[互联网信息服务算法备案系统](https://beian.cac.gov.cn/#/index)按「备案编号」搜索获取，例如千问 `网信算备330110507206401230035号`、万相图像 `网信算备330110507206401230027号`、万相视频 `网信算备310106003156001240091号`（主体为通义云启）。
- 合作协议通过「大模型百炼合作协议备案自助申请助手」提交，协议需含算法名称、应用产品或备案编号。
- 完整模型清单见 [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)，涵盖千问、万相、DeepSeek、智谱、Moonshot、MiniMax、可灵、阶跃等。

> **注意**：备案信息应以算法备案系统实时查询结果为准，文档中的表格可能滞后，建议定期核验。第三方模型备案信息由提供方负责。即使使用阿里云已备案模型，**应用开发者仍是法规定义的「服务提供者」**，需独立承担内容审核、用户保护、数据安全、标识规范等全部法定义务。

## 落地检查清单

1. 生产/测试/调试使用独立 API Key，业务隔离用非默认业务空间。
2. 客户端场景一律由后端签发临时 Key，长期 Key 不下发。
3. 高风险 Key 配置 IP 白名单 + 模型范围 + 独立预算 + 调用量突增告警。
4. 敏感场景启用 `enable_encryption` 或走 PrivateLink。
5. 需要留存调用内容用于审计的，**提前**开启推理日志投递（事后无法补录）。
6. 面向 C 端上线前完成备案材料与合作协议准备。

## 来源文档

- [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/permission-management-overview)
- [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-prevention)
- [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-investigation)
- [传输安全](../../raw/model-user-guide/security-and-compliance/transmission-security.md) · [官网](https://help.aliyun.com/zh/model-studio/transmission-security)
- [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md) · [官网](https://help.aliyun.com/zh/model-studio/model-interface-aes-encryption)
- [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/encrypted-access-to-model-inference)
- [私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md) · [官网](https://help.aliyun.com/zh/model-studio/secure-storage)
- [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-an-endpoint-and-initiate-a-connection)
- [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-zone-ip)
- [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-resources-in-private-network)
- [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-mse)
- [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md) · [官网](https://help.aliyun.com/zh/model-studio/content-security)
- [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md) · [官网](https://help.aliyun.com/zh/model-studio/model-filing-information-publicity)
- [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md) · [官网](https://help.aliyun.com/zh/model-studio/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model)
- [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/privacy-notice)
- [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md) · [官网](https://help.aliyun.com/zh/model-studio/access-model-studio-through-privatelink)


