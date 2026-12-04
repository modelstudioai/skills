# security and compliance

阿里云百炼在权限管理、凭证安全、传输加密、内容合规四个层面提供安全能力，覆盖从 API Key 生命周期管理到私网连接、推理加密、AI 安全护栏及模型备案的完整链路。本文汇总各能力的适用范围、关键参数与使用方式，帮助开发者在接入百炼时满足安全与合规要求。

## 能力总览

| 能力 | 说明 | 地域限制 |
| --- | --- | --- |
| 权限管理 | 基于业务空间的角色与模型级授权、限流 | 全地域（各地域空间独立） |
| API Key 防泄漏 / 泄漏排查 | 临时 Key、IP 白名单、轮换、预算止损、日志溯源 | 全地域 |
| 推理请求加密 | AES + RSA 混合加密 input 字段 | — |
| PrivateLink 私网调用 | VPC 内直连百炼 API，流量不经公网 | 北京、新加坡等控制台地域，见下文 |
| AI 安全护栏 | 输入输出内容违规检测 | **仅华北2（北京）** |
| 安全存储业务空间 | 数据存储在客户自有 OSS/ADB/ES 中 | 仅华北2（北京），需商务开通 |
| 合规资质与备案 | SOC 2 审计、算法备案号公示、应用上架备案指引 | — |

## 权限管理与身份体系

百炼以**业务空间**为精细化权限管理和账单分账的最小单元，单个业务空间不能跨地域存在。权限体系基于三种角色：

- **超级管理员**：阿里云主账号，或拥有 `AliyunBailianFullAccess` 系统策略的 RAM 用户。可跨空间管理用户、模型授权（调用/调优/部署）、模型限流和 API Key。
- **业务空间管理员**：拥有某业务空间"权限管理"页面访问权的 RAM 用户，可管理该空间内的用户、页面权限和 API Key，但**不能**设置模型授权与限流。
- **普通用户**：按分配的权限使用资源。

关键规则（详见[权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)）：

- 模型限流支持请求数与 Token 两个维度，时间单位可选 1/2/3/5/10/30/60 秒；未设置时共享账号级总限流配额。
- **默认业务空间无法设置模型授权与限流**，所有模型均可调用。需要隔离时应新建非默认业务空间。
- 控制台页面权限不影响 API Key 调用；API Key 的权限由所属业务空间的模型授权决定。
- OpenAPI 接口权限需单独处理，三种角色的空间权限均不覆盖。

## API Key 安全

### 防泄漏最佳实践

按"缩短暴露时间、收窄权限范围、预警与止损"三层组织，核心手段包括：

| 手段 | 关键参数 / 规则 |
| --- | --- |
| 临时 API Key（`st-` 前缀） | 默认有效期 60 秒，`expire_in_seconds` 可设 1~1800 秒；到期自动失效，不支持提前删除；**继承签发它的长期 Key 的全部权限** |
| IP 白名单 | 最多 50 个公网 IP/网段；默认放通全部 IPv4，仅创建 Key 不等于启用来源限制 |
| 访问模型范围 | 最多勾选 30 个模型，受业务空间已授权模型约束 |
| 定期轮换 | 新 Key **不会自动继承**旧 Key 的权限与预算配置，需重新设置 |
| 预算告警 | 可按账号/业务空间/单个 Key 设置月度预算；开启"达到预算后立即停止"后耗尽返回 429 |
| 私网连接 | 通过 PrivateLink 使外部攻击者即使持有 Key 也无法调用 |

客户端场景（浏览器、App、小程序）应由后端签发临时 Key，长期 Key 不下发到任何客户端。基础实践：凭证从环境变量或密钥管理服务读取、CI/CD 配置凭证扫描（如 gitleaks）、维护不含完整 Key 的密钥台账。完整方案参见[API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)。

> **注意**：2026 年 3 月 25 日及之后创建的 API Key，**不会因删除归属 RAM 用户而级联删除**，仍可继续使用。人员离岗时必须单独清点并删除或轮换其名下 Key，不能仅凭 RAM 用户已删除认定凭证已回收。

