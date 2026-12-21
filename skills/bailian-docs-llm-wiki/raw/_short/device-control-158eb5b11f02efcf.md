---
source_url: https://help.aliyun.com/zh/model-studio/device-control
---

# 实现硬件设备控制能力

本文档用于指导开发者如何加载并使用多模态交互 Agent 中的 技能-指令 模块，用以控制设备。

<a id="1-开发准备"></a>

<a id="3a06e12436dhh"></a>

## 1\. 开发准备

⚠️注意：先参考[SDK安装](../application-user-guide/agent-development/application-gallery/multimodal-products/multimodal-sdk.md)完成应用创建及SDK对接。

<a id="1-1-多模态应用创建和配置"></a>

<a id="d225394c7383d"></a>

### 1.1. 多模态应用创建和配置

根据[项目配置](multimodal-app-configuration-8919f99b339e17da.md)的文档完成应用的配置，指令模块配置见下：

-   **指令模块应用配置**

在应用配置界面，点击“**添加**”，勾选需要的系统指令，如音量设置。

![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/1597593571/p990048.png)

添加完成后，将在应用上显示已配置的指令模块，如下图所示。

![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/1597593571/p990047.png) **注意，红框部分不可更改，否则会导致模块无法解析** ![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/1597593571/p990049.png)

<a id="1-2-端侧sdk开发和对接"></a>

<a id="4a3496763ao1g"></a>

### 1.2. 端侧SDK开发和对接

在启用指令模块功能前，要求设备已完成SDK接入，不同类型的硬件设备需要根据不同的SDK接入方式进行开发和对接。

<a id="2-使用官方设备端c-sdk-支持rtos-linux-实现设备控制能力"></a>

<a id="82905d5382pfr"></a>

## 2\. 使用官方设备端C SDK（支持RTOS/Linux）实现设备控制能力

参考[设备端C SDK](mmi-rtos-sdk-dbfd414713bc31c9.md)。

<a id="2-1-加载模块说明"></a>

<a id="e3b46bbcb51yw"></a>

### 2.1. 加载模块说明

启用指令模块对应功能，首先需要在工程配置中添加对应的组件库；组件库在 SDK 包 `qwen_sdk/libs/` 目录下，名称以 `libc_mmi_cmd_` 开头，如音量控制组件 `libc_mmi_cmd_volume.a`。

加载组件库示例代码如下（ESP32平台）：

<a id="code-block"></a>

```cmake
//加载预编译库
add_prebuilt_library(volume_command ${LIBS_DIR}/libc_mmi_cmd_volume.a)

target_link_libraries(${COMPONENT_TARGET} INTERFACE
    volume_command
)
```

<a id="2-2-引用头文件说明"></a>

<a id="23cd21be66ax7"></a>

### 2.2. 引用头文件说明

在加载组件库后，源码中需要引用对应指令模块的头文件，位于 SDK 包 `qwen_sdk/include/c_mmi_cmd/` 目录下，如音量控制组件引用 `c_mmi_cmd_volume.h`；回调类型 `c_mmi_cmd_event_callback` 定义在 `c_mmi_cmd.h`。

<a id="2-3-注册事件回调"></a>

<a id="4a60e6f009a0j"></a>

### 2.3. 注册事件回调

每个指令模块提供独立的注册接口 `c_mmi_cmd_<module>_register`，回调类型统一为 `c_mmi_cmd_event_callback`，在 `c_mmi_cmd.h` 中定义如下：

<a id="code-block-2"></a>

```c
/**
 * @brief command 事件回调函数类型
 *
 * @details 当 command 模块收到云端对应指令时触发，用于处理指令事件
 *
 * @param event  事件类型，取值为对应指令模块的事件枚举
 * @param req_id 请求 ID 字符串
 * @param params 事件参数，根据事件类型不同指向相对应的参数结构体，没有参数时为 NULL
 * @return int32_t 返回 0 表示处理成功，非 0 表示处理失败
 */
typedef int32_t(*c_mmi_cmd_event_callback)(uint32_t event, char *req_id, void *params);

/**
 * @brief 注册音量指令模块回调（其余模块同理，替换为对应模块名）
 *
 * @param cb 回调函数，用户来实现，用于处理指令事件
 * @return int32_t 返回 0 表示处理成功，非 0 表示处理失败
 */
int32_t c_mmi_cmd_volume_register(c_mmi_cmd_event_callback cb);
```

