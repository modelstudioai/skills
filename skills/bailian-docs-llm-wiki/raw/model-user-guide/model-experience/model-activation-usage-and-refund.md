---
source_url: https://help.aliyun.com/zh/model-studio/model-activation-usage-and-refund
---

# 万相和 Happy 系列模型开通与退订说明

万相（Wan）系列和 Happy 系列模型需要单独开通。本文说明受影响模型、开通与退订的方法、调用时的余额要求，以及开通期间的余额预留与提现限制。

<a id="适用范围"></a>

<a id="model-activation-scope"></a>

## 适用范围

万相（Wan）系列和 Happy 系列（happyhorse、happyoyster、happywan、happyshrimp）模型需要单独开通。开通阿里云百炼服务后，系统不会默认开通下表中的模型，您需要在模型详情页或模型开通管理页面单独开通，也可以随时关闭。

-   未开通时，无法通过 API 或百炼控制台的体验中心调用这些模型。
-   开通时按地域逐个开通，开通状态按账号和地域管理；关闭服务时，所有已开通地域会同时关闭。

<a id="受影响模型"></a>

<a id="model-activation-models"></a>

## 受影响模型

以下模型受本说明中的开通、余额和关闭规则约束。

| 模型类型 | 模型 ID |
| --- | --- |
| 视频生成（万相系列） | wan3.0-video-prime、wan3.0-video、wan2.7-r2v-2026-06-12、wan2.7-t2v-2026-06-12、wan2.7-t2v-2026-04-25、wan2.7-i2v-2026-04-25、wan2.7-videoedit、wan2.7-r2v、wan2.7-i2v、wan2.7-t2v |
| 图像生成（万相系列） | wan2.7-image-pro、wan2.7-image、image-instance-segmentation |
| 视频生成（Happy 系列） | happyhorse-1.1-t2v、happyhorse-1.1-i2v、happyhorse-1.1-r2v、happyhorse-1.0-t2v、happyhorse-1.0-i2v、happyhorse-1.0-r2v、happyhorse-1.0-video-edit |
| 视频生成（Happy 系列） | happywan、happywan-prime、happywan-prime-us |
| 世界模型（Happy 系列） | happyoyster-1.5-adventure、happyoyster-1.0-adventure、happyoyster-1.0-directing、happyoyster-1.0-acting |
| 音乐生成（Happy 系列） | happyshrimp-2.0 |

<a id="开通服务"></a>

<a id="model-activation-open"></a>

## 开通服务

您可以通过以下两种方式开通服务。

<a id="方式一-在模型详情页开通"></a>

#### 方式一：在模型详情页开通

1.  登录百炼控制台，进入[模型广场](https://bailian.console.aliyun.com/cn-beijing/model/market)。
2.  搜索并打开目标模型的详情页。未登录时，页面的开通按钮不可用。
3.  在详情页单击**开通服务**。
4.  确认开通后，模型状态变为已开通。

<a id="方式二-在模型开通管理页面开通"></a>

#### 方式二：在模型开通管理页面开通

1.  登录百炼控制台，进入[模型开通管理](https://bailian.console.aliyun.com/cn-beijing/settings/model-service-manage)页面。
2.  找到目标模型，单击**开通服务**并确认。

如需在其他地域使用，请切换到对应地域后重复上述步骤。

<a id="调用服务"></a>

<a id="model-activation-call"></a>

## 调用服务

1.  确认目标地域的目标模型已开通。
2.  [获取并配置 API Key](../../model-api-reference/preparations/get-api-key.md)。
3.  万相系列接口说明见[万相3.0-视频生成API参考](../../model-api-reference/video-generation-api/wan-api-reference/wan3-video-generation-api-reference.md)，happyhorse 接口说明见[HappyHorse API 参考](../../model-api-reference/video-generation-api/happyhorse-api-reference.md)，happyoyster 接入说明见[HappyOyster 快速开始](../../model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md)。HappyShrimp 接口说明见[HappyShrimp 音乐生成 API 参考](../../_short/happyshrimp-music-generation-api-reference-6609851a0adb2028.md)。
4.  调用时请保证账号余额充足，避免因欠费停机影响调用。

体验中心的调用同样需要先开通对应的模型。

<a id="关闭服务"></a>

<a id="model-activation-close"></a>

## 关闭服务

关闭后，**该账号下所有已开通地域的同系列模型都会停止服务**，API 和体验中心均无法继续调用。如需继续使用，可重新开通。

您可以通过以下两种方式关闭服务。

<a id="方式一-在模型详情页关闭"></a>

#### 方式一：在模型详情页关闭

1.  进入任一已开通地域的目标模型详情页。
2.  单击**关闭服务**并确认。

<a id="方式二-在模型开通管理页面关闭"></a>

#### 方式二：在模型开通管理页面关闭

1.  进入[模型开通管理](https://bailian.console.aliyun.com/cn-beijing/settings/model-service-manage)页面。
2.  找到目标模型，单击**关闭服务**并确认。

<a id="余额与提现"></a>

<a id="model-activation-balance"></a>

## 余额与提现

开通上述系列模型期间，系统会从账号余额中预留一部分金额作为运行保障。该部分余额在服务开通期间不可提现，超出预留额度的余额可正常提现。

如需提现被预留的余额，请按以下步骤操作：

1.  关闭所有地域的对应系列模型服务。
2.  等待预留金额解除占用。关闭服务后，预留金额不会立即释放，建议等待约 48 小时。48 小时为建议等待时间，实际是否可提现以[费用与成本](https://billing-cost.console.aliyun.com/home)控制台展示为准。
3.  前往费用与成本控制台提交提现，并按页面提示完成操作。
