# application permission management

百炼的权限体系以**[业务空间（Workspace）](../concepts/workspace.md)**为最小管理单元，结合 RAM 账号体系实现控制台页面级、模型级的多维度权限控制，支持多地域、多用户的组织隔离。对开发者而言，需要区分三类权限：控制台页面权限（由业务空间角色决定）、模型调用/调优/部署权限（由业务空间配置决定）、以及 OpenAPI 与账单相关的 RAM 系统策略。本文汇总角色划分、关键策略、API Key 生命周期与常见配置方式，详见 [权限管理](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md)。

## 权限模型概览

### 三种角色

| 能力 | 超级管理员（主账号 / 具备 `AliyunBailianFullAccess` 的 RAM 用户） | 业务空间管理员 | 普通用户 |
| --- | --- | --- | --- |
| 模型调用授权 & 限流 | 支持 | 不支持 | 不支持 |
| 模型调优授权 | 支持 | 不支持 | 不支持 |
| 模型部署授权 | 支持 | 不支持 | 不支持 |
| 用户管理 | 支持 | 支持 | 不支持 |
| 用户可用页面管理 | 支持 | 支持 | 不支持 |
| API Key 管理 | 支持 | 支持 | 不支持 |
| 访问被授权的空间/页面/资源 | 支持 | 支持 | 不支持 |
| 应用类 OpenAPI 调用 | 需额外 RAM 策略 | 需额外 RAM 策略 | 需额外 RAM 策略 |

- **超级管理员**：阿里云主账号，或拥有 `AliyunBailianFullAccess` 的 RAM 用户，可通过控制台「全局管理」菜单跨地域、跨空间管理空间、模型、限流、用户与 API Key。
- **业务空间管理员**：在某个业务空间的「权限管理」页面被授予**管理员**权限的 RAM 用户，隐含该空间全部页面的访问权限。
- **普通用户**：按分配的页面与资源权限使用。

### 业务空间与地域

- 业务空间**不能跨地域**；各地域的「默认业务空间」是彼此独立的空间。
- 业务空间是精细化权限管理与账单分账的最小单元。
- **默认业务空间无法设置模型限制**：全部模型可调用、可限流之外的调优与部署均放开。需要模型级管控时，必须新建自定义业务空间。

## 关键权限项与参数

### 业务空间内可配置的维度

| 维度 | 说明 |
| --- | --- |
| 模型调用 | 是否允许在该空间通过控制台/API 调用某模型；可设置**请求数限流（QPM）**与 **Token 限流** |
| 模型调优 | 是否允许在该空间对某模型发起调优及调优后部署 |
| 模型部署 | 是否允许在该空间直接部署某模型 |
| 用户页面权限 | 控制 RAM 用户可访问该空间控制台的哪些页面；**不影响其 API Key 的调用能力** |
| API Key 管理 | 授予创建、删除、查看该空间下全部 API Key 的权限 |

### 相关 RAM 系统策略

| 策略 | 作用 |
| --- | --- |
| `AliyunBailianFullAccess` | 百炼超级管理员，跨空间管理 |
| `AliyunBailianDataFullAccess` | 调用应用、知识库、Prompt 工程、长期记忆等全部 OpenAPI |
| `AliyunBailianDataReadOnlyAccess` | 仅调用上述只读类 OpenAPI（如查询文件状态、查询知识库创建任务状态） |
| `AliyunBSSReadOnlyAccess` | 查看阿里云**全部产品**账单 |
| `AliyunBSSOrderAccess` | 购买阿里云**全部预付费产品** |
| `AliyunRAMFullAccess` | 在 RAM 控制台为他人授权（设置超级管理员时需要） |

> **注意**：角色能力表中「OpenAPI 接口权限」对所有角色均标注为「不支持」，指的是**百炼空间内的权限管理无法授予 OpenAPI 权限**；实际需由阿里云主账号在 RAM 控制台附加 `AliyunBailianDataFullAccess` / `AliyunBailianDataReadOnlyAccess`。二者并不冲突，但配置入口不同，勿在百炼控制台内寻找该开关。

> **注意**：`AliyunBSSReadOnlyAccess` 与 `AliyunBSSOrderAccess` 的授权范围是**阿里云全部产品**，而非仅百炼，请按需最小化授权。

