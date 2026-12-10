# security and compliance

阿里云百炼的安全合规能力覆盖权限管理、传输加密、私网访问、内容安全护栏以及法规备案五个层面。本页汇总各能力的适用范围、关键参数与接入方式，帮助开发者在集成模型服务时满足数据安全与监管要求。整体入口参见 [安全合规](../../raw/model-user-guide/security-and-compliance.md)。

## 能力总览

| 能力 | 作用 | 地域限制 |
| --- | --- | --- |
| 权限管理（业务空间 + RAM） | 页面级、模型级授权与限流 | 全地域，各地域空间独立 |
| API Key 防泄漏与排查 | 凭证生命周期、IP/模型范围收窄、用量审计 | 全地域 |
| 传输加密（AES + RSA） | 对 `input` 字段端到端加密 | 无特殊说明 |
| PrivateLink 私网调用 | VPC 内直连模型/应用 API，流量不出公网 | 按控制台地域支持列表 |
| 安全存储业务空间 | 数据落到客户自有 OSS/ADB/ES | 仅华北2（北京），需商务开通 |
| AI 安全护栏 | 输入输出违规内容检测 | 仅华北2（北京） |
| 备案与合规资质 | 算法备案号、大模型备案号、SOC 2 | — |

## 权限管理与身份体系

单个**业务空间**是精细化权限管理和账单分账的最小单元，且不能跨地域存在——各地域的默认业务空间也是彼此独立的空间。三种角色的能力边界如下（详见 [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)）：

- **超级管理员**：阿里云主账号，或拥有 `AliyunBailianFullAccess` 系统策略的 RAM 用户。可跨空间管理模型授权、模型限流、用户与 API Key。
- **业务空间管理员**：在编辑权限弹窗的「其他」页签勾选「管理员」授予，负责本空间的用户、页面与 API Key 管理，**不能**设置模型调用/调优/部署授权。
- **普通用户**：仅使用被授权的空间、页面与资源。

关键约束：

- 模型调用限流支持请求数与 Token 两个维度，时间单位可选 1/2/3/5/10/30/60 秒；未设置时共享账号级总配额。
- **默认业务空间无法设置模型调用、训练、部署限制，也无法限流**。需要隔离时必须新建非默认业务空间。
- OpenAPI 接口权限不属于业务空间权限体系，需单独处理。
- 开通 AI 安全护栏、模型监控、应用观测等能力，建议用主账号做一次性授权。

## API Key 安全

### 防泄漏三层实践

[API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) 将风险拆为暴露时间、权限范围、异常持续时长三个因子：

**缩短暴露时间**

- 长期 Key 仅在创建时完整显示一次，之后只能重置或重建；应直接写入 KMS 或部署平台 Secret，不经截图、聊天工具、文档中转。
- 客户端（浏览器/App/小程序）场景由后端签发临时 Key：前缀 `st-`，默认有效期 60 秒，`expire_in_seconds` 可设 1~1800 秒，到期自动失效且不支持提前删除。**临时 Key 继承签发它的长期 Key 的全部权限**，需要更小权限应先收窄长期 Key。
- 定期轮换：新建 → 更新引用 → 验证 → 删除旧 Key → 更新台账。新 Key 不继承旧 Key 的权限与预算配置。

**收窄权限范围**（Key 权限设为「自定义」后可配）

| 参数 | 上限 | 默认值 |
| --- | --- | --- |
| IP 白名单 | 50 个 IP/网段 | 放通全部 IPv4 |
| 访问模型范围 | 30 个模型（受空间已授权模型约束） | 不限制 |

经 NAT/代理调用时填写百炼实际看到的公网出口地址，而非内网地址。一业务一 Key，生产/测试/调试分离。

**预警与止损**

为账号、业务空间或单个 Key 设月度预算与阈值；开启「达到预算后立即停止」后耗尽返回 `429`。

