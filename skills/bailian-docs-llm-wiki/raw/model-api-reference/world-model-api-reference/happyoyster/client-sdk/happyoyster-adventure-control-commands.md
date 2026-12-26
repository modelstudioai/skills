---
source_url: https://help.aliyun.com/zh/model-studio/happyoyster-adventure-control-commands
---

# Adventure 控制指令

查询 Adventure 1.0 和 1.5 的交互动作，以及 Android、iOS 和 Web SDK 的移动与视角参数。

体验进入 `running` 后，调用 `sendCommand`。要同时移动、转动视角和执行动作，在一次调用中传入三个参数。这里的控制指令不是[文本指令](../../../../_short/happyoyster-adventure-instruct-travel-api-refere-ccf96f037fe5f95d.md)。

<a id="交互动作"></a>

<a id="ho-adventure-actions"></a>

## 交互动作

按进房返回的 `model` 选择对应的表。Web 和 Android 使用 `interaction`，iOS 使用 `interactionKey`。指令值区分大小写。

<a id="adventure-1-0"></a>

### Adventure 1.0

happyoyster-1.0-adventure

| 值 | 动作 |
| --- | --- |
| `SPACE` | 跳跃 |
| `J` | 攻击 |
| `K` | 切换姿态 |
| `L` | 冲刺 |

<a id="adventure-1-5"></a>

### Adventure 1.5

happyoyster-1.5-adventure

| 值 | 动作 |
| --- | --- |
| `ATTACK` | 攻击 |
| `JUMP` | 跳跃 |
| `SPRINT` | 冲刺 |
| `STAND_UP` | 站起 |
| `CLAP` | 拍手 |
| `SIT_DOWN` | 坐下 |
| `PICK_UP` | 拾取物品 |
| `WAVE` | 挥手 |
| `THUMBS_UP` | 竖起大拇指 |
| `LIGHTS_ON` | 打开车头灯 |
| `HONK` | 鸣笛 |

<a id="移动与视角"></a>

<a id="ho-adventure-movement-and-view"></a>

## 移动与视角

Adventure 1.0 和 1.5 使用相同的移动和视角参数。移动填入 `translation`，视角变化填入 `rotation`。每个参数传一个值；斜向移动或转动时，传组合值。

<a id="移动方向"></a>

### 移动方向

| 方向 | Android | Web | iOS |
| --- | --- | --- | --- |
| 前 | `W` | `Front` | `.front` |
| 后 | `S` | `Back` | `.back` |
| 左 | `A` | `Left` | `.left` |
| 右 | `D` | `Right` | `.right` |
| 左前 | `W_A` | `Front_Left` | `.frontLeft` |
| 右前 | `W_D` | `Front_Right` | `.frontRight` |
| 左后 | `S_A` | `Back_Left` | `.backLeft` |
| 右后 | `S_D` | `Back_Right` | `.backRight` |

<a id="视角旋转"></a>

### 视角旋转

| 方向 | Android / Web | iOS |
| --- | --- | --- |
| 上 | `Mouse_Up` | `.mouseUp` |
| 下 | `Mouse_Down` | `.mouseDown` |
| 左 | `Mouse_Left` | `.mouseLeft` |
| 右 | `Mouse_Right` | `.mouseRight` |
| 左上 | `Mouse_Up_Left` | `.mouseUpLeft` |
| 右上 | `Mouse_Up_Right` | `.mouseUpRight` |
| 左下 | `Mouse_Down_Left` | `.mouseDownLeft` |
| 右下 | `Mouse_Down_Right` | `.mouseDownRight` |

<a id="调用示例"></a>

<a id="ho-adventure-command-examples"></a>

## 调用示例

单次动作调用一次。持续移动或转动视角时，在按住期间按帧提交当前输入。

**Android：Adventure 1.5 前进时向左看并挥手（主线程调用）**

<a id="code-block"></a>

```kotlin
HappyOyster.sendCommand(AdventureCommand("W", "Mouse_Left", "WAVE"))
```

**iOS：Adventure 1.5 前进时向左看并挥手**

<a id="code-block-2"></a>

```swift
travel.sendCommand(OysterAdventureCommand(
    translation: .front, rotation: .mouseLeft, interactionKey: "WAVE"
))
```

**Web：Adventure 1.0 前进时向左看并切换姿态**

<a id="code-block-3"></a>

```typescript
await travel.sendCommand({
  translation: "Front",
  rotation: "Mouse_Left",
  interaction: "K"
});
```

松开一个控件时，保留其他仍按住的输入。Android 和 Web 将已松开的字段设为 `None` 并发送一次。iOS 在全部松开后停止发送，无须补发停止指令。

各端的调用条件见 [Android SDK 接入指南](../../../../_short/happyoyster-android-sdk-integration-guide-0ec60cb58a01b74a.md#ho-android-bp-s6bh)、[iOS SDK API 参考](ios-sdk-2/happyoyster-ios-sdk-api-reference.md#ho-ios-sendcommand-h)和 [Web SDK 接入指南](../../../../_short/happyoyster-web-sdk-integration-guide-b01827224f96aa20.md)。