## API Key 权限与生命周期

- 单个 API Key 只归属**一个地域 + 一个业务空间 + 一个用户**，不可转移。
- API Key 的可调用功能与模型限流**跟随归属业务空间**，不受该用户的控制台页面权限影响；无需为文生文、文生图、语音合成等不同模型分别创建 Key。
- 主账号，以及具备该空间 API Key 管理权限的 RAM 用户，均可删除该空间下的 API Key。

| 触发操作 | 主账号的 API Key | RAM 用户的 API Key |
| --- | --- | --- |
| 主动删除 | 立即失效，不可恢复 | 立即失效，不可恢复 |
| 将账号移出业务空间 | — | 失效；重新加入后恢复生效 |
| 在 RAM 控制台删除账号/角色 | — | 2026-03-25 前创建的：同步删除，不可恢复；2026-03-25 及之后创建的：不受影响 |
| 设置 IP 访问白名单 | 仅华北2（北京）支持 | 仅华北2（北京）支持 |

> **注意**：API Key 归属规则存在时间分界。自 **2026 年 3 月 25 日**起，华北2（北京）新建的 API Key 一律归属主账号，且不再与 RAM 用户级联删除；该日期之前由 RAM 用户创建的 Key 仍与 RAM 用户绑定，删除 RAM 用户会不可恢复地删除这些 Key。清理离职人员账号前，务必先盘点其名下 Key 的创建时间与线上使用情况，必要时用主账号重建 Key 并更新业务配置。

## 使用方式

### 设置超级管理员

需主账号或具备 `AliyunRAMFullAccess` 的 RAM 用户操作：

1. 在 RAM 控制台为目标 RAM 用户添加 `AliyunBailianFullAccess`；如需购买预付费产品，再加 `AliyunBSSOrderAccess`。
2. 通过百炼控制台「全局管理」菜单，为任意 RAM 用户授权任意地域、任意空间的权限。

### 设置业务空间管理员

由超级管理员或该空间管理员，在百炼控制台左侧导航栏 **权限管理** 页签中，为目标 RAM 用户添加**管理员**权限。

### 授予 API Key 管理权限

同样在 **权限管理** 页签中为 RAM 用户添加 API-Key 权限，即获得该空间下全部 Key 的创建、删除、查看能力。

### 开通应用类 OpenAPI 调用

由阿里云主账号在 RAM 控制台为 RAM 用户附加 `AliyunBailianDataFullAccess` 或 `AliyunBailianDataReadOnlyAccess`。

### 开通增值功能

AI 安全护栏（仅北京地域）、模型监控、应用观测等功能，建议由**阿里云主账号**在控制台完成一次性授权与开通。

## 生产环境实践

**空间规划**

- 按环境隔离（推荐）：`project-dev-workspace`、`project-test-workspace`、`project-prod-workspace`。
- 按业务线划分：`marketing-team-workspace`、`customer-team-workspace`，便于权限与成本归属。

**限流分配**：将主账号总配额按比例下发到各空间，并预留缓冲。例如总配额 1000 QPM：

| 空间 | 配额 |
| --- | --- |
| `project-prod-workspace` | 600 QPM（60%） |
| `project-test-workspace` | 200 QPM（20%） |
| `project-dev-workspace` | 100 QPM（10%） |
| 预留缓冲 | 100 QPM（10%） |

## 限制与注意事项

- 默认业务空间不支持模型调用/调优/部署限制，也不支持限流；有管控需求请使用自定义空间。
- 控制台页面权限**不能**约束 API Key 的调用行为，模型级管控只能通过业务空间的模型授权与限流实现。
- 业务空间管理员无法修改模型授权与限流，需由超级管理员统一配置。
- API Key 不可跨空间/跨用户转移；IP 白名单能力目前仅限华北2（北京）。
- 主账号无需授权即可访问全部空间的全部页面。

> **注意**：[权限管理](../../raw/application-user-guide/application-permission-management.md) 目前仅作为目录入口，正文内容全部收敛至 [权限管理](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md)。若两处链接指向的内容不一致，以 overview 文档为准。

## 来源文档

- [权限管理](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management-overview)
- [权限管理](../../raw/application-user-guide/application-permission-management.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management)


