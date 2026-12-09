# application permission management

百炼平台的权限管理基于**业务空间**这一最小管理单元，支持控制台页面级、模型级的多维度权限控制，适用于多地域、多用户的组织架构。开发者需要理解三种角色（超级管理员、业务空间管理员、普通用户）的边界，以及 API Key 与 OpenAPI 接口权限的独立授权机制，才能正确地为团队和线上服务分配访问能力。本文汇总 [权限管理](../../raw/application-user-guide/application-permission-management.md) 目录下的核心规则与常用配置步骤。

## 核心概念与角色

单个业务空间是精细化权限管理（模型、用户）和账单分账的最小单元。**业务空间不能跨地域存在**，各地域的默认业务空间也是相互独立的空间。

| 权限项 | 超级管理员（AliyunBailianFullAccess） | 业务空间管理员 | 普通用户 |
| --- | --- | --- | --- |
| 允许特定模型调用 & 限流 | 支持 | 不支持 | 不支持 |
| 允许特定模型调优 | 支持 | 不支持 | 不支持 |
| 允许特定模型部署 | 支持 | 不支持 | 不支持 |
| 用户管理 | 支持 | 支持 | 不支持 |
| 用户可用页面管理 | 支持 | 支持 | 不支持 |
| API Key 管理 | 支持 | 支持 | 不支持 |
| 访问被授权的空间/页面/资源 | 支持 | 支持 | 支持 |
| OpenAPI 接口权限 | 不支持（需主账号单独授权） | 不支持 | 不支持 |

- **超级管理员**：阿里云主账号，或拥有 `AliyunBailianFullAccess` 系统策略的 RAM 用户。可通过全局管理菜单跨地域、跨空间管理业务空间、模型、限流、用户和全部 API Key。
- **业务空间管理员**：拥有某个业务空间「权限管理」页面访问权的 RAM 用户，隐含该空间下全部页面的访问权。
- **普通用户**：仅能使用被授权的资源。

## 关键参数与授权策略

以下为权限管理中涉及的 RAM 系统策略，需在 [RAM 控制台](https://ram.console.aliyun.com/users) 由主账号授予：

| 策略 | 作用范围 |
| --- | --- |
| `AliyunBailianFullAccess` | 百炼管理员，跨空间管理模型/用户/API Key |
| `AliyunBailianDataFullAccess` | 应用 OpenAPI（数据、知识库、Prompt 工程、长期记忆等）全部接口 |
| `AliyunBailianDataReadOnlyAccess` | 上述 OpenAPI 中的只读类接口（如查询文件状态、查询知识库任务状态） |
| `AliyunBSSReadOnlyAccess` | 查看阿里云**全部产品**账单 |
| `AliyunBSSOrderAccess` | 购买阿里云**全部预付费产品** |
| `AliyunRAMFullAccess` | 用于为其他 RAM 用户设置超级管理员 |

> **注意**：`AliyunBSSReadOnlyAccess` 与 `AliyunBSSOrderAccess` 的作用域是阿里云全部产品，而非仅百炼，授权前需评估风险。详见 [权限管理](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md) 中「账单查看与预付费权限管理」章节的细粒度页面权限表。

## 使用方式

### 设置超级管理员

需主账号或具备 `AliyunRAMFullAccess` 的 RAM 用户操作：在 RAM 控制台为目标 RAM 用户添加 `AliyunBailianFullAccess`（如需购买预付费产品，再加 `AliyunBSSOrderAccess`），随后即可通过全局管理菜单为任意 RAM 用户授权任意地域、任意空间的权限。

### 设置业务空间管理员

由超级管理员或已有业务空间管理员，在百炼控制台左侧导航栏「权限管理」页签内为 RAM 用户添加**管理员**权限。

### 限制模型调用 / 调优 / 部署

仅超级管理员可配置，按业务空间维度控制：

- **模型调用**：是否允许在该空间调用（控制台 & API），并设置请求数限流与 Token 限流。
- **模型调优**：是否允许调优及调优后部署。
- **模型部署**：是否允许直接部署。

> **注意**：**默认业务空间无法设置以上任何限制**——全部模型均可调用、调优、部署且无法限流。需要隔离与限流的生产场景必须新建业务空间。

### 开通增值功能

AI 安全护栏（仅北京）、模型监控、应用观测等功能，建议使用**阿里云主账号**在控制台完成一次性授权开通。

### 生产环境建议

- **空间规划**：按环境划分（`project-dev-workspace` / `project-test-workspace` / `project-prod-workspace`）实现严格隔离；或按业务线划分便于权限与成本管理。
- **限流分配**：将主账号总配额按比例分配到各空间并预留缓冲。例如总配额 1000 QPM：prod 600、test 200、dev 100、缓冲 100。

## API Key 权限

单个 API Key 只归属**一个地域内的一个业务空间和一个用户**，不可转移。其可调用功能与模型限流跟随**归属业务空间**，**不受用户控制台页面权限的影响**；也无需为文生文、文生图、语音合成等不同模型分别创建 Key。

| 触发操作 | 主账号的 API Key | RAM 账号的 API Key |
| --- | --- | --- |
| 主动删除 | 立即失效，不可恢复 | 立即失效，不可恢复 |
| 将账号移出业务空间 | — | 失效；重新加入后恢复生效 |
| 在 RAM 控制台删除账号/角色 | — | 见下方时间分界说明 |
| 设置 IP 访问白名单 | 仅华北2（北京）支持 | 仅华北2（北京）支持 |

> **注意**：API Key 与 RAM 用户的绑定关系存在时间分界，迁移或清理账号时务必区分：
> - 自 **2026年3月25日**起，华北2（北京）新建的 API Key 均归属主账号，删除 RAM 用户不影响这些 Key。
> - **2026年3月25日前**由 RAM 用户创建的 Key 与该用户绑定，删除 RAM 用户会同步删除且不可恢复。删除前请确认使用情况，必要时用主账号重建 Key 并更新业务配置。

## OpenAPI 接口权限

RAM 用户**默认无权**调用百炼应用的数据、知识库、Prompt 工程、长期记忆等 OpenAPI。必须由**阿里云主账号**在 RAM 控制台授予 `AliyunBailianDataFullAccess` 或 `AliyunBailianDataReadOnlyAccess` 之一。此项权限独立于业务空间角色，超级管理员身份本身并不自动包含它。

## 限制与注意事项汇总

- 业务空间不跨地域；各地域默认空间彼此独立。
- 默认业务空间不支持模型调用/调优/部署限制与限流。
- 控制台页面权限**不能**限制归属该用户的 API Key 的调用行为。
- 阿里云主账号无须授权即可访问全部空间的全部页面。
- 账单与预付费购买权限作用于阿里云全部产品，谨慎授予。
- IP 访问白名单目前仅华北2（北京）地域的 API Key 支持。

更多角色定义、页面级权限明细与操作步骤，参见 [权限管理](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md)。

## 来源文档

- [权限管理](../../raw/application-user-guide/application-permission-management.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management)
- [权限管理](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management-overview)


