# security and compliance

阿里云百炼的安全合规能力覆盖四个层面：**身份与权限**（RAM + 业务空间 + API Key 权限收窄）、**传输与网络**（请求体加密、PrivateLink 私网调用、安全存储业务空间）、**内容安全**（输入输出 AI 安全护栏）、**合规备案**（模型算法备案号公示、应用上架材料获取）。本页汇总各能力的适用地域、关键参数与配置入口，供开发者在集成前做安全设计选型。多数能力为控制台配置 + 请求头/SDK 开关，无需改造业务逻辑。

## 能力总览

| 能力 | 用途 | 地域限制 | 参考文档 |
| --- | --- | --- | --- |
| 权限管理 | 角色、业务空间、模型授权与限流 | 全地域（各地域空间独立） | [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md) |
| API Key 防泄漏 / 泄漏排查 | 凭证生命周期与事件响应 | 全地域 | [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) |
| 请求体加密 | 对 `input` 字段做混合加密 | 见 SDK 支持 | [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) |
| PrivateLink 私网调用 | 调用流量不走公网 | 北京/新加坡/中国香港控制台 | [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md) |
| 安全存储业务空间 | 数据落到自有 OSS/ADB/ES | 华北2（北京），需商务开通 | [私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md) |
| AI 安全护栏 | 输入输出违规内容检测 | 仅华北2（北京） | [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md) |
| 备案与资质 | 算法/大模型备案号、上架材料 | — | [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md) |

## 身份与权限管理

### 三种角色

- **超级管理员**：阿里云主账号，或持有 `AliyunBailianFullAccess` 系统策略的 RAM 用户。可跨地域、跨业务空间管理用户、模型授权与限流、API Key。
- **业务空间管理员**：在「编辑权限 → 其他」中勾选**管理员**的 RAM 用户，仅管理该空间内的用户、页面与 API Key。
- **普通用户**：按授权使用资源。

模型级权限（允许调用/调优/部署、限流）**仅超级管理员可配置**；用户管理、页面管理、API Key 管理由超级管理员与空间管理员共同承担。开通 AI 安全护栏、模型监控、应用观测等需要云产品授权的功能，建议用主账号一次性完成。

### 业务空间

业务空间是精细化权限管理与账单分账的**最小单元**，且**不能跨地域**——各地域的「默认业务空间」是彼此独立的空间。

- **模型调用授权与限流**：在模型列表用「模型调用」开关控制授权，在「当前空间限流」设置请求数与 Token 限流，时间单位支持 1、2、3、5、10、30、60 秒。未设置时共享账号级总配额。
- **模型训练/部署授权**：在「模型授权」区域分别开关。
- **默认业务空间无法设置上述限制**：部署范围内所有模型均可调用/调优/部署，且无法限流。需要隔离时请新建非默认业务空间。

> **注意**：[权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md) 的权限对照表将「OpenAPI 接口权限」标为三种角色均"不支持"，但同页正文又说明超级管理员可通过 ModelStudio OpenAPI 创建/查询/删除业务空间并配置模型授权与限流。表中"不支持"应理解为**该权限不能由百炼页面授权体系分配**，实际 OpenAPI 调用权限由 RAM 策略决定，请以 RAM 侧策略为准。

## API Key 安全

### 权限收窄（创建/编辑面板选择「自定义」）

| 配置项 | 上限/默认 | 说明 |
| --- | --- | --- |
| IP 白名单 | 最多 50 个，默认放通全部 IPv4 | 填百炼实际看到的**公网出口 IP**（NAT/代理场景不是内网地址） |
| 访问模型范围 | 最多 30 个 | 受归属业务空间已授权模型约束 |
| 归属业务空间 | — | Key 的基础调用范围受空间约束 |
| 月度预算 | 账号/空间/单 Key 三级 | 达阈值告警；开启「达到预算后立即停止」后耗尽返回 **429** |

实践要点：一业务一 Key、生产/测试/调试分离；长期 Key 只存服务端密钥管理服务或 Secret 注入，禁止进入前端产物、代码仓库、Prompt/知识库/Agent 上下文、请求 URL、日志与第三方中转服务。

### 临时 API Key（客户端场景）

浏览器、App、小程序不得持有长期 Key，改由已鉴权后端签发：

- 前缀 `st-`，默认有效期 **60 秒**，`expire_in_seconds` 可设 **1~1800 秒**，到期自动失效，**不支持提前删除**。
- **继承签发它的长期 Key 的全部权限**——需要更小权限必须先收窄用于签发的长期 Key。
- 签发接口需校验调用方权限并限频，避免成为公开凭证发放入口。

### 轮换与回收