> **注意**：自动停止存在生效延迟，延迟期间费用仍计取；PTU 溢出部分与应用产生的调用暂不支持自动停止。生产关键业务建议只做预警 + 人工处置。

> **注意**：2026 年 3 月 25 日及之后创建的 API Key **不会因归属 RAM 用户被删除而级联删除**，仍可继续调用。人员离岗必须单独清点并删除/轮换其名下 Key。

### 泄漏排查路径

确认泄漏后先重置或删除 Key 止损，再按 [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md) 取证：

1. **定位 Key**：API Key 管理页查 ID、脱敏值、描述、归属账号、创建时间。重置换发新值使旧值失效；删除不可恢复。
2. **用量与费用**：模型用量页按 API Key 分组。粒度上限：分钟 1 天 / 小时 7 天 / 天 31 天 / 月 12 个月。调用次数延迟约 1 分钟，Token 与费用延迟约 10 分钟。
3. **调用日志**：
   - *审计日志*默认开启，含 Request ID、时间、模型、Token、延迟、状态码、错误码，**不含输入输出内容**，最长查 30 天。
   - *推理日志*含完整 Prompt/Response（上限 128K），需事先开启并投递到自有 SLS，**只对未来数据生效，关闭期间不补录**。
4. **管理操作**：ActionTrail 中北京地域服务名为 `百炼管控(BailianControl)`，其他地域为 `大模型服务平台百炼(SFM)`，后者需展开 `requestParameters.Api` 定位具体操作，筛选时两个服务名都要覆盖。
5. **定损与恢复**：轮换凭证并修复泄漏源。

> **注意**：删除 Key 不会取消已关联的异步任务，未执行完的任务仍会继续执行并计费，需另行终止。另外，仅创建新 Key 不会使旧 Key 失效。

## 传输安全

### input 字段加密

采用混合加密：AES 对称加密 `input` 内容，RSA 公钥加密 AES 密钥，密钥信息通过 `X-DashScope-EncryptionKey` 请求头传递；平台用同一 AES 密钥加密返回结果，客户端解密获得明文。流程见 [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)。

**SDK 方式（推荐）**：仅支持 Java 与 Python，不支持自定义密钥。

```python
resp = dashscope.Generation.call(
    model='qwen-plus',
    messages=[{'role': 'user', 'content': '你好'}],
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    enable_encryption=True,   # Java 对应 .enableEncrypt(true)
)
```

启用后 SDK 自动获取公钥、生成 AES 密钥并完成加解密，无需手动调用公钥接口。

**HTTP 方式（手动密钥管理）**：其他语言或需自定义密钥时使用，先取公钥：

```bash
curl -X GET 'https://dashscope.aliyuncs.com/api/v1/public-keys/latest' \
  --header 'Authorization: Bearer xxx'
```

返回 `data.public_key` 与 `data.public_key_id`，接口定义见 [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md)。

### PrivateLink 私网调用

在控制台「设置 → 网络配置」添加私网连接，流量全程走阿里云内网。连接为**单向设计**，百炼无法反向访问你的 VPC。配置要点（详见 [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)）：

1. 授权服务关联角色 `AliyunServiceRoleForBackrouterAccessNet` 并开通 PrivateLink。
2. 选择 VPC、可用区与交换机（最多 2 组，建议配 2 组实现高可用），安全组入方向须放通 **443**。
3. 在业务空间「高级配置 → 私网连接」中关联该连接；已关联的连接需先解绑才能删除。
4. 替换 base_url 域名后在 VPC 内调用：

```
公网：https://{WorkspaceId}.{RegionId}.maas.aliyuncs.com/compatible-mode/v1
私网：https://{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com/compatible-mode/v1
```

创建成功后约 1~3 分钟生效；私网域名仅在所选 VPC 内可解析。支持地域以面板下拉列表为准：北京控制台覆盖北京/上海/杭州/深圳/乌兰察布/张家口，新加坡控制台覆盖新加坡与弗吉尼亚。

### 安全存储业务空间