可用的指令模块注册接口包括：`c_mmi_cmd_volume_register`、`c_mmi_cmd_brightness_register`、`c_mmi_cmd_device_register`、`c_mmi_cmd_screen_register`、`c_mmi_cmd_multimedia_register`、`c_mmi_cmd_application_register`、`c_mmi_cmd_camera_register`、`c_mmi_cmd_recording_register`、`c_mmi_cmd_music_register`、`c_mmi_cmd_telephone_register` 等。

如音量设置组件示例代码如下：

<a id="code-block-3"></a>

```c
#include "c_mmi_cmd_volume.h"

static int32_t _cmd_vol_callback(uint32_t event, char *req_id, void *p)
{
    ... // 此函数事件枚举和参数内容见下节
}

int main(void)
{
    ...	// 其他业务逻辑

    c_mmi_cmd_volume_register(_cmd_vol_callback);

    ... // 其他业务逻辑
}
```

<a id="2-4-实现指令响应函数"></a>

<a id="e10b6d5ccewef"></a>

### 2.4. 实现指令响应函数

指令响应函数相关事件及参数在对应模块头文件（如 `c_mmi_cmd_volume.h`）中均有说明：

如音量设置组件相关说明下：

<a id="code-block-4"></a>

```c
#define C_MMI_CMD_VALUE_UNDEFINED       0x7FFFFFFF

//type 音量类型枚举定义
enum {
    C_MM_CMD_TYPE_UNKNOWN = 0,
    C_MM_CMD_TYPE_SYSTEM,
    C_MM_CMD_TYPE_MEDIA,
    C_MM_CMD_TYPE_CALL
};

/*************************** 音量设置组件开始 ***************************/
//event 音量设置相关命令的枚举定义
enum {
    C_MMI_CMD_VOLUME_UNKNOWN = 0,
    C_MMI_CMD_VOLUME_INCREASE,
    C_MMI_CMD_VOLUME_DECREASE,
    C_MMI_CMD_VOLUME_SET,
    C_MMI_CMD_VOLUME_MUTE,
    C_MMI_CMD_VOLUME_UNMUTE
};

//params 音量设置相关命令的参数定义
typedef struct {
    uint32_t value;		// 当值为 C_MMI_CMD_VALUE_UNDEFINED 表示默认值（用户自定义）
    uint32_t type;		// 类型取值为上面的 C_MM_CMD_TYPE_*
} c_mm_volume_param_t;
/*************************** 音量设置组件结束 ***************************/
```

示例代码如下：

<a id="code-block-5"></a>

```c
#include "c_mmi_cmd_volume.h"

static int32_t _cmd_vol_callback(uint32_t event, char *req_id, void *p)
{
    c_mm_volume_param_t *param = (c_mm_volume_param_t *)p;
    (void)req_id;

   // 根据event和指令参数进行处理，具体由用户实现
   // 例如，可以根据 event 类型执行不同的音量操作
    switch (event) {
        case C_MMI_CMD_VOLUME_SET:			// 设置音量
            UTIL_LOG_I("set volume to [%u] for [%u]", param->value, param->type);
            break;
        case C_MMI_CMD_VOLUME_INCREASE:		// 音量增大
            UTIL_LOG_I("increase volume by [%u] for [%u]", param->value, param->type);
            break;
        case C_MMI_CMD_VOLUME_DECREASE:		// 音量减小
            UTIL_LOG_I("decrease volume by [%u] for [%u]", param->value, param->type);
            break;
        case C_MMI_CMD_VOLUME_MUTE:			// 静音
            UTIL_LOG_I("mute");
            break;
        case C_MMI_CMD_VOLUME_UNMUTE:		// 解除静音
            UTIL_LOG_I("unmute");
            break;
        default:
            UTIL_LOG_W("invalid volume command");
            return UTIL_ERR_FAIL;
            break;
    }
    return UTIL_SUCCESS;
}
```

