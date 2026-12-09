# application permission management

百炼平台的权限管理基于业务空间实现多维度访问控制，支持控制台页面级和模型级的精细化权限分配。通过超级管理员、业务空间管理员和普通用户三种角色体系，满足多地域、多用户的复杂组织架构需求。本文档介绍权限管理的核心概念、配置方式及生产环境最佳实践。

## 核心概念与角色体系

根据 [权限管理](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md)，单个业务空间是进行精细化权限管理和账单分账的最小管理单元。平台定义了三种角色：

### 超级管理员
- **阿里云主账号**或拥有 `AliyunBailianFullAccess` 系统策略的 RAM 用户
- 可跨空间统一管理用户权限、空间可用模型、模型限流和 API Key
- 通过全局管理菜单为任意 RAM 用户授权任意地域、任意空间的权限

### 业务空间管理员
- 拥有特定业务空间**权限管理**页面访问权限的 RAM 用户
- 负责该空间内的用户权限和资源管理
- 自动拥有该业务空间下全部页面的访问权限

### 普通用户
- 根据分配的权限使用资源
- 无法进行权限管理操作

**权限对比表：**

| 功能 | 超级管理员 | 业务空间管理员 | 普通用户 |
|------|-----------|---------------|---------|
| 模型调用/调优/部署限制 | ✓ | ✗ | ✗ |
| 用户管理 | ✓ | ✓ | ✗ |
| 页面权限管理 | ✓ | ✓ | ✗ |
| API Key 管理 | ✓ | ✓ | ✗ |
| OpenAPI 接口权限 | ✗ | ✗ | ✗ |

## 业务空间权限管理

业务空间按地理区域划分，**单个业务空间不能跨地域存在**。各地域的默认业务空间也是独立的空间实体。

### 模型级权限控制

超级管理员可对非默认业务空间设置以下限制：

1. **模型调用限制**：控制模型是否可在该空间调用（控制台 & API），并设置请求数限流和 Token 限流
2. **模型训练限制**：控制模型是否可进行调优及调优后部署
3. **模型部署限制**：控制模型是否可直接部署

> **注意**：默认业务空间无法设置上述限制，全部模型均可调用、调优和部署，且无法限流。

### 用户控制台权限

管理 RAM 用户能否使用该业务空间控制台的功能及具体页面访问权限。此权限**不影响** API Key 的调用能力。

## API Key 权限机制

根据 [权限管理概述](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md)，API Key 遵循以下规则：

### 归属关系
- 单个 API Key 只能归属一个地域内的一个业务空间和一个用户
- 不能转移给其他业务空间或其他用户
- API Key 的可调用功能和模型限流与**归属业务空间**的权限保持一致
- **不受**用户控制台权限管理的影响

### 生命周期管理

**重要变更（2026年3月25日）：**
- 华北2（北京）地域新创建的 API Key 均归属主账号
- 2026年3月25日前由 RAM 用户创建的 API Key 与该用户绑定，删除 RAM 用户时会同步删除这些 API Key（不可恢复）
- 2026年3月25日及之后创建的 API Key 不与 RAM 用户级联，删除用户后仍保留有效

| 触发操作 | 主账号 API Key | RAM 账号 API Key |
|---------|---------------|-----------------|
| 主动删除 | 立即失效，不可恢复 | 立即失效，不可恢复 |
| 将账号移出业务空间 | — | 失效（重新加入后恢复） |
| 在 RAM 控制台删除账号 | — | 2026.3.25前：同步删除<br>2026.3.25后：不受影响 |

### IP 白名单
华北2（北京）地域的 API Key 支持设置 IP 访问白名单。

## OpenAPI 接口权限

RAM 用户默认无权调用百炼应用的数据、知识库、Prompt 工程及长期记忆等功能的 OpenAPI。需由**阿里云主账号**在 RAM 控制台添加以下权限之一：

- `AliyunBailianDataFullAccess`：可调用全部应用 API
- `AliyunBailianDataReadOnlyAccess`：仅可调用只读类 API（如查询文件状态、查询知识库创建任务状态等）

详细 API 目录参见 [应用组件 API 参考](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-dir.md)。

## 账单与预付费权限

RAM 用户默认无权查看账单和购买预付费产品，需在 RAM 控制台添加特定权限：

- **查看账单**：添加 `AliyunBSSReadOnlyAccess` 权限
- **购买预付费产品**：添加 `AliyunBSSOrderAccess` 权限

> **注意**：以上权限将授予 RAM 用户查看阿里云**全部产品**账单或购买**全部预付费产品**的权限，请谨慎授权。

## 常用配置操作

### 设置超级管理员
需要阿里云主账号或具备 `AliyunRAMFullAccess` 权限的 RAM 用户操作：

1. 前往 RAM 控制台，为目标 RAM 用户添加 `AliyunBailianFullAccess` 和 `AliyunBSSOrderAccess` 权限
2. 完成后即可通过全局管理菜单进行跨空间权限管理

### 设置业务空间管理员
需要超级管理员或业务空间管理员操作：

1. 在百炼控制台左侧导航栏的**权限管理**页签内，为 RAM 用户添加**管理员**权限

### 设置模型调用权限
1. 若不使用默认业务空间，需保证业务空间已为特定模型开通调用权限
2. 在全局管理菜单中配置模型可用性和限流策略

## 生产环境最佳实践

### 空间规划策略

**按环境划分（推荐）：**
```
project-dev-workspace    # 开发环境
project-test-workspace   # 测试环境
project-prod-workspace   # 生产环境
```

**按业务线划分：**
```
marketing-team-workspace  # 市场部门
customer-team-workspace   # 售后部门
```

### 限流策略

将主账号总配额按比例分配给各业务空间，并预留缓冲应对突发流量。

**示例（总配额 1000 QPM）：**
- 生产空间：600 QPM (60%)
- 测试空间：200 QPM (20%)
- 开发空间：100 QPM (10%)
- 预留缓冲：100 QPM (10%)

## 限制与注意事项

1. **地域隔离**：业务空间不能跨地域，各地域默认空间相互独立
2. **默认空间限制**：默认业务空间无法设置模型调用/训练/部署限制和限流
3. **API Key 不可转移**：创建后无法变更归属的业务空间或用户
4. **OpenAPI 权限独立**：需单独在 RAM 控制台配置，不受业务空间权限影响
5. **账单权限范围**：授予的账单/购买权限覆盖阿里云全部产品，非仅百炼平台

更多详细信息请参考 [权限管理完整文档](../../raw/application-user-guide/application-permission-management.md)。

## 来源文档

- [权限管理](../../raw/application-user-guide/application-permission-management.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management)
- [权限管理](../../raw/application-user-guide/application-permission-management/application-permission-management-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management-overview)


