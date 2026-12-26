---
source_url: https://help.aliyun.com/zh/model-studio/long-term-memory-api
---

# 长期记忆开放接口

本文档介绍长期记忆的开放接口，用户可以通过接口干预记忆挖掘策略，管理记忆结果。

> **警告**
>
> 旧版多模态交互长期记忆接口即将下架。新业务请直接使用新版[记忆库](../application-user-guide/agent-context/memory-library-overview/overview.md)。

<a id="使用说明"></a>

<a id="d1a5290122apk"></a>

## 使用说明

1.  如需使用长期记忆能力，请先在应用配置界面开启长期记忆开关。
    
2.  开启长期记忆后，默认启用通用记忆配置，记忆用户的个人信息、兴趣爱好、近期行为等，并在后续对话中自动召回，无需额外操作。以userid维度进行记忆的存储。
    
3.  如需根据业务场景自定义记忆策略，可使用本文档提供的接口。API配置后即时生效，并自动覆盖系统默认的记忆策略。
    
4.  如需对记忆结果进行查询和修改，可使用本文档提供的接口。
    

Endpoint: sfmmultimodalapp.cn-beijing.aliyuncs.com

Region: cn-beijing

<a id="接入示例"></a>

<a id="2bb0e52735pc8"></a>

## 接入示例

<a id="java"></a>

<a id="1420dce759a6u"></a>

### java

第一步：引入sdk

<a id="code-block"></a>

```text
<dependency>
    <groupId>com.aliyun</groupId>
    <artifactId>sfmmultimodalapp20250909</artifactId>
    <version>1.1.2</version>
</dependency>
```

第二步：代码示例

<a id="code-block-2"></a>

```json
        Config config = new Config();
        config.setAccessKeyId("*");
        config.setAccessKeySecret("*");

        config.setEndpoint("********");
        config.setRegionId("********");
        Client client = new Client(config);

        QueryMemoryConfigRequest request = new QueryMemoryConfigRequest();
        request.setWorkspaceId("llm-*"); //百炼的工作空间ID
        request.setAppId("*");  //百炼多模态交互 Agent APPID
        request.setUserDefinedId("*");

        QueryMemoryConfigResponse queryProfileResponse = client.queryMemoryConfig(request);
        System.out.println(JsonUtils.toJson(queryProfileResponse.getBody()));
```

<a id="python"></a>

<a id="04bea2316ajo2"></a>

### python

第一步：安装sdk

