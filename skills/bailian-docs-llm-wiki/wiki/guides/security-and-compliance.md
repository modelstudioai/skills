# security and compliance

阿里云百炼在权限管理、凭证安全、传输加密、内容合规四个层面提供安全能力，覆盖从控制台操作到 API 调用的完整链路。本文汇总各安全功能的使用方式、关键参数与限制，帮助开发者在生产环境中正确配置安全策略。

---

## 权限管理与业务空间隔离

百炼以**业务空间**为最小权限管理单元，按地域划分资源，单个业务空间不能跨地域存在。权限体系基于三种角色：

| 角色 | 核心能力 |
|------|----------|
| **超级管理员**（主账号或持有 `AliyunBailianFullAccess` 策略的 RAM 用户） | 跨空间管理用户、模型授权与限流、API Key、AI 安全护栏开关 |
| **业务空间管理员** | 管理本空间内的用户权限、页面访问、API Key |
| **普通用户** | 使用被授权的资源 |

关键控制维度：

- **模型调用授权与限流**：超级管理员可按业务空间开关模型调用权限，并设置请求数/Token 限流（时间窗口支持 1s～60s）。未设置时共享账号级总配额。
- **模型训练/部署授权**：独立控制调优和部署权限。
- **控制台页面权限**：不影响 API Key 调用——API Key 的权限由所属业务空间的模型授权决定。

> **注意**：默认业务空间无法设置模型调用限制和限流，所有模型均可调用。需要精细化管控时，应创建非默认业务空间。

详见 [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)。

---

## API Key 安全

### 防泄漏最佳实践

防护围绕三个层面展开：**缩短暴露时间**、**收窄权限范围**、**预警与止损**。

#### 缩短暴露时间

- **临时 API Key**：客户端场景（浏览器/App/小程序）由后端签发 `st-` 前缀的临时 Key，有效期 1～1800 秒（默认 60 秒），到期自动失效。临时 Key 继承签发它的长期 Key 的全部权限。
- **定期轮换**：创建新 Key → 更新引用 → 验证 → 删除旧 Key。新 Key 不自动继承旧 Key 的权限与预算配置。
- **存储规范**：长期 Key 仅创建时完整显示一次；生产环境使用密钥管理服务（KMS）或 Secret 注入，禁止硬编码、截图、聊天工具中转。

> **注意**：2026 年 3 月 25 日及之后创建的 API Key，删除归属 RAM 用户不会级联删除 Key，仍可继续使用。离岗回收必须单独清点并删除 Key。

#### 收窄权限范围

- **一业务一 Key**：不同应用/环境分配独立 Key，配合非默认业务空间实现权限与成本隔离。
- **IP 白名单**：最多 50 个公网出口 IP/网段，默认放通全部 IPv4。
- **模型范围**：开启后 Key 仅能调用已勾选的模型（最多 30 个，受业务空间授权约束）。
- **私网连接（PrivateLink）**：流量不经公网，即使 Key 泄漏，网络不连通的外部攻击者也无法调用。

#### 预警与止损

- **预算告警**：为账号/业务空间/单个 Key 设置月度预算，开启"达到预算后立即停止"后耗尽返回 429。
- **模型监控告警**：按 Key 筛选调用量/失败率，分钟级可见异常。

> **注意**："达到预算后立即停止"存在生效延迟，PTU 溢出部分与应用调用暂不支持自动停止。生产关键业务建议优先预警加人工处置。

详见 [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)。

### 泄漏排查流程

确认或疑似泄漏后按五步推进：

1. **定位并处置 Key**：重置（换发新值，旧值立即失效）或删除（不可恢复）。
2. **查用量与费用**：按 API Key 分组，小时粒度锁定异常时段（数据延迟约 10 分钟）。
3. **查审计日志**：默认开启，记录 Request ID、模型、状态码等字段（不含输入输出），最长查 30 天。推理日志需事先开启投递到 SLS，只对未来数据生效。
4. **查操作审计（ActionTrail）**：核对 Key 的创建/删除事件。北京地域服务名为 `BailianControl`，其他地域为 `SFM`。
5. **定损取证与恢复**：汇总影响面，轮换凭证，修复泄漏源。

> **注意**：删除 Key 不会取消已关联的异步任务，未执行完的任务仍会产生费用，需另行终止。

详见 [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)。

---

## 传输安全

### 请求体加密（混合加密）

对 `input` 字段采用 AES + RSA 混合加密：AES 加密请求内容，RSA 公钥加密 AES 密钥，平台侧解密推理后用同一 AES 密钥加密响应。

**SDK 方式（推荐）**：DashScope SDK（Java / Python）内置加解密逻辑，启用即可：

```python
response = dashscope.Generation.call(
    model="qwen-plus",
    messages=[...],
    enable_encryption=True
)
```

```java
GenerationParam param = GenerationParam.builder()
    .enableEncrypt(true)
    // ...其他参数
    .build();
```