新建 Key **不会**使旧 Key 失效，也不会继承旧 Key 的权限与预算配置；轮换流程为「建新 Key → 更新引用 → 验证 → 删旧 Key → 更新台账」。

> **注意**：**2026 年 3 月 25 日及之后创建的 API Key，不会因归属 RAM 用户被删除而级联删除，仍可继续使用**。人员离岗时必须单独清点并删除/轮换其名下 Key，不能以「RAM 用户已删除」认定凭证已回收。

> **注意**：关于明文可见性，[API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) 描述为「仅创建时完整显示一次，之后无法查看」，而 [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md) 补充「部分旧版 Key 仍可在列表中直接复制」。以控制台列表实际提供的能力为准；排查时统一用 Key ID、脱敏值与描述比对，不要依赖明文。

### 泄漏排查路径

| 步骤 | 信息源 | 关键边界 |
| --- | --- | --- |
| 1 定位并止损 | API Key 管理页面 | 重置（换发新值）/删除（不可恢复）；编辑收窄仅适合观察期 |
| 2 锁定异常时段 | 费用用量 → 模型用量，分组维度设为 API Key | 分钟粒度查 1 天、小时 7 天、天 31 天、月 12 个月；调用次数延迟约 1 分钟，Token/费用约 10 分钟 |
| 3 确认调用行为 | 审计日志（默认开启）/推理日志 | 审计日志最长 30 天，含 Request ID、模型、Token、状态码，**不含输入输出**；推理日志含完整 Prompt/Response（上限 128K），需事先投递到自有 SLS，**只对未来数据生效** |
| 4 核对管理操作 | 操作审计 ActionTrail | 北京服务名 `百炼管控(BailianControl)`，其他地域 `大模型服务平台百炼(SFM)`，后者需展开 `requestParameters.Api` 定位具体操作 |
| 5 定损与恢复 | — | 轮换凭证并修复泄漏源 |

其他易踩点：删除 Key **不会取消已关联的异步任务**，未执行完的任务继续计费，需另行终止；不要把新 Key 放回尚未排查完成的可疑环境。

## 传输安全

### 请求体加密（`input` 字段）

混合加密：AES 对称密钥加密 `input`（含 `messages`），RSA 公钥加密该 AES 密钥，密钥信息通过请求头 `X-DashScope-EncryptionKey` 传递；平台在向量召回与推理时解密，并用同一 AES 密钥加密返回结果，客户端解密得到明文。

**DashScope SDK 自动加密**（推荐）：

```python
response = dashscope.Generation.call(
    model="qwen-plus",
    messages=[...],
    enable_encryption=True   # Java: GenerationParam.builder().enableEncrypt(true)
)
```

约束：**仅 Java 与 Python SDK 支持**，且**不支持自定义密钥**；其他语言或自定义密钥需走 HTTP 手动密钥管理。

**获取 RSA 公钥**（手动模式）：`GET /api/v1/public-keys/latest`，Header `Authorization: Bearer <API_KEY>`，返回 `data.public_key` 与 `data.public_key_id`。使用 SDK 时无需手动调用，详见 [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md)。

### PrivateLink 私网调用

在控制台「设置 → 网络配置 → VPC 私网访问」添加私网连接，流量全程走阿里云内网；连接为**单向**，百炼无法反向访问您的 VPC。

配置顺序：

1. 授权服务关联角色 `AliyunServiceRoleForBackrouterAccessNet` 并开通 PrivateLink。
2. 添加私网连接：选择 VPC、可用区与交换机（**最多 2 组，建议 2 组以实现高可用**，每组占用一个内网 IP）、安全组（**入方向必须放通 443**）。创建成功后约 **1~3 分钟**生效。
3. 在业务空间「高级配置 → 私网连接」中关联该连接（已关联的连接需先解绑才能删除）。
4. 获取私网域名并替换 `base_url`：

```
公网：https://{WorkspaceId}.{RegionId}.maas.aliyuncs.com/compatible-mode/v1
私网：https://{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com/compatible-mode/v1
```

私网域名仅在所选 VPC 内可解析。控制台地域与可连接地域的对应关系以「添加私网连接」面板下拉列表为准（北京控制台覆盖北京/上海/杭州/深圳/乌兰察布/张家口；新加坡控制台覆盖新加坡/弗吉尼亚；中国香港控制台覆盖中国香港）。

> **注意**：目录页中的「私网访问配置」（`secure-storage`）与传输安全下的 PrivateLink 是**两套不同机制**：前者是「安全存储业务空间」使用的**反向终端节点**，让百炼访问您 VPC 内的 OSS/ADB/ES；后者是让您的 VPC 访问百炼 API 的**正向终端节点**。选型时不要混用，参见 [私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md)。

## 安全存储业务空间（数据落在自有资源）