参数示例如下：

-   场景一：音量调大一点

<a id="code-block-6"></a>

```c
uint32_t event = C_MMI_CMD_VOLUME_INCREASE;

c_mm_volume_param_t param =
{
    .value = C_MMI_CMD_VALUE_UNDEFINED,
    .type = C_MM_CMD_TYPE_SYSTEM
};
```

-   场景二：通话音量调低10

<a id="code-block-7"></a>

```c
uint32_t event = C_MMI_CMD_VOLUME_DECREASE;

c_mm_volume_param_t param =
{
    .value = 10,
    .type = C_MM_CMD_TYPE_CALL
};
```

-   场景三：通话音量调低/调高/设置到10

<a id="code-block-8"></a>

```c
uint32_t event = C_MMI_CMD_VOLUME_SET;

c_mm_volume_param_t param =
{
    .value = 10,
    .type = C_MM_CMD_TYPE_CALL
};
```

<a id="3-使用官方android-ios-sdk-实现设备控制能力"></a>

<a id="dcf638e0a4880"></a>

## 3.使用官方Android/iOS SDK 实现设备控制能力

在 Android 和 iOS SDK 中，服务端下发的结果会透传给客户端，客户端解析下发结果`payload.output.extra_info.commands`中的指令名称，执行对应的指令操作。系统指令和对应的说明请参考：[项目配置](multimodal-app-configuration-8919f99b339e17da.md)。

服务端下发指令格式示例：

<a id="code-block-9"></a>

```json
{
    "commands": [
        {
            "name": "send_sms",
            "params": [
                {
                    "name": "send_to",
                    "value": "妈妈",
                    "normValue": "妈妈"
                },
                {
                    "name": "sms_content",
                    "value": "明天下雨记得带伞",
                    "normValue": "明天下雨记得带伞"
                }
            ]
        }
    ]
}
```

在客户端实现设备控制：

-   Android

<a id="code-block-10"></a>

```java
private void executeCommand(String command) {
        Log.d(TAG, "执行命令: " + command);

        try {
            String cmdName = new JSONArray(command).getJSONObject(0).getString("name");

            switch (cmdName) {
                case "visual_qa":
                    executeVQACommand();
                    break;
                case "quit_videochat":
                    stopVideoMode();
                    break;
                case "set_volume":
                    setVolume(command); //解析音量参数
                    break;
                case "quit":
                    quit();
                    break;
                    // .....
                default:
                    executeDefaultCommand();
                    break;
            }
        } catch (Exception e) {
            Log.e(TAG, "命令执行失败", e);
            isExecutingCommand = false;
        }
    }
```

-   iOS

<a id="code-block-11"></a>

```swift
//handle command
private func handleCommand(output: [String: Any]?) -> [[String: Any]]?{
    guard let output = output,
              let extraInfo = output["extra_info"] as? [String: Any],
              let commandsString = extraInfo["commands"] as? String,
          let commandsData = commandsString.data(using: .utf8) else {
        return nil
    }

    do {
            // 解析commands字符串为JSON数组
            if let commands = try JSONSerialization.jsonObject(with: commandsData) as? [[String: Any]] {

                for command in commands {
                    let name = command["name"] as? String
                        if name == "visual_qa" {
                            self.executeVQACommand()
                        }else if name == "quit_videochat"{
                            self.quitVideoMode()
                        }else if name == "set_volume"{
                            self.setVolume(command)
                        }else if name == "quit"{
                            self.quit()
                        }
                    //......
                    }
                return commands
            }
            return nil
        } catch {
            print("解析commands时出错: \(error)")
            return nil
        }
    }
```
