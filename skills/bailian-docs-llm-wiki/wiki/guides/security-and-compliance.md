# security and compliance

阿里云百炼的安全合规能力覆盖权限管理、传输加密、私网访问、内容安全护栏与合规备案五个层面。开发者可通过业务空间隔离与 API Key 精细化管控收窄凭证权限，通过混合加密或 PrivateLink 保障数据传输安全，并借助 AI 安全护栏对模型输入输出进行内容合规检测。本文汇总各能力的配置方式、关键参数与限制事项。

## 权限管理与身份体系

百炼基于**业务空间**进行精细化权限管理，单个业务空间是模型授权、用户管理和账单分账的最小单元，且不能跨地域存在。平台定义三种角色：

| 角色 | 核心能力 |
|------|----------|
| **超级管理员**（主账号或持有 `AliyunBailianFullAccess` 策略的 RAM 用户） | 跨空间管理用户、模型授权与限流、API Key；开启 AI 安全护栏开关 |
| **业务空间管理员** | 管理本空间内的用户权限、页面可见性与 API Key |
| **普通用户** | 使用被授权的空间、页面和资源 |

在业务空间的模型列表中，超级管理员可逐模型控制调用/调优/部署权限，并设置请求数限流与 Token 限流（时间单位支持 1s～60s）。默认业务空间无法设置模型级限制，所有模型均可调用。详见 [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)。

## API Key 安全最佳实践

### 防泄漏三层策略

根据 [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)，防护围绕三个层面展开：

1. **缩短暴露时间**：客户端场景使用临时 API Key（`st-` 前缀，有效期 1～1800 秒，默认 60 秒），长期 Key 仅存于服务端密钥管理服务；定期轮换并离岗回收。
2. **收窄权限范围**：一业务一 Key，配合业务空间隔离；创建 Key 时选择"自定义"权限，配置 IP 白名单（最多 50 条）和模型访问范围（最多 30 个模型）；高安全场景走 PrivateLink 私网连接。
3. **预警与止损**：为高风险 Key 设独立月度预算，开启"达到预算后立即停止"（返回 429）；配合模型监控告警及时发现异常调用。

> **注意**：2026 年 3 月 25 日及之后创建的 API Key，删除归属 RAM 用户不会级联删除 Key，必须单独清点回收。新建 Key 不会自动继承旧 Key 的权限与预算配置。

### 泄漏排查流程

确认或疑似泄漏时，按以下顺序处置（详见 [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)）：

1. **立即止损**：在 API Key 管理页面重置或删除泄漏 Key。
2. **锁定异常时段**：在模型用量页面按 API Key 分组，以小时粒度回看 7 天、天粒度回看 31 天。
3. **确认调用行为**：审计日志（默认开启，保留 30 天）记录 Request ID、模型、状态码等字段但不含输入输出；推理日志需事先开启投递至 SLS，包含完整 Prompt/Response（上限 128K），仅对开启后的数据生效。
4. **核对管理操作**：通过操作审计（ActionTrail）查询 Key 的创建/删除事件。北京地域服务名为 `BailianControl`，其他地域为 `SFM`。
5. **定损恢复**：轮换凭证、修复泄漏源、更新密钥台账。

## 传输安全

### 请求体加密（混合加密）

对 `input` 字段采用 AES + RSA 混合加密：客户端生成 AES 密钥加密请求内容，再用平台托管的 RSA 公钥加密 AES 密钥，通过 `X-DashScope-EncryptionKey` 请求头传入。平台解密后推理，响应同样以相同 AES 密钥加密返回。

**SDK 快捷接入**（仅 Java / Python）：

```python
# Python DashScope SDK
response = dashscope.Generation.call(
    model="qwen-plus",
    messages=[...],
    enable_encryption=True   # 一行启用，SDK 自动处理加解密
)
```

```java
// Java DashScope SDK
GenerationParam param = GenerationParam.builder()
    .model("qwen-plus")
    .enableEncrypt(true)
    .build();
```

其他语言需手动调用 `GET /api/v1/public-keys/latest` 获取 RSA 公钥后自行实现加解密。详见 [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) 和 [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md)。

### PrivateLink 私网访问

在百炼控制台 **设置 → 网络配置** 中添加私网连接，将 VPC 与百炼建立单向 PrivateLink 通道，流量全程走阿里云内网。配置步骤：

1. 授权服务关联角色并开通 PrivateLink。
2. 选择 VPC、可用区（建议 2 个以实现高可用）、交换机和安全组（入方向放通 443）。
3. 在业务空间高级配置中关联该私网连接。
4. 获取私网域名 `{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com`，替换 API base_url 中的公网域名即可调用。

