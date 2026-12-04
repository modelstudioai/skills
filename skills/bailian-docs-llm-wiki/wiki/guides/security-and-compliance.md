# security and compliance

阿里云百炼的安全合规能力覆盖权限管理、传输加密、私网访问、内容安全护栏和合规备案五个层面。开发者可通过[业务空间隔离](../concepts/workspace-isolation.md)实现精细化权限控制，通过混合加密或 PrivateLink 保障数据传输安全，并借助 AI 安全护栏对模型输入输出进行内容合规检测。本文汇总各能力的核心配置方式与关键限制，帮助开发者快速完成安全加固与合规准备。

---

## 权限管理与身份体系

百炼基于**业务空间**进行精细化权限管理，单个业务空间是模型授权、用户管理和账单分账的最小单元，且不能跨地域存在。平台定义三种角色（详见 [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md)）：

| 角色 | 核心能力 |
|------|----------|
| **超级管理员**（主账号或拥有 `AliyunBailianFullAccess` 的 RAM 用户） | 跨空间管理用户、模型授权与限流、API Key；开通 AI 安全护栏等全局功能 |
| **业务空间管理员** | 管理本空间内的用户权限、页面可见性和 API Key |
| **普通用户** | 使用被授权的资源和页面 |

### 模型级权限控制

超级管理员可在非默认业务空间中按模型粒度设置：

- **调用授权与限流**：开关控制模型是否可调用，并设置请求数 / Token 限流（时间窗口支持 1s ~ 60s）。未设限流时共享账号级总配额。
- **训练授权**：控制模型是否可在该空间调优及调优后部署。
- **部署授权**：控制模型是否可直接部署。

> **注意**：默认业务空间无法设置上述限制，所有模型均可调用且无法限流。如需权限隔离，必须创建非默认业务空间。

---

## API Key 安全

### 防泄漏最佳实践

[API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) 从三个层面压缩泄漏风险：

**1. 缩短暴露时间**

- 新建 Key 仅在创建时完整显示一次，应立即存入密钥管理服务（KMS），禁止经截图、聊天工具、代码仓库中转。
- 客户端场景（浏览器 / App / 小程序）使用**临时 API Key**（`st-` 前缀），由后端签发，有效期 1~1800 秒（默认 60 秒），到期自动失效。临时 Key 继承签发它的长期 Key 的全部权限。
- 定期轮换长期 Key：创建新 Key → 更新引用 → 验证 → 删除旧 Key。新 Key 不自动继承旧 Key 的权限与预算配置。

**2. 收窄权限范围**

- **一业务一 Key**：不同应用和环境分配独立 Key。
- **IP 白名单**：最多 50 个公网出口 IP / 网段，默认放通全部 IPv4。
- **模型范围**：开启后仅能调用已勾选的模型（最多 30 个）。
- **PrivateLink 私网连接**：调用不经公网，即使 Key 泄漏外部也无法调用。

**3. 预警与止损**

- 为账号 / 业务空间 / 单个 Key 设置月度预算与告警阈值。
- 开启"达到预算后立即停止"后，预算耗尽返回 HTTP 429。

> **注意**："达到预算后立即停止"存在生效延迟，延迟期间费用仍会计取；预置吞吐（PTU）溢出部分与应用产生的调用暂不支持自动停止。生产关键业务建议优先预警加受控处置，而非依赖自动停止。

### 泄漏排查流程

确认或怀疑泄漏后，按以下顺序操作（详见 [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md)）：

1. **止损**：在 API Key 管理页面重置或删除泄漏 Key。
2. **锁定异常时段**：在模型用量页面按 API Key 分组查看调用量曲线（小时粒度最多查 7 天）。
3. **确认调用行为**：审计日志（默认开启，保留 30 天）记录 Request ID、模型、状态码等字段，不含输入输出内容；推理日志需事先开启投递到 SLS，包含完整 Prompt 与 Response（上限 128K），仅对开启后的数据生效。
4. **核对管理操作**：通过阿里云操作审计（ActionTrail）查询 Key 的创建 / 删除事件。
5. **定损与恢复**：汇总影响面，轮换凭证并修复泄漏源。

