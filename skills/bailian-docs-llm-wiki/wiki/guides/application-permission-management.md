# application permission management

阿里云百炼的权限管理基于业务空间（Workspace）这一最小管理单元，提供跨地域、多角色、多维度的精细化控制能力，覆盖模型调用/调优/部署、用户访问、API Key 管理及 OpenAPI 接口调用等核心场景。权限体系严格区分超级管理员、业务空间管理员与普通用户职责，确保生产环境隔离性与安全合规性。所有策略均需结合 RAM 系统策略与百炼控制台操作协同生效。

## 支持的模型/功能

- **模型级管控**：支持对文生文、文生图、语音合成等全部百炼托管模型进行独立的**调用授权**、**限流配置**（QPM/TPM）、**调优授权**和**直接部署授权**。  
- **页面级管控**：通过控制台「权限管理」页签，可为 RAM 用户分配细粒度页面操作权限，如「模型体验-操作」「批量推理-操作」「模型观测-操作」等（详见 [原文标题](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md)）。  
- **OpenAPI 接口权限**：默认禁用；需主账号在 RAM 控制台显式授予 `AliyunBailianDataFullAccess` 或 `AliyunBailianDataReadOnlyAccess` 策略，方可调用应用、知识库、Prompt 工程等 OpenAPI（参见 [原文标题](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md) 中 “OpenAPI 接口权限” 小节）。  
- **账单与预付费权限**：RAM 用户需额外获得 `AliyunBSSReadOnlyAccess`（查看账单）或 `AliyunBSSOrderAccess`（购买预付费产品）策略，该能力独立于百炼自身权限体系（见 [原文标题](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md)）。

## 关键参数

| 参数 | 说明 | 约束 |
|------|------|------|
| `business_space_id` | 业务空间唯一标识，**严格绑定单一地域**，不可跨地域复用 | 默认业务空间无法配置模型限流与调优权限 |
| `model_id` | 百炼模型 ID（如 `qwen-max`, `wanx-v1`），用于模型级授权 | 权限作用范围仅限归属业务空间内已开通的模型 |
| `qpm_limit` / `tpm_limit` | 每分钟请求数 / 每分钟 [Token](../concepts/token.md) 数限流值 | 仅超级管理员可在全局管理菜单中设置；业务空间管理员无权配置 |
| `api_key_scope` | API Key 绑定关系：固定为「1 地域 + 1 业务空间 + 1 用户」 | 不可转移；状态与用户归属关系解耦（2026-03-25 后创建的 Key 不随 RAM 用户删除而失效） |

> **注意**：文档中多次强调“默认业务空间无法设置模型调用/调优/部署限制”，但未明确其是否支持 OpenAPI 调用。实际行为以 [原文标题](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md) 中 “OpenAPI 接口权限” 小节为准——该权限**完全不依赖业务空间类型**，仅由 RAM 策略控制，因此默认空间内用户只要获得对应 RAM 策略，即可调用 OpenAPI。

## 使用方式

1. **角色初始化**  
   - 超级管理员：主账号或已绑定 `AliyunBailianFullAccess` 的 RAM 用户，通过全局管理菜单（[北京](https://bailian.console.aliyun.com/?tab=globalset#/efm/business_management) / [新加坡](https://bailian.console.aliyun.com/?tab=globalset#/efm/business_management) 等）统一纳管所有空间。  
   - 业务空间管理员：由超级管理员或同空间管理员在控制台「权限管理」页签中授予「管理员」权限。  

2. **模型权限配置**  
   - 超级管理员在全局管理菜单中为指定业务空间开通目标模型的调用、调优、部署权限；  
   - 业务空间管理员无法修改模型级开关，但可为本空间内用户分配「模型体验-操作」等控制台页面权限。  

3. **API Key 管理**  
   - 在控制台「权限管理」页签中为 RAM 用户开启「API Key 管理」权限后，该用户可创建/删除/查看本空间全部 API Key；  
   - Key 的模型调用能力与所属业务空间的模型授权完全一致，**不受用户控制台页面权限影响**。  

4. **OpenAPI 授权**  
   - 必须由阿里云主账号登录 RAM 控制台，为目标 RAM 用户附加 `AliyunBailianDataFullAccess` 或 `AliyunBailianDataReadOnlyAccess` 策略（非百炼控制台内操作）。

## 限制和注意事项

- **地域强隔离**：业务空间与地域严格绑定，北京地域的 `project-prod-workspace` 与新加坡地域的同名空间是完全独立的实体，权限、配额、模型授权互不影响。  
- **默认空间限制**：所有默认业务空间（如 `default-workspace`）均**不可配置模型限流、调优、部署开关**，仅可用于快速体验，严禁用于生产环境（参见 [原文标题](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md)）。  
- **API Key 生命周期**：2026-03-25 前创建的 Key 与 RAM 用户强绑定，删除用户将级联删除 Key；此后创建的 Key 独立存在，删除用户不影响 Key 生效。  
- **OpenAPI 权限独立性**：该权限不由百炼控制台配置，必须通过 RAM 控制台授予，且策略作用范围为整个阿里云账号下所有百炼业务空间。  
- **生产环境建议**：按环境（dev/test/prod）或业务线划分独立业务空间，并通过超级管理员统一分配配额与模型权限，避免默认空间混用（详见 [原文标题](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md) 中 “应用于生产环境” 小节）。

## 来源文档

- [权限管理](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md)


