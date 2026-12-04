# voice customization api directory

音色定制是百炼平台语音合成能力的配套 API 集合，用于生成可供语音合成模型使用的自定义音色。该目录当前包含两类能力：**音色复刻**（基于真实音频样本复制目标说话人音色）与 **音色设计**（通过描述性条件生成符合要求的音色）。本页作为 API 索引，说明两类能力的定位、接入路径与使用注意事项。

## 能力构成

根据 [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) 目录，音色定制下划分为两个独立的 API 参考文档：

| 子能力 | 定位 | 输入形态 | 参考文档 |
| --- | --- | --- | --- |
| 音色复刻 | 以真实录音为样本，复刻指定说话人的音色 | 音频样本（URL 或文件） | [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) |
| 音色设计 | 不依赖真实录音，按描述条件生成新音色 | 文本描述 / 音色属性条件 | [音色设计](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) |

两者产出物一致：一个可被语音合成接口引用的音色标识（voice ID）。选择依据是**是否持有目标说话人的授权音频**——有样本走复刻，无样本走设计。

## 典型使用流程

1. **创建音色**：调用音色复刻或音色设计接口，提交音频样本或描述条件。
2. **获取音色标识**：接口返回音色 ID，作为后续合成的入参。
3. **管理音色**：按需执行查询列表、查询详情、更新、删除等生命周期操作。
4. **合成语音**：在语音合成请求中传入音色 ID，替代预置音色。

> **注意**：[音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) 原文为目录页，仅列出两个子文档入口，未给出具体模型名称、请求参数、返回字段与错误码。上述流程为通用接入模式，实际接口签名、必填参数与音色 ID 命名规则请以子文档为准，不要按本页推断字段名。

## 关键参数说明

目录页本身不定义参数。集成时需从子文档中确认以下几类信息：

- **模型标识**：音色定制接口所使用的 model 名称，以及该音色可适配的语音合成模型（复刻音色通常与特定合成模型版本绑定）。
- **音色标识**：创建时指定的前缀/名称，以及返回的完整 voice ID。
- **样本约束**（复刻）：音频格式、采样率、时长上下限、公网可访问的 URL 要求。
- **描述条件**（设计）：性别、年龄、语气、语速等可控维度及其取值范围。
- **鉴权与地域**：API Key 传递方式、服务 Endpoint 与所属地域。

## 限制与注意事项

- **音色与合成模型需匹配**：定制音色一般只能用于创建时指定的合成模型，跨模型调用可能失败，切换合成模型前应确认兼容性。
- **配额与有效期**：单账号可创建的音色数量、音色闲置回收策略等约束在子文档中定义，批量创建前需先确认。
- **音频样本质量**（复刻）：背景噪声、多人混音、时长不足会显著影响复刻效果，建议使用单人、干净、足长的录音。
- **合规要求**：复刻他人音色须取得说话人明确授权，避免用于身份冒用等场景。
- **文档结构可能变动**：目录中的子文档路径（如 `sound-reengraving.md`）为原始文档命名，若链接失效请以 [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) 的最新目录结构为准。

## 相关入口

- 音色复刻接口详情：[音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)
- 音色设计接口详情：[音色设计](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)

## 来源文档

- [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md)