> **注意**："达到预算后立即停止"存在生效延迟，延迟期间费用仍会计取；预置吞吐（PTU）溢出部分与应用产生的调用暂不支持自动停止。生产关键业务不建议开启自动停止。

### 泄漏后的排查路径

确认泄漏后先在 API Key 管理页面**重置或删除**该 Key 止损，再按五步排查（详见[API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)）：

1. **定位并处置 Key**：重置换发新值（旧值随即失效）或删除（不可恢复）。
2. **查用量与费用**：模型用量页按 API Key 分组；调用次数延迟约 1 分钟，Token 用量与费用延迟约 10 分钟。
3. **查调用日志**：审计日志默认开启，含 Request ID、模型、状态码等字段但**不含输入输出内容**，最长查 30 天；推理日志含完整 Prompt/Response（上限 128K），需事先开启并投递到 SLS，**只对未来数据生效**。
4. **查管理操作**：通过操作审计 ActionTrail 核对 Key 的创建/删除事件。北京地域服务名为 `百炼管控(BailianControl)`，其他地域为 `大模型服务平台百炼(SFM)`，筛选时两者都要覆盖。
5. **定损、取证与恢复**：留存脱敏证据，轮换凭证并修复泄漏源。

易踩的坑：

- 仅创建新 Key **不会使旧 Key 自动失效**。
- 删除 Key **不会取消已提交的异步任务**，未执行完的任务仍会继续产生费用，需另行终止。
- 百炼 API Key 与阿里云 AccessKey（AK）不是同一种凭据；泄漏 AK 应走 RAM 的处理流程。

## 传输安全

### 推理请求加密（AES + RSA 混合加密）

对请求体中的 `input` 字段（含 `messages`）加密，防止公网传输中被窃听或篡改。机制：AES 对称密钥加密内容，RSA 公钥加密 AES 密钥后经 `X-DashScope-EncryptionKey` 请求头传输；平台用相同 AES 密钥加密响应，客户端解密获得明文。

两种接入方式（详见[以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)）：

- **DashScope SDK 自动加密**：Python 设置 `enable_encryption=True`，Java 设置 `.enableEncrypt(true)`，SDK 自动获取公钥并完成加解密。仅支持 Java 和 Python，不支持自定义密钥。
- **HTTP 手动密钥管理**：先调用 `GET /api/v1/public-keys/latest` 获取最新 RSA 公钥及 `public_key_id`（Header 携带 `Authorization: Bearer <API-KEY>`），自行实现加解密。接口详情参见[获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md)。

```python
resp = Generation.call(
    model='qwen-plus',
    messages=[{'role': 'user', 'content': '你好'}],
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    enable_encryption=True,
)
```

### PrivateLink 私网调用

在百炼控制台"设置 > 网络配置"添加私网连接，将 VPC 与百炼建立单向终端节点连接（仅允许 VPC 主动访问百炼，百炼无法反向访问 VPC）。流程：

1. 授权服务关联角色 `AliyunServiceRoleForBackrouterAccessNet` 并开通 PrivateLink。
2. 选择 VPC、可用区与交换机（建议 2 个可用区实现高可用）、安全组（入方向须允许 443）。
3. 在业务空间"高级配置"中关联私网连接。
4. 将 base_url 域名替换为私网域名 `{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com`，仅在所选 VPC 内可解析，HTTPS 443 调用。

支持范围以控制台"添加私网连接"面板为准：北京控制台支持北京/上海/杭州/深圳/乌兰察布/张家口，新加坡控制台支持新加坡/弗吉尼亚。配置细节参见[通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)。

### 安全存储业务空间

面向数据存储隔离要求高的客户（需联系商务开通，仅北京地域）：通过**反向终端节点**让百炼访问客户 VPC 内的 OSS、AnalyticDB PostgreSQL、Elasticsearch，数据落在客户自有资源中。配置顺序：创建安全存储空间 → 创建反向终端节点并确认连接 → 创建 MSE 云原生网关并配置可用区 VIP → 配置 OSS/ADB/ES → 配置 MSE 路由 → 激活空间。入口参见[私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md)。

关键约束：