**HTTP 方式**：需手动获取 RSA 公钥（`GET /api/v1/public-keys/latest`），自行实现加解密，通过 `X-DashScope-EncryptionKey` 请求头传递加密后的密钥信息。

限制：SDK 自动加密仅支持 Java 和 Python，不支持自定义密钥；其他语言需走 HTTP 手动方式。

详见 [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)。

### 私网连接（PrivateLink）

在 VPC 与百炼之间建立单向私网连接，调用全程走阿里云内网。

**配置步骤**：
1. 控制台 **设置 → 网络配置** 添加私网连接，选择 VPC、可用区（建议 2 个以实现高可用）、安全组（入方向放通 443）。
2. 在业务空间高级配置中关联私网连接。
3. 获取私网域名 `{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com`，替换 API base_url 中的公网域名。

**支持地域**：北京控制台支持北京/上海/杭州/深圳/乌兰察布/张家口；新加坡控制台支持新加坡/弗吉尼亚。

详见 [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)。

---

## 安全存储业务空间

面向数据安全要求极高的场景，百炼提供**安全存储业务空间**，将知识库等数据存储到客户自有 VPC 内的云组件（OSS、AnalyticDB、Elasticsearch），通过反向终端节点 + MSE 云原生网关实现私网互通。

**配置流程**：
1. 创建安全存储类型的业务空间 → 创建反向终端节点并确认连接。
2. 创建 MSE 云原生网关（华北2北京，私网类型，≥2 可用区）→ 获取可用区 VIP → 配置到业务空间。
3. 配置私有网络资源：OSS Bucket（需设置标签 `bailian-safe-workspace-oss-access: ReadAndWrite`）、ADB PostgreSQL 6.0（开启向量引擎优化）、Elasticsearch。
4. 在 MSE 中创建服务与路由 → 激活业务空间。

**前提条件**：需联系商务人员申请开通；VPC 地域限华北2（北京），可用区 G/H/L 中任选两个。

> **注意**：OSS Bucket 被释放将导致安全存储空间不可用且无法恢复，需重新创建。Bucket 停服会导致知识库、审计日志等模块不可用。

详见 [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md) 和 [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md)。

---

## AI 安全护栏（内容安全）

接入阿里云 AI 安全护栏服务，对模型输入输出进行违规内容检测（涉黄、涉政、广告等），支持文本和图片类型模型。

**地域限制**：仅华北2（北京）可用。

**接入方式**（二选一）：

1. **请求头方式**：设置 `X-DashScope-DataInspection` 头，值为 JSON 字符串：
   ```json
   {"input":"cip","output":"cip"}
   ```
   可单独开启输入或输出检测。

2. **业务空间维度开关**：超级管理员在全局管理中为业务空间开启输入/输出检测，无需修改调用代码。

**触发行为**：检测到违规内容时返回 HTTP 400，错误码 `data_inspection_failed`（OpenAI 兼容模式）或 `DataInspectionFailed`（DashScope 模式）。

**前置步骤**：需先开通 AI 安全护栏服务并在百炼安全管理页面完成授权。

详见 [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)。

---

## 合规备案与资质

### 算法备案

根据《生成式人工智能服务管理暂行办法》，面向公众提供 AIGC 服务的应用需完成合规手续。百炼公示了所接入模型的算法备案号与大模型备案号，开发者可在[互联网信息服务算法备案系统](https://beian.cac.gov.cn/#/index)查询截图用于上架材料。

主要备案信息示例：

| 模型 | 算法备案号 |
|------|-----------|
| 千问 | 网信算备330110507206401230035号 |
| 万相（图像） | 网信算备330110507206401230027号 |
| DeepSeek | 网信算备110108970550101240011号 |

具有舆论属性或社会动员能力的应用还需企业自主完成安全评估报告和算法备案。合作协议可通过百炼自助申请助手提交。

> **注意**：即使使用了阿里云提供的模型及备案信息，应用开发者仍是法规定义的"服务提供者"，需独立承担全部法律责任。备案信息应以备案系统实时查询结果为准。

详见 [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md) 和 [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)。

### 平台合规资质与隐私

- 百炼已通过 **SOC 2** 审计（无保留意见），覆盖安全性、可用性和保密性。
- **数据不用于模型训练**：阿里云承诺不会将用户数据用于模型训练。
- 传输数据经 AES-256 加密。
- 根据法规要求，平台会存储模型与应用调用产生的数据，具体条款参见《阿里云百炼服务协议》。

详见 [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)。

## 来源文档

- [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)
- [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md)
- [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)
- [传输安全](../../raw/model-user-guide/security-and-compliance/transmission-security.md)
- [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)
- [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md)
- [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)
- [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md)
- [私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md)
- [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md)
- [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md)
- [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)
- [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md)
- [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)
- [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)
- [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md)


