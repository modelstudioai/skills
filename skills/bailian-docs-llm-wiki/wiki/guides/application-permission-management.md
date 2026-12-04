# application permission management

阿里云百炼的权限管理以**业务空间（Workspace）**为最小管理单元，支持控制台页面级、模型级的多维度权限控制，可满足多地域、多用户的复杂组织架构需求。开发者通过 RAM 用户 + 业务空间 + API Key 三层机制，实现环境隔离、模型调用限流和成本分账。本文汇总角色体系、关键权限策略与常用配置方式，详见 [权限管理](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md)。

## 核心概念

### 业务空间

- 单个业务空间是精细化权限管理（模型、用户）和账单分账的最小单元。
- **业务空间不能跨地域存在**。各地域（北京、新加坡、弗吉尼亚等）的默认业务空间彼此独立。
- **默认业务空间无法设置模型调用/调优/部署限制**，全部模型均可使用且无法限流。需要限流或模型白名单时，必须创建自定义业务空间。

### 三种角色

| 权限项 | 超级管理员（AliyunBailianFullAccess） | 业务空间管理员 | 普通用户 |
| --- | --- | --- | --- |
| 模型调用授权 & 限流 | ✅ | ❌ | ❌ |
| 模型调优 / 部署授权 | ✅ | ❌ | ❌ |
| 用户管理 | ✅ | ✅ | ❌ |
| 用户可用页面管理 | ✅ | ✅ | ❌ |
| API Key 管理 | ✅ | ✅ | ❌ |
| 访问被授权的空间/页面/资源 | ✅ | ✅ | ✅ |
| OpenAPI 接口权限 | ❌（需主账号单独授权） | ❌ | ❌ |

- **超级管理员**：阿里云主账号，或拥有 `AliyunBailianFullAccess` 系统策略的 RAM 用户。可跨空间统一管理用户、模型、限流和 API Key。
- **业务空间管理员**：拥有某业务空间「权限管理」页面访问权的 RAM 用户，管理员权限隐含该空间下全部页面的访问权。
- **普通用户**：按分配的权限使用资源。

## 关键权限策略

以下策略需在 [RAM 控制台](https://ram.console.aliyun.com/users)由主账号（或具备 `AliyunRAMFullAccess` 的用户）授予：

| 策略 | 用途 |
| --- | --- |
| `AliyunBailianFullAccess` | 百炼超级管理员，跨空间全局管理 |
| `AliyunBailianDataFullAccess` | 调用应用数据、知识库、Prompt 工程、长期记忆等全部 OpenAPI |
| `AliyunBailianDataReadOnlyAccess` | 仅调用上述 OpenAPI 中的只读类接口（如查询文件状态、知识库任务状态） |
| `AliyunBSSReadOnlyAccess` | 查看阿里云**全部产品**账单（谨慎授权） |
| `AliyunBSSOrderAccess` | 购买阿里云**全部预付费产品**（谨慎授权） |

> **注意**：RAM 用户默认**无权**调用百炼应用相关 OpenAPI，即使已是超级管理员也不行。OpenAPI 接口权限必须由阿里云主账号在 RAM 控制台单独添加 `AliyunBailianDataFullAccess` 或 `AliyunBailianDataReadOnlyAccess`。

## API Key 权限规则

根据 [权限管理](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md) 中的说明：

- 单个 API Key 只归属**一个地域内的一个业务空间和一个用户**，不可转移。
- API Key 的可调用模型和限流跟随**归属业务空间**的配置，**不受用户控制台页面权限影响**。无需为不同模型类型（文生文、文生图、语音合成）分别创建 API Key。
- 主账号及具备该空间 API Key 管理权限的 RAM 用户均可删除 API Key，删除后立即失效、不可恢复。
- 将 RAM 用户移出业务空间后其 API Key 失效，重新加入后恢复生效。
- IP 访问白名单目前仅**华北2（北京）**地域的 API Key 支持设置。

### API Key 与 RAM 用户删除的级联行为

> **注意**：以 **2026年3月25日**为分界，API Key 归属规则发生变化：
> - 该日期起，华北2（北京）地域**新创建的 API Key 均归属主账号**，删除 RAM 用户不影响这些 Key。
> - 该日期前由 RAM 用户创建的 API Key 与该用户绑定，在 RAM 控制台删除用户时会**同步删除且不可恢复**。删除 RAM 用户前请确认其名下 Key 的使用情况，必要时用主账号重建 Key 并更新业务配置。

## 常用配置操作

### 设置超级管理员

1. 在 RAM 控制台为目标 RAM 用户添加 `AliyunBailianFullAccess`；如需购买预付费产品，再加 `AliyunBSSOrderAccess`。
2. 通过百炼控制台的全局管理菜单，为任意 RAM 用户授权任意地域、任意空间的权限。

### 设置业务空间管理员

由超级管理员或现有空间管理员，在百炼控制台左侧导航栏 **权限管理** 页签中为 RAM 用户添加「管理员」权限。

### 开通增值功能

AI 安全护栏（仅北京地域）、模型监控、应用观测等功能，建议使用**阿里云主账号**在控制台完成一次性授权开通。

## 生产环境实践建议

参考 [权限管理](../../raw/application-user-guide/application-permission-management.md) 目录下的概述文档：

- **空间规划**：推荐按环境划分（`project-dev-workspace` / `project-test-workspace` / `project-prod-workspace`）实现严格隔离；也可按业务线划分便于权限与成本管理。
- **限流分配**：将主账号总配额按比例分配到各空间并预留缓冲。例如总配额 1000 QPM：生产 600（60%）、测试 200（20%）、开发 100（10%）、缓冲 100（10%）。

## 限制与注意事项

- 默认业务空间不支持模型白名单和限流，生产环境务必使用自定义空间。
- 用户控制台页面权限**不能限制**该用户名下 API Key 的 API 调用，二者是独立的权限维度。
- `AliyunBSSReadOnlyAccess` / `AliyunBSSOrderAccess` 作用于阿里云全部产品而非仅百炼，授权范围较大，需谨慎评估。
- 账单相关的细粒度页面权限（充值、退款、发票、退订等）在两个策略下差异较大，授权前请对照原文中的细粒度权限表逐项确认。

## 来源文档

- [权限管理](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management-overview)
- [权限管理](../../raw/application-user-guide/application-permission-management.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management)