- VPC 须位于北京，可用区 G/H/L 中任选两个，每可用区至少一个交换机。
- OSS Bucket 必须打标签 `bailian-safe-workspace-oss-access: ReadAndWrite`，百炼只能访问授权且带此标签的 Bucket。
- ADB 授权角色为 `AliyunServiceRoleForSFMAccessADB`。

> **注意**：OSS Bucket 停止服务会导致安全存储空间、知识库、审计日志、历史记录等模块不可用；Bucket 被**释放**则空间不可用且**无法恢复**，只能重建新的安全存储空间。

## 内容安全：AI 安全护栏

在模型自有合规检查之外，可接入 AI 安全护栏进一步识别输入输出中的违规内容。**仅华北2（北京）地域可用**，目前支持文本和图片类型模型。

接入步骤（详见[输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)）：

1. 在护栏购买页开通服务（创建服务关联角色）。
2. 在北京地域控制台"安全管理"页面完成授权（建议使用阿里云主账号一次性开通）。
3. 调用时在请求头设置检测开关，**参数值为 JSON 字符串而非嵌套对象**：

```json
{"X-DashScope-DataInspection": "{\"input\":\"cip\",\"output\":\"cip\"}"}
```

不想改代码时，可由超级管理员在业务空间管理中开启输入/输出检测开关（空间维度）。命中违规时返回 HTTP 400，错误码 `data_inspection_failed`（OpenAI 兼容模式）或 `DataInspectionFailed`（DashScope）。

## 合规资质与备案

### 平台资质与隐私

- 百炼以无保留意见通过 **SOC 2 审计**（安全、可用性、保密性）。
- 阿里云承诺**不将客户数据用于模型训练**；构建应用或训练过程中传输的数据经 AES-256 加密。
- 根据法规要求，平台会存储模型与应用调用产生的数据，具体条款见《阿里云百炼服务协议》。参见[合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)。

### 模型备案信息

平台公示所接入模型的算法备案号与大模型备案号，例如千问（网信算备330110507206401230035号）、万相图像/视频、DeepSeek、Moonshot、智谱等，完整列表见[模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)。第三方模型的备案信息由提供方负责。

> **注意**：备案信息应以[互联网信息服务算法备案系统](https://beian.cac.gov.cn/#/index)实时查询结果为准，文档中的备案号可能滞后，建议定期核验。

### 应用上架合规

依据《生成式人工智能服务管理暂行办法》，接入百炼模型的应用/小程序上架前需完成合规手续，典型场景与所需材料：

| 场景 | 所需材料 |
| --- | --- |
| 面向 C 端、无舆论属性/社会动员能力 | 模型算法备案信息截图 + 与阿里云的合作协议 |
| 面向 C 端、有舆论属性/社会动员能力 | 上述材料 + 企业自主安全评估报告 + 企业自主算法备案 |
| 企业内部使用 | 不直接适用公众服务要求，但仍需关注数据安全等内部合规 |

合作协议通过控制台"大模型百炼合作协议备案自助申请助手"提交。**即使使用阿里云提供的模型及备案信息，应用开发者仍是法规定义的"服务提供者"**，需独立履行内容审核、用户保护、数据安全、标识规范等全部法定义务。详见[千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md)。

## 限制与注意事项汇总

- AI 安全护栏、安全存储业务空间均**仅北京地域**可用；PrivateLink 支持地域以控制台面板为准。
- 各地域的 API Key 与业务空间相互独立，不能跨地域混用。
- 推理日志只记录开启之后的调用，历史调用无法追溯；未开启时只能依赖审计日志的字段级信息。
- IP 白名单不能替代凭证保密：同一出口网络内的人员或被入侵主机仍可滥用泄漏的 Key。
- 环境变量可避免硬编码但不是加密存储，生产环境应使用密钥管理服务或 Secret 注入。

## 来源文档

- [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)
- [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)
- [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)
- [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md)
- [传输安全](../../raw/model-user-guide/security-and-compliance/transmission-security.md)
- [私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md)
- [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md)
- [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md)
- [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md)
- [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md)
- [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)
- [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)
- [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md)
- [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)
- [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)
- [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)