适用于已通过商务开通「安全存储业务空间」的用户，仅华北2（北京）。整体链路：创建安全存储空间 → 创建反向终端节点并在百炼侧确认连接 → 创建 MSE 云原生网关并配置可用区 VIP → 配置 OSS/ADB/ES → 配置 MSE 服务与路由 → 激活空间。

关键配置值：

| 环节 | 关键参数 |
| --- | --- |
| 反向终端节点 | 地域华北2（北京）；类型「反向终端节点」；服务资源类型 VPC NAT 网关，IPv4 |
| MSE 云原生网关 | 2 核 4G、2 节点、启用 TLS 硬件加速、网络访问类型「私网」、与反向终端节点同 VPC |
| 可用区 IP | 取 NLB 各可用区 VIP；并将这些 VIP 加入反向终端节点安全组入方向（端口 1/65535） |
| OSS | Bucket 打标签 `bailian-safe-workspace-oss-access` = `ReadAndWrite`（百炼仅访问已授权且带该标签的 Bucket）；CORS 来源 `*bailian.console.aliyun.com`，Methods GET/POST/PUT/DELETE |
| ADB PostgreSQL | 6.0 标准版、建议高可用版、开启向量引擎优化；服务关联角色 `AliyunServiceRoleForSFMAccessADB` |
| MSE 服务 | 服务来源「DNS 域名」，端口/域名取 ES 实例私网端口与私网地址，TLS 模式关闭；路由路径 `/`，单服务 |

> **注意**：可用区要求在不同文档中不一致——[配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md) 要求 VPC 覆盖可用区 G/H/L 中任意两个，而 [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md) 中 ADB 可选可用区为 G/H/I。规划交换机时请以控制台实际可选可用区为准，并确保终端节点、网关、ADB/ES 使用同一 VPC 且可用区可对齐。

> **注意**：终端节点文档称「安全组不需要配置任何出网和入网规则」，但 [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md) 步骤 4 又要求把 MSE NLB 的 VIP 加入该安全组入方向。前者指创建阶段的初始状态，后者是打通网关回源的必需步骤，勿遗漏。

**运维风险**：OSS Bucket 停服会导致安全存储空间、知识库、审计日志、历史记录不可用（恢复 Bucket 可恢复）；Bucket 被**释放**则空间不可用且**无法恢复**，只能重建空间。

## 输入输出 AI 安全护栏

在模型自有合规检查之外，可接入 AI 安全护栏对输入/输出做违规内容识别，目前支持**文本与图片类模型**，调用时按模型自动匹配对应护栏服务。

**仅华北2（北京）可用**，「安全管理」菜单也只在该地域显示。

接入方式二选一：

1. **请求头**（无需改控制台开关）：

```python
extra_headers={
    'X-DashScope-DataInspection': '{"input":"cip","output":"cip"}'
}
```

值必须是 **JSON 字符串**，不是嵌套 JSON 对象。DashScope SDK 可通过自定义 `http_client`（httpx）注入同一请求头。

2. **业务空间维度开关**：由超级管理员在全局管理菜单为该空间开启输入检测/输出检测，调用代码零改动。

命中时返回 HTTP **400**，OpenAI 兼容模式错误 `code=type=data_inspection_failed`，DashScope SDK 错误码 `DataInspectionFailed`，message 为 `Input data may contain inappropriate content.`。业务侧需对该错误码做单独兜底文案，不要按普通 5xx 重试。开通与授权步骤见 [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md)。

## 合规与备案

### 模型备案信息

平台公示所接入模型的**算法备案号**（网信算备…号）与**大模型备案号**，例如千问「达摩院交互式多能型合成算法」`网信算备330110507206401230035号`、万相图像 `网信算备330110507206401230027号`、万相视频 `网信算备330106003156001240091号`。第三方模型（DeepSeek、Moonshot、智谱、MiniMax、可灵等）备案信息由提供方负责。完整清单见 [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md)。