> **注意**：2026 年 3 月 25 日及之后创建的 API Key，删除归属 RAM 用户不会级联删除 Key，Key 仍可继续使用。离岗回收时必须单独清点并删除相关 Key。

---

## 传输安全

### 请求体加密（混合加密机制）

当请求涉及敏感信息时，可对 `input` 字段值进行端到端加密（详见 [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md)）：

- **加密流程**：生成 AES 对称密钥加密 `input` → 用平台托管的 RSA 公钥加密 AES 密钥 → 将加密内容和密钥信息（`X-DashScope-EncryptionKey` 请求头）发送至百炼 → 平台解密推理后用相同 AES 密钥加密响应 → 客户端解密获得明文。
- **RSA 公钥获取**：`GET /api/v1/public-keys/latest`，返回 `public_key` 和 `public_key_id`。

**SDK 自动加密（推荐）**：

```python
# Python DashScope SDK
response = dashscope.Generation.call(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}],
    enable_encryption=True
)
```

```java
// Java DashScope SDK
GenerationParam param = GenerationParam.builder()
    .model("qwen-plus")
    .enableEncrypt(true)
    .build();
```

SDK 自动完成公钥获取、AES 密钥生成和加解密，无需手动实现。

**限制**：SDK 自动加密仅支持 Java 和 Python，不支持自定义密钥。其他语言或需要自定义密钥时，使用 HTTP 手动密钥管理方式。

### PrivateLink 私网访问

通过阿里云私网连接服务（PrivateLink）在 VPC 与百炼之间建立私网通道，流量全程走阿里云内网（详见 [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md)）。

**配置步骤**：

1. 在百炼控制台 **设置 > 网络配置** 中添加私网连接，选择 VPC、可用区（建议 2 个以实现高可用）、交换机和安全组（入方向放通 443）。
2. 在业务空间管理中将目标业务空间关联到该私网连接。
3. 获取私网域名：`{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com`。
4. 将 API `base_url` 中的公网域名替换为私网域名即可调用。

**支持的私网连接地域**：

| 百炼控制台地域 | 支持的 VPC 所在地域 |
|---------------|-------------------|
| 华北2（北京） | 北京、上海、杭州、深圳、乌兰察布、张家口 |
| 新加坡 | 新加坡、弗吉尼亚 |

私网连接为单向设计，仅允许 VPC 内资源主动访问百炼，百炼无法反向访问 VPC。

---

## 安全存储业务空间

对于数据安全要求极高的场景，百炼提供**安全存储业务空间**，将知识库、审计日志等数据存储到客户自有 VPC 内的云组件中（ElasticSearch、AnalyticDB、OSS）。该功能需联系商务人员申请开通。

配置流程（参见 [私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md)）：

1. **创建反向终端节点**：在 VPC 控制台创建反向终端节点，关联百炼安全存储空间的终端节点服务，然后在百炼控制台确认连接。VPC 须位于华北2（北京），可用区 G/H/L 中至少选两个。
2. **配置可用区 IP**：创建 MSE 云原生网关（2核4G、2节点、私网类型、启用 TLS 硬件加速），获取 NLB 的 VIP 地址填入百炼可用区 IP 配置，并将 VIP 加入反向终端节点安全组的入方向规则。
3. **配置私有网络资源**：
   - **OSS**：创建 Bucket 并设置标签 `bailian-safe-workspace-oss-access: ReadAndWrite`，配置 CORS 规则。
   - **ADB**：购买 AnalyticDB PostgreSQL 6.0 标准版（开启向量引擎优化），与终端节点同 VPC。
   - **ES**：购买 ElasticSearch 实例，与终端节点同 VPC。
4. **配置 MSE 路由**：将 ES 等服务注册到 MSE 网关并创建路由。
5. **激活**：在百炼控制台确认资源配置无误后激活安全存储空间。

> **注意**：OSS Bucket 停服将导致安全存储空间、知识库、审计日志等模块不可用；Bucket 被释放则安全存储空间永久不可用，需重新创建。

---

## AI 安全护栏（内容安全检测）