pip install -i [http://yum.tbsite.net/aliyun-pypi/simple/](http://yum.tbsite.net/aliyun-pypi/simple/)\--extra-index-url [http://yum.tbsite.net/pypi/simple/](http://yum.tbsite.net/pypi/simple/)\--trusted-host=yum.tbsite.net alibabacloud-sfmmultimodalapp20250909==1.1.2

第二步：代码示例

<a id="code-block-3"></a>

```json
import sys
from typing import List

from Tea.exceptions import UnretryableException, TeaException
from alibabacloud_sfmmultimodalapp20250909.client import Client as SfmMultiModalApp20250909Client
from alibabacloud_tea_openapi import models as open_api_models
from alibabacloud_sfmmultimodalapp20250909 import models as sfm_multi_modal_app_20250909_models

class PopRequest:
    def __init__(self):
        pass

    @staticmethod
    def create_client() -> SfmMultiModalApp20250909Client:
        config = open_api_models.Config(
            access_key_id='*',
            access_key_secret='*'
        )

        config.endpoint = f'*******'
        return SfmMultiModalApp20250909Client(config)

    @staticmethod
    def main(
            args: List[str],
    ) -> None:
        client = PopRequest.create_client()
        memory_config_request = sfm_multi_modal_app_20250909_models.QueryMemoryConfigRequest(
            workspace_id='*',
            app_id='*',
            user_defined_id='*'
        )
        headers = {}
        try:
            # 复制代码运行请自行打印 API 的返回值
            res = client.query_memory_config(memory_config_request)
            print('body', res.body)
            if res.body.success:
                print('data', res.body.data)
        except UnretryableException as e:
            # 网络异常
            print(e)
        except TeaException as e:
            # 业务异常
            print(e)
        except Exception as e:
            # 其他异常
            print(e)

if __name__ == '__main__':
    PopRequest.main(sys.argv[1:])
```

**前置条件**

1.  需要首先登录阿里云，进入访问控制，为请求的ram账号分配权限：AliyunSFMMultiModalAppFullAcces，管理阿里云多模态交互 Agent（sfmmultimodalapp）的权限。
2.  ram账号同时必须在百炼有该工作空间id的权限。

<a id="接口列表"></a>

<a id="3bb0fa4fd079y"></a>

## 接口列表

公共响应参数

| 参数 | 类型 | 必填 | 描述 |
| --- | --- | --- | --- |
| requestId | String | 是 | 请求Id |
| success | Boolean | 是 | 是否成功 |
| code | String | 是 | 返回码 |
| httpStatusCode | Integet | 是 | http状态码 |
| message | String | 否 | 返回消息 |
| data | Object | 否 | 返回数据 |

<a id="记忆策略配置"></a>

<a id="79474034d2o6a"></a>

### 记忆策略配置

<a id="用户画像-profile"></a>

<a id="9ac3778ce55ee"></a>

#### 用户画像（profile）

用户画像用于设定具体的记忆挖掘策略，例如个人信息、兴趣爱好、行为偏好等。

多模态交互 Agent 提供默认的用户画像挖掘规则，基本覆盖个人生活和工作场景。如需自定义，可参考以下接口。支持按账号级别和应用级别配置用户画像。

通过接口完成配置后，将覆盖默认的用户画像配置。

<a id="23e15497aanvk"></a>

##### 1\. 创建profile\_schema(CreateProfile)

入参：

| 参数 |  | 类型 | 必填 | 描述 |
| --- | --- | --- | --- | --- |
| userDefinedId |  | String | 否 | 用户id(用户唯一标识，在工作空间下保持唯一) |
| workspaceId |  | varchar | 是 | 空间id |
| appId |  | String | 是 | 应用id |
| name |  | String | 是 | profile名称 |
| description |  | String | 是 | profile描述 |
| attributes |  | Array | 是 | 属性 |
|  | \[0\].name | String | 是 | 名称，应该尽可能保证在语义中唯一，不然会对抽取效果有一定影响，如\[“姓名”、“名称”、“名字”\]，\[“年龄”，“年纪”，“岁数”\] 不应该同时出现 |
|  | \[0\].description | String | 否 | 描述 |
|  | \[0\].immutable | Boolean | 否 | 是否不可修改，默认False |
|  | \[0\].defaultValue | String | 否 | 初始值, 如果immutable为True则必填 |

出参：

| 参数 | 类型 | 必填 | 描述 |
| --- | --- | --- | --- |
| requestId | String | 是 | 请求Id |
| schemaId | String | 是 | 用户画像Id |
| name | String | 是 | profile名称 |
| description | String | 是 | profile描述 |

<a id="e094dad32fr6u"></a>

##### 2\. 更新profile\_schema(UpdateProfile)

入参：

| 参数 |  | 类型 | 必填 | 描述 |
| --- | --- | --- | --- | --- |
| userDefinedId |  | String | 否 | 用户id(用户唯一标识，在工作空间下保持唯一) |
| workspaceId |  | varchar | 是 | 百炼工作空间id |
| appId |  | String | 是 | 多模态应用id |
| name |  | String | 否 | profile名称 |
| description |  | String | 否 | profile描述 |
| attributesOperations |  | Array | 是 | 属性 |
|  | \[0\].op | String | 是 | 枚举值："add"表示新增, "update"表示更新, "delete"表示删除 |
|  | \[0\].attributeId | String | 否 | attribute\_id, op为"update"或者"delete"为必填 |
|  | \[0\].name | String | 否 | 名称，add时必填,如果name变更，可能会造成之前的值有异常 |
|  | \[0\].description | String | 否 | 描述 |
|  | \[0\].defaultValue | String | 否 | 默认值 |

出参：

| 参数 | 类型 | 必填 | 描述 |
| --- | --- | --- | --- |
| requestId | String | 是 | 请求Id |
| name | String | 是 | profile名称 |
| description | String | 是 | profile描述 |

<a id="e9a4da0fa465b"></a>

##### 3\. 删除profile\_schema(DeleteProfile)

入参：

| 参数 | 类型 | 必填 | 描述 |
| --- | --- | --- | --- |
| userDefinedId | String | 否 | 用户id |
| workspaceId | varchar | 是 | 空间id |
| appId | String | 是 | 应用id |

出参：

| 参数 | 类型 | 必填 | 描述 |
| --- | --- | --- | --- |
| requestId | String | 是 | 请求Id |

<a id="b71ce30e262ah"></a>

##### 4\. 获取profile\_schema详情(QueryProfile)

入参：

| 参数 | 类型 | 必填 | 描述 |
| --- | --- | --- | --- |
| userDefinedId | String | 否 | 用户id |
| workspaceId | varchar | 是 | 空间id |
| appId | String | 是 | 应用id |

出参：

| 参数 |  | 类型 | 必填 | 描述 |
| --- | --- | --- | --- | --- |
| name |  | String | 是 | profile名称 |
| description |  | String | 是 | profile描述 |
| attributes |  | Object | 是 | 属性 |
|  | \[0.\]attributeId | String | 是 | 属性id |
|  | \[0.\]name | String | 是 | 名称 |
|  | \[0.\]description | String | 否 | 描述 |
|  | \[0.\]immutable | Boolean | 否 | 不可修改，默认False |
|  | \[0.\]defaultValue | String | 否 | 初始值, 如果immutable为True则必填 |

<a id="a99714aed5gug"></a>

##### 5\. 获取用户画像数据(QueryUserProfile)

入参：

| 参数 | 类型 | 必填 | 描述 |
| --- | --- | --- | --- |
| userDefinedId | String | 是 | 用户id |
| workspaceId | varchar | 是 | 工作空间id |
| appId | String | 是 | 应用id |

出参：

| 参数 |  | 类型 | 必填 | 描述 |
| --- | --- | --- | --- | --- |
| name |  | String | 是 | profile名称 |
| description |  | String | 是 | profile描述 |
| attributes |  | Object | 是 | 属性 |
|  | \[0.\]id | String | 是 | id |
|  | \[0.\]name | String | 是 | 名称 |
|  | \[0.\]value | String | 否 | 值 |

<a id="记忆片段配置-memory-config"></a>

<a id="82f08f025erca"></a>

#### 记忆片段配置（memory config）

记忆片段用于挖掘用户画像之外的零散记忆片段，例如近期行为等。可以通过prompt配置具体的记忆策略。

<a id="7c57ae5affe7c"></a>

##### 1\. 更新记忆片段配置(PatchMemoryConfig)

不存在就新增，存在就修改

入参：

| 参数 | 类型 | 必填 | 描述 |
| --- | --- | --- | --- |
| userDefinedId | String | 否 | 用户id |
| workspaceId | String | 是 | 空间id |
| appId | String | 是 | 应用id |
| prompt | String | 否 | 自定义指令，影响记忆抽取的效果 |
| autoUpdate | Boolean | 否 | 记忆合并更新，建议传true，避免数据膨胀 |
| expirationTime | integer | 否 | 记忆过期时间 |
| topK | integer | 否 | 最大召回数量 |
| threshold | Double | 否 | 最低阈值，建议值0.03 |

出参：

| 参数 | 类型 | 必填 | 描述 |
| --- | --- | --- | --- |
| requestId | String | 是 | 请求id |

<a id="ec6d97090bq0t"></a>

##### 2\. 查询记忆片段配置(QueryMemoryConfig)

入参：

| 参数 | 类型 | 必填 | 描述 |
| --- | --- | --- | --- |
| userDefinedId | String | 否 | 用户id |
| workspaceId | varchar | 是 | 空间id |
| appId | String | 是 | 应用id |

出参：

| 参数 | 类型 | 必填 | 描述 |
| --- | --- | --- | --- |
| requestId | String | 是 | 请求id |
| prompt | String | 否 | 自定义指令，影响记忆抽取的效果，对应新增记忆的customInstructions |
| autoUpdate | Boolean | 否 | 记忆合并更新，建议传true，避免数据膨胀 |
| expirationTime | integer | 否 | 记忆过期时间 |
| topK | integer | 否 | 最大召回数量 |
| threshold | Double | 否 | 最低阈值，建议值0.03 |

<a id="记忆数据管理"></a>

<a id="eb7c8662f0l1d"></a>

### 记忆数据管理

<a id="记忆管理-memory"></a>

<a id="cf388941172h6"></a>

#### 记忆管理(memory)

记忆管理接口，用于查询、编辑单个用户的记忆挖掘结果。

<a id="23f73a143b0je"></a>

##### 1\. 新增记忆内容(CreateMemory)

入参：

| 参数 |  | 类型 | 必填 | 描述 |
| --- | --- | --- | --- | --- |
| userDefinedId |  | String | 是 | 用户id |
| workspaceId |  | String | 是 | 空间id |
| appId |  | String | 是 | 应用id |
| content |  | String | 否 | 自定义内容，固定会存入记忆数据content和messagesJson必填一个 |
| projectId |  | String | 是 | 用户画像：profile\_project<br><br>记忆片段：observation\_project |
| messagesJson |  | String | 否 | 消息列表，Json字符串，messages\[0\].role String messages\[0\].content String｜Array 支持多模态，参考Omni入参 |
| prompt |  | String | 否 | 自定义指令，影响记忆抽取的效果，比如，”仅关注用户的职业信息，不要关注年龄，性别等隐私信息” |
| autoUpdate |  | Boolean | 否 | 记忆合并更新，建议传true，避免数据膨胀 |
| expirationTime |  | Integer | 否 | 过期时间，值域\[1-180\]<br><br>\-1 表示不过期 |
| metaData |  | Object | 否 | 元信息,(建议传如下字段) |
|  | \[0\].dialog\_id | String | 否 | 对话id，用于记录属于哪轮对话 |
|  | \[0\].locationName | String | 否 | 地理位置（语义） |
|  | \[0\].workspaceId | String | 否 | 百炼工作空间id |
|  | \[0\].geoCoordinate | String | 否 | 坐标，格式参考坐标转换 - 高德地图 API |
|  | \[0\].mediaDesc | Array | 否 | 多模态信息表述 |

mediaDesc

|  |  |  |  |  |
| --- | --- | --- | --- | --- |
| **参数** | **类型** | **必填** | **描述** |  |
| url | String | 否 | 多模态文件url |  |
| description | String | 否 | 对应文本描述信息 |  |

出参：

| 参数 |  | 类型 | 必填 | 描述 |
| --- | --- | --- | --- | --- |
| requestId |  | String | 是 | 请求Id |
| memoryNodes |  | Array |  | 变更的记忆列表 |
|  | \[0\].memoryNodeId | String | 是 | 多模态文件url |
|  | \[0\].content | String | 是 | 对应文本描述信息 |
|  | \[0\].event | String | 是 | 记忆事件，表示新增，更新，删除<br>"ADD","UPDATE","DELETE" |
|  | \[0\].oldContent | String | 否 | 过去的内容，仅当event为"UPDATE"时有效 |

<a id="34f3d7442cukq"></a>

##### 2\. 查询记忆列表(QueryMemoryList)

入参：

| 参数 | 类型 | 必填 | 描述 |
| --- | --- | --- | --- |
| userDefinedId | String | 是 | 用户id |
| workspaceId | varchar | 是 | 空间id |
| appId | String | 是 | 应用id |
| projectId | String | 否 | 用户画像：profile\_project<br><br>记忆片段：observation\_project，<br><br>多模态应用为必填，语音应用可空 |
| pageSize | Integer | 否 | 每页大小，默认10 |
| pageNum | Integer | 否 | 页号，默认1 |

出参：

| 参数 |  | 类型 | 必填 | 描述 |
| --- | --- | --- | --- | --- |
| userDefinedId |  | String | 是 | 用户id |
| workspaceId |  | varchar | 是 | 空间id |
| appId |  | String | 是 | 应用id |
| memoryNodes |  | Array | 是 | 记忆列表 |
|  | \[0\].memoryNodeId | String | 是 | 生成的记忆唯一Id |
|  | \[0\].content | String | 是 | 生成的记忆内容 |
|  | \[0\].timestamp | String | 是 | 消息时间戳 |
|  | \[0\].createdAt | String | 是 | 创建时间 |
|  | \[0\].updatedAt | String | 是 | 更新时间 |
|  | \[0\].projectId | String | 是 | 在add/update时所指定的projectId，可能为空 |
|  | \[0\].metaData | Obejct | 否 | 元信息 |
| total |  | Integer | 是 | 总数 |
| pageSize |  | Integer | 是 | 每页大小 |
| pageNum |  | Integer | 是 | 页号 |

<a id="136a883fe5vcg"></a>

##### 3\. 删除记忆内容(DeleteMemory)

入参：

| 参数 | 类型 | 必填 | 描述 |
| --- | --- | --- | --- |
| userDefinedId | String | 是 | 用户id |
| workspaceId | varchar | 是 | 空间id |
| appId | String | 是 | 应用id |
| memoryNodeId | String | 是 | 生成的记忆唯一Id |

出参：

| 参数 |  | 类型 | 必填 | 描述 |
| --- | --- | --- | --- | --- |
| requestId |  | String | 是 | 请求Id |

<a id="47c058bd10eeq"></a>

##### 4\. 修改记忆内容(UpdateMemory)

入参：

|  |  |  |  |  |
| --- | --- | --- | --- | --- |
| **参数** | **类型** | **必填** | **描述** |  |
| userDefinedId | String | 是 | 用户id |  |
| workspaceId | varchar | 是 | 空间id |  |
| appId | String | 是 | 应用id |  |
| memoryNodeId | String | 是 | 生成的记忆唯一Id |  |
| projectId | String | 否 | 用户画像：profile\_project<br><br>记忆片段：observation\_project |  |
| metaData |  | Object | 否 | 元信息，建议如下传 |
|  | \[0\].dialog\_id | String | 否 | 对话id，用于记录属于哪轮对话 |
|  | \[0\].locationName | String | 否 | 地理位置（语义） |
|  | \[0\].workspaceId | String | 否 | 工作空间id |
|  | \[0\].geoCoordinate | String | 否 | 坐标，格式参考坐标转换 - 高德地图 API |
|  | \[0\].mediaDesc | Array | 否 | 多模态信息表述 |

mediaDesc

|  |  |  |  |  |
| --- | --- | --- | --- | --- |
| **参数** | **类型** | **必填** | **描述** |  |
| url | String | 否 | 多模态文件url |  |
| description | String | 否 | 对应文本描述信息 |  |

<a id="附录"></a>

<a id="42432a7a445h3"></a>

## 附录

目前，基于用户维度的长期记忆，可挖掘和召回以下内容：

> **说明**
>
> 下面表格是默认的用户画像，如果通过接口定义用户画像，这些内容将会被覆盖掉。

<table><tbody><tr><td><p>profile模块</p></td><td><p>profile</p></td><td><p>举例</p></td></tr><tr><td rowspan="12"><p>个人信息</p></td><td><p>姓名：包括姓名、昵称、英文名等</p></td><td><p>用户名字叫小白，英文名叫Mike</p></td></tr><tr><td><p>出生日期：出生年月日、年龄、年龄段、星座、属相等</p></td><td><p>用户生日是1月22日，属牛</p></td></tr><tr><td><p>性别</p></td><td><p>用户是女生</p></td></tr><tr><td><p>民族</p></td><td><p>用户是朝鲜族人，能听懂韩语但不太会讲</p></td></tr><tr><td><p>身高、体重、血型</p></td><td><p>用户身高160cm，是O型血</p></td></tr><tr><td><p>职业</p></td><td><p>用户之前在金融公司上班，现在自己创业开餐厅</p></td></tr><tr><td><p>教育背景</p></td><td><p>用户毕业于清华大学计算机系，毕业时间是2016年</p></td></tr><tr><td><p>重要日期：纪念日等</p></td><td><p>5月1日是用户的结婚纪念日</p></td></tr><tr><td><p>过敏史</p></td><td><p>用户对鸡蛋过敏，不能食用任何含鸡蛋的食物</p><p>用户对花粉过敏，春天尽量不去植物多的地方</p></td></tr><tr><td><p>地域：所在城市、家庭/公司/学校住址、籍贯等</p></td><td><p>用户是江苏人，在上海工作</p><p>用户的公司地点在陆家嘴</p></td></tr><tr><td><p>语言：母语、第二语言、方言等</p></td><td><p>用户会说英文和粤语，最近在学习日语</p></td></tr><tr><td><p>宗教信仰</p></td><td><p>用户没有宗教信仰，但偶尔会去寺庙走走</p></td></tr><tr><td rowspan="10"><p>兴趣偏好</p></td><td><p>饮食偏好：口味、菜系、饮食文化、食物名称、餐厅名称、饮食禁忌、用餐习惯等</p></td><td><p>用户喜辣，爱吃四川火锅</p><p>用户不喜欢吃香菜</p><p>用户喜欢研究葡萄酒文化</p><p>用户对鸡蛋过敏</p></td></tr><tr><td><p>旅行偏好：目的地类型、目的地名称、旅行方式、季节偏好、住宿类型等</p></td><td><p>用户喜欢自然风光类景点</p><p>用户喜欢冬天去滑雪</p><p>用户偏向选择住民宿</p></td></tr><tr><td><p>购物偏好：购物方式、偏好品牌、价格敏感度、支付习惯等</p></td><td><p>用户喜欢双十一在淘宝囤货，喜欢研究各种打折活动</p><p>用户爱买xx品牌的衣服</p></td></tr><tr><td><p>阅读偏好：文学类型、书籍类型、书籍名称、作者名称、阅读习惯等</p></td><td><p>用户喜欢法国文学</p><p>用户喜欢读余华的书</p><p>用户倾向于阅读纸质书</p></td></tr><tr><td><p>收听偏好：音乐/播客/有声书等类型和名称、歌手/主播/创作者的风格和名字、收听平台、收听时段、收听时长等</p></td><td><p>用户喜欢早晨上班路上听科技播客</p><p>用户喜欢听周杰伦的歌</p><p>用户喜欢利用碎片时间听英语口语课</p></td></tr><tr><td><p>观影偏好：内容领域、电影/电视/综艺/纪录片/话剧等的类型和名称、演员/导演/博主等的类型和名字等</p></td><td><p>用户最近爱看短剧</p><p>用户喜欢喜剧片，最爱的演员是xxx</p><p>用户最喜欢的探店博主是xxx</p></td></tr><tr><td><p>运动偏好：运动项目、运动频率、运动场地等</p></td><td><p>用户最近每周至少晨跑三次</p><p>用户喜欢骑行，不擅长打篮球</p></td></tr><tr><td><p>出行偏好：常用交通工具、座位偏好等</p></td><td><p>用户短途出行倾向于高铁而不是飞机</p><p>用户喜欢靠窗的座位</p></td></tr><tr><td><p>衣着偏好：着装风格、配色风格、服装材质和图案、服装品牌等</p></td><td><p>用户喜欢棉质衣服，因为更透气舒适</p><p>用户喜欢休闲风格的穿着，尤其是牛仔裤</p></td></tr><tr><td><p>其他兴趣偏好，具体到细分的类别和名称</p></td><td><p>用户喜欢摄影，爱拍人像</p><p>用户最近对插花很感兴趣</p></td></tr><tr><td rowspan="4"><p>生活习惯和状态</p></td><td><p>作息：睡眠习惯、生活规律等</p></td><td><p>用户每天要午睡30分钟</p></td></tr><tr><td><p>对话风格：喜欢的对话风格</p></td><td><p>用户希望助手用活泼的语气对话</p></td></tr><tr><td><p>思考方式：感性/理性，喜欢直接获得答案/通过对话引导思考等</p></td><td><p>用户希望引导思考而不是直接给出答案</p></td></tr><tr><td><p>技能水平：语言、运动等的技能水平</p></td><td><p>用户英语口语一般，希望通过练习快速提升</p></td></tr><tr><td rowspan="5"><p>健康状况</p></td><td><p>基础指标：BMI、血压、心率等</p></td><td><p>用户BMI偏低，医生建议适当增重</p></td></tr><tr><td><p>身体异常状况：生病、感到身体不适等</p></td><td><p>用户最近有点感冒，喉咙不舒服</p></td></tr><tr><td><p>心理状况：焦虑、兴奋、疲惫等</p></td><td><p>用户最近心情不好，因为心爱的小狗去世了</p></td></tr><tr><td><p>人格特质：MBTI类型等</p></td><td><p>用户是ESTJ人格</p></td></tr><tr><td><p>医疗记录：手术/住院记录、长期用药清单、术后恢复计划等</p></td><td><p>用户刚刚做了阑尾手术，最近每天要服用三次xx药物</p></td></tr><tr><td rowspan="4"><p>生活记录</p></td><td><p>购物历史：最近购入的商品</p></td><td><p>用户前两天买了很多清洁用品</p></td></tr><tr><td><p>浏览历史：影音、文章等浏览和阅读历史</p></td><td><p>用户今天把甄嬛传看到了30集</p></td></tr><tr><td><p>行程历史：最近去过的城市、地点</p></td><td><p>用户昨天去了故宫和天安门</p></td></tr><tr><td><p>设备密码</p></td><td><p>用户家里的Wi-Fi密码是29283238</p></td></tr><tr><td rowspan="2"><p>个人计划</p></td><td><p>短期计划：会议安排、购物清单、医院就诊等</p></td><td><p>用户明天要去超市购买水果和水杯</p><p>用户下周一要去牙科复诊</p></td></tr><tr><td><p>长期计划：职业规划、健身计划、减重目标、学习计划、财务目标等，以及完成进展</p></td><td><p>用户计划今年内减肥10斤</p></td></tr><tr><td rowspan="3"><p>家庭相关</p></td><td><p>家庭成员/朋友基础信息：名字、年龄、职业、生活偏好等</p></td><td><p>用户的女儿叫小浩，3岁，最近喜欢看绘本</p><p>用户最好的朋友是Lily，认识5年了，生日是10月15号</p></td></tr><tr><td><p>家庭成员/朋友生活状况：孩子的营养补充计划、喜欢的游戏和玩具、学校班级等，老人的健康状态、饮食习惯等</p></td><td><p>用户的妈妈有高血压，每天早上要吃降压药</p><p>用户的儿子现在三年级，每周要上美术班</p></td></tr><tr><td><p>宠物相关：品种、昵称、年龄、体重、饮食偏好、性格、身体状况等</p></td><td><p>用户家里有一只叫旺财的狗，喜欢吃鸡腿</p></td></tr></tbody></table>
