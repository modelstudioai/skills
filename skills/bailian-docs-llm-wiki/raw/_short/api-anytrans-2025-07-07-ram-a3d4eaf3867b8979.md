---
source_url: https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-ram
---

# 授权信息

访问控制（RAM）是阿里云提供的管理用户身份与资源访问权限的服务。使用 RAM 可以让您避免与其他用户共享阿里云账号密钥，并可按需为用户授予最小权限。RAM 中使用权限策略描述授权的具体内容。

本文为您介绍_大模型服务平台百炼_为 RAM 权限策略定义的操作（Action）、资源（Resource）和条件（Condition）。_大模型服务平台百炼_的 RAM 代码（RamCode）为_anytrans_，支持的授权粒度为_操作级_。

<a id="权限策略通用结构"></a>

<a id="auth-detail-51"></a>

## 权限策略通用结构

权限策略支持 JSON 格式，其通用结构如下：

<a id="code-block"></a>

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "<Effect>",
      "Action": "<Action>",
      "Resource": "<Resource>",
      "Condition": {
        "<Condition_operator>": {
          "<Condition_key>": [
            "<Condition_value>"
          ]
        }
      }
    }
  ]
}
```

各字段含义如下：

-   Effect：权限策略效果。取值：Allow（允许）、Deny（拒绝）。
    
-   Action：授予允许或拒绝权限的具体操作。具体信息，请参见[操作（Action）](api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md#title-auth-detail-2)。
    
-   Resource：受操作影响的具体对象，您可以使用资源 ARN 来描述指定资源。具体信息，请参见[资源（Resource）](api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md#title-auth-detail-3)。
    
-   Condition：指授权生效的条件。可选字段。具体信息，请参见[条件（Condition）](api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md#title-auth-detail-4)。
    
    -   Condition\_operator：条件运算符，不同类型的条件对应不同的条件运算符。具体信息，请参见[权限策略基本元素](https://help.aliyun.com/zh/ram/policy-elements)。
    -   Condition\_key：条件关键字。
    -   Condition\_value：条件关键字对应的值。

<a id="操作-action"></a>

<a id="title-auth-detail-2"></a>

## 操作（Action）

下表是_大模型服务平台百炼_定义的操作，这些操作可以在 RAM 权限策略语句的`Action`元素中使用，用来授予执行该操作的权限。下面对表中的具体项提供说明：

-   操作：是指具体的权限点。
    
-   API：是指操作对应的 API 接口。
    
-   访问级别：是指每个操作的访问级别，取值为写入（Write）、读取（Read）或列出（List）。
    
-   资源类型：是指操作中支持授权的资源类型。具体说明如下：
    
    -   对于必选的资源类型，用前面加 \* 表示。
    -   对于不支持资源级授权的操作，用`全部资源`表示。
-   条件关键字：是指云产品自身定义的条件关键字。该列不体现适用于任何操作的[通用条件关键字](https://help.aliyun.com/zh/ram/policy-elements)。
    
-   关联操作：是指成功执行操作所需要的其他权限。操作者必须同时具备关联操作的权限，操作才能成功。
    

| 操作 | API | 访问级别 | 资源类型 | 条件关键字 | 关联操作 |
| --- | --- | --- | --- | --- | --- |
| anytrans:BatchTranslate | [BatchTranslate](api-anytrans-2025-07-07-batchtranslate-03c43974e055a8f8.md) | none | \*全部资源<br><br>`*` | 无 | 无 |
| anytrans:SubmitHtmlTranslateTask | [SubmitHtmlTranslateTask](api-anytrans-2025-07-07-submithtmltranslatetask-bb68adf11840baff.md) | none | \*全部资源<br><br>`*` | 无 | 无 |
| anytrans:TermQuery | [TermQuery](api-anytrans-2025-07-07-termquery-31434acdcc11b5ec.md) | none | \*全部资源<br><br>`*` | 无 | 无 |
| anytrans:GetImageTranslateTask | [GetImageTranslateTask](api-anytrans-2025-07-07-getimagetranslatetask-bc96c532ed8dd316.md) | none | \*全部资源<br><br>`*` | 无 | 无 |
| anytrans:BatchTranslateForHtml | BatchTranslateForHtml | none | \*全部资源<br><br>`*` | 无 | 无 |
| anytrans:SubmitDocTranslateTask | [SubmitDocTranslateTask](api-anytrans-2025-07-07-submitdoctranslatetask-5bae9cea9c11fbac.md) | none | \*全部资源<br><br>`*` | 无 | 无 |
| anytrans:TermEdit | [TermEdit](api-anytrans-2025-07-07-termedit-f58215262b3fcb7e.md) | none | \*全部资源<br><br>`*` | 无 | 无 |
| anytrans:GetLongTextTranslateTask | [GetLongTextTranslateTask](api-anytrans-2025-07-07-getlongtexttranslatetask-8e14e37a1ab68111.md) | none | \*全部资源<br><br>`*` | 无 | 无 |
| anytrans:SubmitLongTextTranslateTask | [SubmitLongTextTranslateTask](api-anytrans-2025-07-07-submitlongtexttranslatet-795a585074f441ae.md) | none | \*全部资源<br><br>`*` | 无 | 无 |
| anytrans:GetDocTranslateTask | [GetDocTranslateTask](api-anytrans-2025-07-07-getdoctranslatetask-6304223b6828fd12.md) | none | \*全部资源<br><br>`*` | 无 | 无 |
| anytrans:TextTranslate | [TextTranslate](api-anytrans-2025-07-07-texttranslate-fa6808fa890d9f74.md) | none | \*全部资源<br><br>`*` | 无 | 无 |
| anytrans:SubmitImageTranslateTask | [SubmitImageTranslateTask](api-anytrans-2025-07-07-submitimagetranslatetask-1c449f349196ab98.md) | none | \*全部资源<br><br>`*` | 无 | 无 |
| anytrans:GetHtmlTranslateTask | [GetHtmlTranslateTask](api-anytrans-2025-07-07-gethtmltranslatetask-b9a09e71d9742b5d.md) | none | \*全部资源<br><br>`*` | 无 | 无 |

<a id="资源-resource"></a>

<a id="title-auth-detail-3"></a>

## 资源（Resource）

下表是_大模型服务平台百炼_定义的资源，这些资源可以在 RAM 权限策略语句的`Resource`元素中使用，用来授予对该资源执行具体操作的权限。 其中，资源 ARN 是资源在阿里云上的唯一标识。具体说明如下：

-   `{#}`为变量标识，需要您替换为实际值。例如：`{#ramcode}`需要您替换为实际的云服务RAM代码。
    
-   `*`表示全部。例如：
    
    -   `{#resourceType}`为`*`时：表示全部资源。
    -   `{#regionId}`为`*`时：表示全部地域。
    -   `{#accountId}`为`*`时：表示全部阿里云账号。

| 资源类型 | 资源 ARN |
| --- | --- |

<a id="条件-condition"></a>

<a id="title-auth-detail-4"></a>

## 条件（Condition）

_大模型服务平台百炼_未定义产品级别的条件关键字。如需查看适用于所有云产品的通用条件关键字，请参见[通用条件关键字](https://help.aliyun.com/zh/ram/policy-elements)。

<a id="相关操作"></a>

<a id="auth-detail-71"></a>

## 相关操作

您可以创建自定义权限策略，并将权限策略授予 RAM 用户、RAM 用户组或 RAM 角色。具体操作如下：

-   [创建自定义权限策略](https://help.aliyun.com/zh/ram/create-a-custom-policy)
-   [为 RAM 用户授权](https://help.aliyun.com/zh/ram/user-guide/grant-permissions-to-the-ram-user)
-   [为 RAM 用户组授权](https://help.aliyun.com/zh/ram/user-guide/grant-permissions-to-a-ram-user-group)
-   [为 RAM 角色授权](https://help.aliyun.com/zh/ram/user-guide/grant-permissions-to-a-ram-role)
