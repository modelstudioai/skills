# security and compliance

阿里云百炼的安全合规体系覆盖权限管理、传输加密、私网访问、内容安全护栏与合规备案五个层面。平台已通过 SOC 2 审计，承诺不将用户数据用于模型训练，传输数据经 AES-256 加密存储。本文汇总各安全能力的配置方式、关键参数与使用限制，帮助开发者在生产环境中正确落地安全策略。

## 权限管理与身份体系

百炼以**业务空间**为最小权限管理单元，按地域隔离资源（单个业务空间不能跨地域）。权限基于三种角色，详见[权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)：

| 能力 | 超级管理员 | 业务空间管理员 | 普通用户 |
| --- | --- | --- | --- |
| 模型调用授权 & 限流 | ✅ | ❌ | ❌ |
| 模型调优 / 部署授权 | ✅ | ❌ | ❌ |
| 用户管理 / 页面管理 / API Key 管理 | ✅ | ✅ | ❌ |
| OpenAPI 接口权限 | ❌（需主账号） | ❌ | ❌ |

关键要点：

- **超级管理员** = 阿里云主账号，或拥有 `AliyunBailianFullAccess` 系统策略的 RAM 用户，可跨空间、跨地域管理。
- **默认业务空间无法设置模型调用限制和限流**，所有部署范围内模型均可调用；需要精细化控制时请创建非默认业务空间。
- 空间级限流支持请求数与 Token 两个维度，时间单位可选 1/2/3/5/10/30/60 秒；未设置时共享账号级总配额。
- AI 安全护栏开关、模型监控等功能的开通建议使用主账号一次性授权。

## API Key 安全

### 防泄漏实践

参考 [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)，从三个层面压缩泄漏影响：

**1. 缩短暴露时间**

- 长期 Key 仅创建时完整显示一次，立即存入 KMS 或部署平台 Secret 管理；禁止硬编码、放入前端产物、代码仓库、Prompt/知识库、URL 参数或日志。
- 客户端场景（浏览器/App/小程序）由后端签发**临时 API Key**（`st-` 前缀）：默认有效期 60 秒，`expire_in_seconds` 可设 1~1800 秒，到期自动失效，不支持提前删除。**临时 Key 继承签发它的长期 Key 的全部权限**。
- 定期轮换：新 Key 不会自动继承旧 Key 的权限与预算配置，需重新设置；验证新 Key 后删除旧 Key。

> **注意**：2026 年 3 月 25 日及之后创建的 API Key，删除归属 RAM 用户后**不会级联删除**，仍可继续使用。人员离岗时必须单独清点并删除其名下 Key，不能仅凭 RAM 用户已删除认定凭证已回收。

**2. 收窄权限范围**

- 一业务一 Key，生产/测试/调试环境分离。
- Key 权限设为**自定义**后可配置：**IP 白名单**（最多 50 个公网出口 IP/网段，默认放通全部 IPv4）、**访问模型范围**（最多 30 个模型，受业务空间授权约束）。
- NAT/代理场景填写百炼实际看到的公网出口地址，而非内网地址。

**3. 预警与止损**

- 为账号/业务空间/单个 Key 设置月度预算与告警阈值；开启"达到预算后立即停止"后，预算耗尽返回 429。

> **注意**："达预算即停"存在生效延迟，延迟期间费用仍会计取；PTU 溢出部分与应用产生的调用暂不支持自动停止。生产关键业务建议预警 + 受控处置，而非自动停止。

### 泄漏排查流程

疑似泄漏时按 [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md) 的五步路径处理：

1. **止损**：在 API Key 管理页面重置或删除泄漏 Key（编辑收窄权限仅适合观察期）。
2. **锁定异常时段**：模型用量页按 API Key 分组，小时粒度回看 7 天、天粒度回看 31 天。Token 用量与费用数据延迟约 10 分钟。
3. **确认调用行为**：审计日志默认开启（保留最长 30 天），记录 Request ID、模型、状态码等但**不含输入输出内容**；推理日志含完整 Prompt/Response（上限 128K），需事先开启并投递到 SLS，**只对未来数据生效，历史调用无法追溯**。
4. **核对管理操作**：通过 ActionTrail 查 Key 的创建/删除事件。北京地域服务名为 `百炼管控(BailianControl)`，其他地域为 `大模型服务平台百炼(SFM)`，筛选时两者都要覆盖。
5. **定损恢复**：轮换凭证并修复泄漏源。

> **注意**：删除 Key 不会取消已关联的异步任务，未执行完的任务仍会继续执行并产生费用，需另行终止。仅创建新 Key 也不会使旧 Key 自动失效。

## 传输安全

### 请求体加密（混合加密）

对 `input` 字段采用 AES + RSA 混合加密，防止公网传输被窃听篡改，详见[以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)。流程：生成 AES 密钥加密 input → 用平台 RSA 公钥加密 AES 密钥 → 通过 `X-DashScope-EncryptionKey` 请求头传入 → 响应使用同一 AES 密钥加密，客户端解密。

**DashScope SDK 自动加密**（推荐）：

```python
response = dashscope.Generation.call(
    model="qwen-plus",
    messages=[...],
    enable_encryption=True,   # Java SDK 为 .enableEncrypt(true)
)
```

限制：SDK 自动加密**仅支持 Java 和 Python**，且不支持自定义密钥；其他语言或自定义密钥需走 HTTP 手动密钥管理。

手动获取公钥接口见[获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md)：