百炼支持接入 AI 安全护栏服务，对模型输入输出进行违规内容检测（涉黄、涉政、广告等），目前支持文本和图片类型的模型。

**地域限制**：仅华北2（北京）地域可用。

### 接入方式

**方式一：请求头参数**

在调用时设置 `X-DashScope-DataInspection` 请求头：

```python
completion = client.chat.completions.create(
    model="qwen-plus",
    messages=[...],
    extra_headers={
        'X-DashScope-DataInspection': '{"input":"cip","output":"cip"}'
    }
)
```

参数值为 JSON **字符串**，`input` 和 `output` 分别控制输入检测和输出检测，值为 `"cip"` 表示启用。

**方式二：业务空间维度开关**

超级管理员可在业务空间管理中直接开启输入检测 / 输出检测开关，无需修改调用代码。

### 检测结果

触发内容安全拦截时返回 HTTP 400，错误码为 `data_inspection_failed`（OpenAI 兼容模式）或 `DataInspectionFailed`（DashScope 模式）。

---

## 合规备案

### 法规背景

根据《生成式人工智能服务管理暂行办法》（2023年8月15日生效），面向公众提供 AIGC 服务的应用需完成合规手续。开发者作为"服务提供者"需独立承担内容审核、用户保护、数据安全等法定义务。

### 典型备案场景

| 场景 | 所需材料 |
|------|---------|
| 面向 C 端，无舆论属性 | 模型算法备案信息 + 与阿里云的合作协议 |
| 面向 C 端，有舆论属性或社会动员能力 | 上述材料 + 企业自主安全评估报告 + 企业自主算法备案 |
| 企业内部使用 | 关注内部数据安全与保密要求，可按需查询模型备案信息 |

### 主要模型备案号

| 模型 | 算法名称 | 备案编号 |
|------|---------|---------|
| 千问 | 达摩院交互式多能型合成算法 | 网信算备330110507206401230035号 |
| 万相（图像） | 达摩院图像合成算法 | 网信算备330110507206401230027号 |
| 万相（视频） | 通义万相视频生成算法 | 网信算备330106003156001240091号 |
| DeepSeek | DeepSeek 大语言模型算法 | 网信算备110108970550101240011号 |

完整列表参见 [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)。备案信息应以[互联网信息服务算法备案系统](https://beian.cac.gov.cn/#/index)实时查询结果为准。

合作协议可通过阿里云控制台的"大模型百炼合作协议备案自助申请助手"提交申请。

---

## 合规资质与隐私保护

- 百炼已通过 **SOC 2** 审计（无保留意见），覆盖安全性、可用性和保密性。
- 阿里云**不会将用户数据用于模型训练**。
- 构建应用或训练模型过程中传输的数据经 **AES-256** 加密。
- 根据法规要求，百炼会存储模型与应用调用时产生的数据，具体条款参见《阿里云百炼服务协议》。

## 来源文档

- [安全合规](../../raw/model-user-guide/security-and-compliance.md) · [官网](https://help.aliyun.com/zh/model-studio/security-and-compliance)
- [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/permission-management-overview)
- [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-prevention)
- [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-investigation)
- [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/encrypted-access-to-model-inference)
- [传输安全](../../raw/model-user-guide/security-and-compliance/transmission-security.md) · [官网](https://help.aliyun.com/zh/model-studio/transmission-security)
- [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md) · [官网](https://help.aliyun.com/zh/model-studio/model-interface-aes-encryption)
- [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md) · [官网](https://help.aliyun.com/zh/model-studio/access-model-studio-through-privatelink)
- [私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md) · [官网](https://help.aliyun.com/zh/model-studio/secure-storage)
- [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-zone-ip)
- [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-an-endpoint-and-initiate-a-connection)
- [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md) · [官网](https://help.aliyun.com/zh/model-studio/content-security)
- [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-mse)
- [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-resources-in-private-network)
- [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md) · [官网](https://help.aliyun.com/zh/model-studio/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model)
- [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/privacy-notice)
- [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md) · [官网](https://help.aliyun.com/zh/model-studio/model-filing-information-publicity)



