# API Key 鉴权与凭证管理

API Key 是百炼平台所有 API 调用的身份凭证，通过 HTTP Header `Authorization: Bearer <API_KEY>` 传递。它决定了调用者能访问哪些模型、归属哪个业务空间、消耗谁的额度——理解其生命周期与安全边界是接入百炼的第一步。

---

## 凭证类型

| 类型 | 前缀 | 有效期 | 典型场景 |
|------|------|--------|----------|
| 长期 API Key | `sk-` | 永久（手动删除前有效） | 后端服务、CLI、SDK 集成 |
| 临时 API Key | `st-` | 1–1800 秒（默认 60 秒） | 浏览器、移动 App 等不可信客户端 |

**关键区别**：百炼 API Key ≠ 阿里云 AccessKey（AK/SK）。两者体系独立，泄漏处置流程不同。

---

## 各场景中的使用方式

### 模型推理 API / SDK

```python
import dashscope
dashscope.api_key = os.getenv("DASHSCOPE_API_KEY")
```

或通过环境变量 `DASHSCOPE_API_KEY` 自动读取。OpenAI 兼容模式同样使用该 Key，Base URL 按地域区分。

### CLI 工具

```bash
export DASHSCOPE_API_KEY="sk-..."
bailian chat --model qwen-turbo --prompt "你好"
```

也可通过 `--api-key` 参数传入，但推荐环境变量方式避免明文暴露。

### 应用 API（MCP / Skill / Security / ParseX）

统一使用工作空间级 Endpoint：

```
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/...
```

Header 携带同一个 API Key，但不同模块认证失败的错误码不同（MCP 返回 `403 AccessDenied`，Skill 返回 `401 WORKSPACE_ID_ILLEGAL`），集成时需分别处理。

### Token Plan 团队版

每个席位自动生成独立 API Key，绑定成员身份。管理员通过 Token Plan API 的「API Key 管理」模块进行创建、查询、删除等生命周期操作。成员的 Key 权限受席位档位和共享用量包额度约束。

### 子业务空间调用

必须使用**目标子业务空间的 API Key**，不能跨空间复用。调优后部署的模型仅能由其所在空间的 Key 调用。

---

## 临时 API Key 生成

适用于前端直连模型的场景，由后端签发短期凭证：

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/tokens?expire_in_seconds=300" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

| 参数/字段 | 说明 |
|-----------|------|
| `expire_in_seconds` | TTL，范围 [1, 1800]，默认 60 |
| 响应 `token` | 临时 Key，`st-` 前缀 |
| 响应 `expires_at` | 过期 UNIX 时间戳（秒） |

**约束**：
- 继承签发它的长期 Key 的全部权限（含 IP 白名单、模型范围限制）
- 到期自动失效，无法提前撤销
- 签发接口须校验调用方身份并限频

---

## 安全配置与防泄漏

### 权限收窄

| 手段 | 配置上限 | 说明 |
|------|----------|------|
| IP 白名单 | 50 个 IP/网段 | 默认放通全部 IPv4 |
| 访问模型范围 | 30 个模型 | 受业务空间已授权模型约束 |
| 预算告警 / 达预算即停 | 账号、空间、单 Key 三级 | 触发后返回 429；存在生效延迟 |

### 基础实践

1. **禁止硬编码**——从环境变量或 KMS 读取，CI/CD 接入 gitleaks 扫描
2. **维护密钥台账**——记录 Key 归属人、用途、创建时间，不含完整明文
3. **人员离岗清点**——2026-03-25 起创建的 Key 不会因 RAM 用户删除而级联失效，必须单独轮换
4. **创建新 Key ≠ 旧 Key 失效**——需显式删除旧 Key

### 泄漏排查五步法

定位并重置 Key → 用量费用锁定异常时段 → 审计日志确认行为 → ActionTrail 核对管理操作 → 定损取证与轮换

> 审计日志默认开启（保留 30 天）；推理日志需事先开启投递到 SLS，且只对未来数据生效。

---

## 权限模型速览

| 角色 | Key 管理能力 |
|------|-------------|
| 超级管理员（主账号 / FullAccess RAM） | 跨空间创建、删除、查看所有 Key |
| 业务空间管理员 | 管理本空间 Key，不能设置模型授权与限流 |
| 普通用户 / 团队成员 | 使用被分配的 Key 调用模型 |

控制台页面权限**不影响** API Key 的调用能力；Key 的实际权限由所属业务空间的模型授权决定。

---

## 常见鉴权失败排查

| 现象 | 优先检查 |
|------|----------|
| 401 / InvalidApiKey | Key 是否已删除或过期（临时 Key）；地域是否匹配 |
| 403 AccessDenied | 业务空间是否授权了目标模型；IP 白名单是否拦截 |
| 429 | 预算止损触发 / 限流配额耗尽 |
| 超时 | 网络代理配置；Endpoint 地域是否正确 |

各地域 API Key 独立，不可混用。切换地域时需同时更换 Key 和 Base URL。

## 关联主题页

- [preparations](../api/preparations.md)
- [getting started](../guides/getting-started.md)
- [security and compliance](../guides/security-and-compliance.md)
- [more about models](../api/more-about-models.md)
- [more](../api/more.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [token plan api](../guides/token-plan-api.md)
- [security api guide](../api/security-api-guide.md)
- [overview](../api/overview.md)
- [api overview](../api/api-overview.md)