```bash
curl -X GET 'https://dashscope.aliyuncs.com/api/v1/public-keys/latest' \
  --header 'Authorization: Bearer $DASHSCOPE_API_KEY'
```

返回 `public_key` 与 `public_key_id`，加密前须获取最新公钥。

### PrivateLink 私网调用

在 VPC 与百炼之间建立私网连接，流量全程走阿里云内网，即使 Key 泄漏，网络不通的外部攻击者也无法调用。配置见[通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)：

1. 控制台 **设置 > 网络配置** 添加私网连接：授权服务关联角色 `AliyunServiceRoleForBackrouterAccessNet`、开通 PrivateLink、选择 VPC/可用区/交换机/安全组（入方向须放通 443）。建议配置 2 个可用区实现高可用。
2. 在业务空间**高级配置**中关联私网连接。
3. 获取私网域名 `{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com`，替换 API base_url 中的公网域名即可，仅在所选 VPC 内可解析。

连接为单向设计：仅允许您的 VPC 主动访问百炼，百炼无法反向访问您的 VPC。添加后约 1~3 分钟生效；已关联业务空间的私网连接需先解绑才能删除。

### 安全存储业务空间（反向私网）

面向更高隔离要求的场景，可开通**安全存储业务空间**，将 OSS、AnalyticDB、ElasticSearch 等数据存储资源部署在您自己的 VPC 内，百炼通过反向终端节点读写。配置链路见[私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md)下的系列文档：

1. [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md)：创建安全存储空间 → 创建反向终端节点（仅华北2北京，可用区 G/H/L 任选两个）→ 百炼侧确认连接。
2. [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md)：创建 MSE 云原生网关（2核4G、2 节点、私网类型），获取 NLB 各可用区 VIP 并填入空间配置，将 VIP 加入反向终端节点安全组入方向。
3. [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md)：OSS Bucket 须打标签 `bailian-safe-workspace-oss-access: ReadAndWrite` 并配置 CORS；ADB 选 6.0 标准版并开启向量引擎优化，授权角色 `AliyunServiceRoleForSFMAccessADB`。
4. [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md)：以 DNS 域名方式登记 ES 服务、创建路由，最后在资源配置页**激活**空间。

限制与注意事项：

- 该功能需商务申请开通，非自助开通。
- OSS Bucket 停服会导致知识库、审计日志、历史记录等模块不可用；**Bucket 被释放则空间不可恢复**，只能重建。

> **注意**：PrivateLink 私网调用（用户 VPC → 百炼）与安全存储反向终端节点（百炼 → 用户 VPC 资源）是两套方向相反、用途不同的机制，前者保护 API 调用链路，后者隔离数据存储，不要混淆配置入口。

## 输入输出 AI 安全护栏

在大模型自有合规检查之外，可接入 AI 安全护栏服务识别输入输出中的违规内容，详见[输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)。

- **地域限制**：仅华北2（北京）可用，其他地域无"安全管理"菜单。
- **支持类型**：文本和图片模型，按模型自动匹配对应护栏服务。
- **开通**：购买页开通服务 → 控制台安全管理页授权（开通后不可取消）。

两种接入方式：

**方式一：请求头**（值为 JSON 字符串，非嵌套对象）：

```python
completion = client.chat.completions.create(
    model="qwen-plus",
    messages=[...],
    extra_headers={
        'X-DashScope-DataInspection': '{"input":"cip","output":"cip"}'
    },
)
```

**方式二：业务空间维度开关**——超级管理员在全局管理中为空间开启输入/输出检测，无需修改调用代码。

命中拦截时返回 HTTP 400，错误码 `data_inspection_failed`（DashScope SDK 为 `DataInspectionFailed`），需在业务侧做好该错误的兜底处理。

## 合规备案与资质

### 模型备案信息

平台公示所接入模型的算法备案号与大模型备案号，见[模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)。常用示例：

| 模型 | 算法备案编号 |
| --- | --- |
| 千问 | 网信算备330110507206401230035号 |
| 万相（图像） | 网信算备330110507206401230027号 |
| 万相（视频） | 网信算备310106003156001240091号* |
| DeepSeek | 网信算备110108970550101240011号 |

*以原文为准：网信算备330106003156001240091号。第三方模型备案信息由提供方负责，备案状态应以[互联网信息服务算法备案系统](https://beian.cac.gov.cn/#/index)实时查询结果为准，建议定期核验。

### 应用上架合规

依据《生成式人工智能服务管理暂行办法》，接入大模型的应用/小程序上架前需完成合规手续，流程见[千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md)：

- **面向 C 端、无舆论属性**：提供模型算法备案截图 + 与阿里云的合作协议（通过自助申请助手提交）。
- **面向 C 端、有舆论属性或社会动员能力**：额外需企业自主完成安全评估报告与算法备案。
- **企业内部使用**：不直接适用向公众提供服务的条款，但仍需关注数据安全等内部合规要求。

> **注意**：即使使用阿里云已备案的模型，应用开发者仍是法规定义的"服务提供者"，需独立履行内容审核、用户保护、数据安全、标识规范等全部法定义务并承担法律责任。平台文档不构成法律意见。

### 隐私与资质

据[合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)：百炼以无保留意见通过 SOC 2 审计；用户数据不会用于模型训练；构建应用或训练模型过程中传输的数据经 AES-256 加密。依法规要求，平台会存储模型与应用调用产生的数据，具体条款见《阿里云百炼服务协议》。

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
- [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/privacy-notice)
- [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md) · [官网](https://help.aliyun.com/zh/model-studio/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model)