面向数据必须留在客户自有存储的场景，需联系商务开通，**仅华北2（北京）**。与上面的 PrivateLink 方向相反：这里用的是**反向终端节点**，让百炼访问你 VPC 内的资源。配置顺序：

1. [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md)：VPC 需在北京，可用区 G/H/L 中任选两个，每区至少一个交换机；安全组初始不放任何规则、不放其他云组件。
2. [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md)：创建 MSE 云原生网关（2核4G、2 节点、私网访问、启用 TLS 硬件加速），取 NLB 各可用区 VIP 填入，并把 VIP 加入反向终端节点安全组入方向。
3. [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md)：OSS Bucket 必须打标签 `bailian-safe-workspace-oss-access: ReadAndWrite` 才可被百炼访问；ADB PostgreSQL 选 6.0 标准版并开启向量引擎优化，授权角色 `AliyunServiceRoleForSFMAccessADB`；另需配置 ES。
4. [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md)：以 DNS 域名方式登记 ES 服务（TLS 关闭）、创建路由，最后在资源配置页点击「激活」。

> **注意**：OSS Bucket 停服会导致安全存储空间、知识库、审计日志、历史记录等模块不可用；Bucket 被**释放**则安全存储空间不可恢复，只能重建新空间。

## 输入输出 AI 安全护栏

在大模型自有合规检查之外，额外接入内容检测，识别涉黄、涉政、广告等违规内容。目前支持文本与图片类模型，**仅华北2（北京）可用**，其他地域控制台无「安全管理」菜单。参见 [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)。

开通并在「安全管理」页完成授权后，两种接入方式二选一：

**方式一：请求头**（值为 JSON 字符串，不是嵌套对象）

```python
completion = client.chat.completions.create(
    model="qwen-plus",
    messages=[...],
    extra_headers={
        'X-DashScope-DataInspection': '{"input":"cip","output":"cip"}'
    }
)
```

DashScope SDK 可通过 `dashscope.Client(http_client=httpx.Client(headers={...}))` 注入同一请求头。

**方式二：业务空间开关**——超级管理员在全局管理中为空间开启输入/输出检测，无需改代码。

命中拦截时返回 HTTP 400，OpenAI 兼容模式错误码 `data_inspection_failed`，DashScope 原生错误码 `DataInspectionFailed`。

## 合规备案与资质

### 模型备案信息

[模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md) 列出平台上各模型的算法备案号与大模型备案号，例如千问 `网信算备330110507206401230035号`、万相图像 `网信算备330110507206401230027号`、万相视频 `网信算备330106003156001240091号`。第三方模型备案信息由提供方负责。

### 应用上架所需材料

依据《生成式人工智能服务管理暂行办法》，接入大模型的应用/小程序上架前需准备材料，按场景区分（见 [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md)）：

| 场景 | 所需材料 |
| --- | --- |
| C 端，无舆论属性/社会动员能力 | 算法备案信息截图 + 与阿里云的合作协议 |
| C 端，有舆论属性/社会动员能力 | 上述材料 + 企业自主安全评估报告 + 企业自主算法备案 |
| 企业内部使用 | 不直接适用公众服务要求，仍需关注数据安全与保密 |

备案截图在[互联网信息服务算法备案系统](https://beian.cac.gov.cn/#/index)按「备案编号」搜索后保存完整页面；合作协议通过百炼合作协议备案自助申请助手提交。

> **注意**：即使使用阿里云提供的模型与备案信息，应用开发者仍是法规定义的「服务提供者」，需独立履行内容审核、用户保护、数据安全、标识规范等义务并承担全部法律责任。备案信息应以备案系统实时查询结果为准，建议定期核验。

### 资质与隐私

百炼以无保留意见通过 **SOC 2** 审计（安全性、可用性、保密性）。平台承诺不将客户数据用于模型训练，构建应用与训练过程中传输的数据经 AES-256 加密；同时依据法规要求存储模型与应用调用产生的数据。详见 [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)。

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