当前支持的私网连接地域：北京控制台覆盖北京/上海/杭州/深圳/乌兰察布/张家口；新加坡控制台覆盖新加坡/弗吉尼亚。详见 [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)。

### 安全存储业务空间（反向私网连接）

面向数据存储隔离需求，百炼提供**安全存储业务空间**，通过反向终端节点让平台访问客户 VPC 内的 OSS、AnalyticDB、ElasticSearch 等资源。配置流程依次为：创建反向终端节点 → 配置 MSE 云原生网关与可用区 IP → 配置私有网络资源（OSS 需打标签 `bailian-safe-workspace-oss-access:ReadAndWrite`）→ 激活空间。该功能目前仅限华北2（北京）地域，需联系商务开通。

> **注意**：OSS Bucket 停服会导致安全存储空间、知识库、审计日志等模块不可用；Bucket 被释放则空间永久不可用，需重建。

## 输入输出 AI 安全护栏

AI 安全护栏对模型输入输出进行内容合规检测（涉黄、涉政、广告等），目前支持文本和图片类型模型。

**接入方式**（二选一）：

- **请求头方式**：在调用时设置 `X-DashScope-DataInspection` 头，值为 JSON 字符串：
  ```json
  {"input":"cip","output":"cip"}
  ```
- **业务空间开关**：超级管理员在全局管理中为目标空间开启输入/输出检测，无需修改代码。

触发拦截时返回 HTTP 400，错误码 `data_inspection_failed`。

> **注意**：AI 安全护栏服务**仅华北2（北京）地域可用**，其他地域暂不支持。开通需先购买 AI 安全护栏服务并在百炼安全管理页面完成授权。

详见 [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)。

## 合规备案与隐私

### 模型备案信息

百炼公示了所接入模型的算法备案号与大模型备案号，涵盖千问、万相、DeepSeek、智谱、Moonshot、MiniMax 等。开发者可在[互联网信息服务算法备案系统](https://beian.cac.gov.cn/#/index)按备案编号查询并截图，用于应用上架材料。

### 应用上架合规要点

根据《生成式人工智能服务管理暂行办法》，面向 C 端用户的应用需提供模型算法备案信息和与阿里云的合作协议；具有舆论属性或社会动员能力的场景还需企业自主完成安全评估报告和算法备案。**即使使用了阿里云提供的模型，应用开发者仍是法规定义的"服务提供者"，需独立承担全部法律责任。** 合作协议可通过百炼自助申请助手提交。

### 隐私与资质

- 百炼已通过 **SOC 2** 审计（无保留意见）。
- 阿里云**不会将用户数据用于模型训练**；传输数据经 AES-256 加密。
- 根据法规要求，平台会存储模型与应用调用产生的数据，具体条款见《阿里云百炼服务协议》。

## 关键限制速查

| 项目 | 限制 |
|------|------|
| 临时 API Key 有效期 | 1～1800 秒，到期自动失效，不支持提前删除 |
| IP 白名单条目 | 最多 50 个 |
| Key 可访问模型数 | 最多 30 个（受业务空间已授权模型约束） |
| 审计日志保留 | 最长 30 天 |
| 推理日志 | 需事先开启，仅对未来数据生效 |
| AI 安全护栏地域 | 仅华北2（北京） |
| 安全存储空间地域 | 仅华北2（北京），需商务开通 |
| 预算自动停止 | 存在生效延迟；PTU 溢出与应用调用暂不支持自动停止 |

## 来源文档

- [安全合规](../../raw/model-user-guide/security-and-compliance.md) · [官网](https://help.aliyun.com/zh/model-studio/security-and-compliance)
- [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-prevention)
- [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/permission-management-overview)
- [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-investigation)
- [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/encrypted-access-to-model-inference)
- [传输安全](../../raw/model-user-guide/security-and-compliance/transmission-security.md) · [官网](https://help.aliyun.com/zh/model-studio/transmission-security)
- [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md) · [官网](https://help.aliyun.com/zh/model-studio/access-model-studio-through-privatelink)
- [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md) · [官网](https://help.aliyun.com/zh/model-studio/model-interface-aes-encryption)
- [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-an-endpoint-and-initiate-a-connection)
- [私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md) · [官网](https://help.aliyun.com/zh/model-studio/secure-storage)
- [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-zone-ip)
- [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-resources-in-private-network)
- [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-mse)
- [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md) · [官网](https://help.aliyun.com/zh/model-studio/content-security)
- [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md) · [官网](https://help.aliyun.com/zh/model-studio/model-filing-information-publicity)
- [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md) · [官网](https://help.aliyun.com/zh/model-studio/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model)
- [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/privacy-notice)