备案号应以[互联网信息服务算法备案系统](https://beian.cac.gov.cn/#/index)实时查询结果为准，建议定期核验。

### 应用上架所需材料

| 场景 | 需提供的材料 |
| --- | --- |
| 面向 C 端、**不具有**舆论属性或社会动员能力 | 模型算法备案信息系统截图 + 应用主体与阿里云的合作协议 |
| 面向 C 端、**具有**舆论属性或社会动员能力 | 上述全部 + 企业自主完成的安全评估报告 + 企业自主完成的算法备案 |
| 企业内部使用 | 不直接适用向公众提供服务的条款，但仍需关注数据安全与保密；可自行记录所用模型备案信息 |

合作协议通过「大模型百炼合作协议备案自助申请助手」提交，协议需含算法名称/应用产品/备案编号相关内容。获取步骤见 [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md)。

**责任边界**：即使使用了阿里云提供的模型与备案信息，应用/小程序开发者仍是法规意义上的「服务提供者」，需独立履行内容审核、用户保护、数据安全、标识规范等义务并承担全部法律责任。平台文档不构成法律意见。

### 资质与隐私

- 百炼以无保留意见通过 **SOC 2** 审计（安全性、可用性、保密性），证明材料可在阿里云合规文档中心获取。
- 阿里云**不会将您的数据用于模型训练**；构建应用或训练模型过程中传输的数据经 AES-256 加密。
- 依据法规要求，平台会**存储模型与应用调用产生的数据**；具体数据处理、隐私与安全条款以《阿里云百炼服务协议》为准。详见 [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md)。

## 限制与注意事项速查

- **地域强绑定**：业务空间、API Key 均不跨地域；AI 安全护栏与安全存储业务空间仅北京可用。
- **默认业务空间不可做模型级限制与限流**，需要隔离必须新建空间。
- **临时 Key 继承长期 Key 全部权限**，且不可提前删除，签发前务必收窄长期 Key。
- **推理日志不可回溯**：未开启期间的调用内容永久缺失，建议在高风险业务上线前即开启投递。
- **预算「达预算即停」有生效延迟**，延迟期间仍计费；PTU 溢出部分与应用调用不支持自动停止，生产关键业务建议只做预警。
- **加密 SDK 仅 Java/Python 且不支持自定义密钥**，其他语言需自行实现 HTTP 加解密。
- **私网连接安全组必须放通 443**，且私网域名只在关联 VPC 内解析；未关联业务空间时 Endpoint 列为空。
- **IP 白名单不等于凭证保密**：同出口网络内的人员或被入侵主机仍可滥用泄漏的 Key。

## 来源文档

- [安全合规](../../raw/model-user-guide/security-and-compliance.md) · [官网](https://help.aliyun.com/zh/model-studio/security-and-compliance)
- [权限管理](../../raw/model-user-guide/security-and-compliance/permission-management-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/permission-management-overview)
- [API Key 防泄漏最佳实践](../../raw/model-user-guide/security-and-compliance/api-key-leak-prevention.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-prevention)
- [API Key 泄漏排查](../../raw/model-user-guide/security-and-compliance/api-key-leak-investigation.md) · [官网](https://help.aliyun.com/zh/model-studio/api-key-leak-investigation)
- [传输安全](../../raw/model-user-guide/security-and-compliance/transmission-security.md) · [官网](https://help.aliyun.com/zh/model-studio/transmission-security)
- [以加密的方式接入模型推理功能](../../raw/model-user-guide/security-and-compliance/transmission-security/encrypted-access-to-model-inference.md) · [官网](https://help.aliyun.com/zh/model-studio/encrypted-access-to-model-inference)
- [获取RSA的公钥](../../raw/model-user-guide/security-and-compliance/transmission-security/model-interface-aes-encryption.md) · [官网](https://help.aliyun.com/zh/model-studio/model-interface-aes-encryption)
- [通过终端节点私网访问阿里云百炼模型或应用 API](../../raw/model-user-guide/security-and-compliance/transmission-security/access-model-studio-through-privatelink.md) · [官网](https://help.aliyun.com/zh/model-studio/access-model-studio-through-privatelink)
- [配置终端节点并发起连接](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-an-endpoint-and-initiate-a-connection.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-an-endpoint-and-initiate-a-connection)
- [配置可用区IP](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-zone-ip.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-zone-ip)
- [配置MSE云原生网关](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-mse.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-mse)
- [输入输出AI安全护栏](../../raw/model-user-guide/security-and-compliance/content-security.md) · [官网](https://help.aliyun.com/zh/model-studio/content-security)
- [模型备案信息公示](../../raw/model-user-guide/security-and-compliance/model-filing-information-publicity.md) · [官网](https://help.aliyun.com/zh/model-studio/model-filing-information-publicity)
- [千问大模型应用上架及合规备案](../../raw/_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md) · [官网](https://help.aliyun.com/zh/model-studio/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model)
- [合规资质与隐私说明](../../raw/model-user-guide/security-and-compliance/privacy-notice.md) · [官网](https://help.aliyun.com/zh/model-studio/privacy-notice)
- [私网访问配置](../../raw/model-user-guide/security-and-compliance/secure-storage.md) · [官网](https://help.aliyun.com/zh/model-studio/secure-storage)
- [配置私有网络中的资源](../../raw/model-user-guide/security-and-compliance/secure-storage/configure-resources-in-private-network.md) · [官网](https://help.aliyun.com/zh/model-studio/configure-resources-in-private-network)


