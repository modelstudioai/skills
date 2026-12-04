---
source_url: https://help.aliyun.com/zh/model-studio/omni-voice-list
---

# 音色列表

Qwen-Omni 和 Qwen-LiveTranslate 模型支持的音色、试听、voice 参数值及语言范围。

<a id="omni-音色"></a>

## Omni 音色

<a id="模型与默认音色"></a>

### 模型与默认音色

-   <a id="qwen38-voices"></a>
    
    **Qwen3.8-Omni 系列**：`qwen3.8-omni-flash-realtime`；默认音色：`Tina`。
    
-   <a id="afe9cac84a4q0"></a>
    
    **Qwen3.5-Omni 系列**：Qwen3.5-Omni、Qwen3.5-Omni-Realtime 系列（`qwen3.5-omni-plus`、`qwen3.5-omni-flash`、`qwen3.5-omni-plus-realtime`、`qwen3.5-omni-flash-realtime`）；默认音色：`Tina`。
    
-   <a id="773cc75ab7j98"></a>
    
    **Qwen3-Omni 系列**：`qwen3-omni-flash`、`qwen3-omni-flash-realtime-2025-09-15`；默认音色：`Cherry`。
    

Qwen3.8-Omni-Flash-Realtime 支持 36 种语种和方言的语音生成，与 Qwen3.5-Omni-Realtime 一致；模型整体范围见[语音生成语言](qwen-omni.md#d54e85c641oux)。各音色的具体范围见下表。

通过 `session.audio.output.voice` 设置 Qwen3.8-Omni-Flash-Realtime 音色，详见[音色配置](../../../model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md#session-audio-voice)；自定义音色参见[声音复刻](qwen-omni-voice-cloning-user-guide.md)。

系统音色与声音复刻支持的方言范围不同。复刻前请查看[声音复刻的语言要求](qwen-omni-voice-cloning-user-guide.md#fe3daa6c3f7jw)。

<a id="共用语言范围"></a>

### 共用语言范围

以下清单只列外语；各音色的中文口音或方言在表格中单独注明。

<a id="omni-foreign-28-1"></a>

**28 种外语**：英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语、泰语、印度尼西亚语、阿拉伯语、越南语、土耳其语、芬兰语、波兰语、印地语、荷兰语、捷克语、乌尔都语、他加禄语、瑞典语、丹麦语、希伯来语、冰岛语、马来语、挪威语、波斯语。

<a id="omni-foreign-9-2"></a>

**9 种外语**：英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语。

| 音色及 `voice` 值 | 描述与试听 | 适用模型 | 支持语言 |
| --- | --- | --- | --- |
| 甜甜<br><br>`Tina` | 我的声音像温热的奶茶，甜甜的、暖暖的，但解决问题可一点都不含糊哦！ | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 林欣宜<br><br>`Cindy` | 台湾说话嗲嗲的小姐姐 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（台湾口音） ＋ [28 种外语](#omni-foreign-28-1) |
| 清欢<br><br>`Liora Mira` | 用声音织就烟火人间的温柔 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 林川野<br><br>`Raymond` | 声音清亮，爱吃外卖的宅男 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 泽恩<br><br>`Zane` | 磁性迷人 | Qwen3.8-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 卡捷琳娜<br><br>`Katerina` | 御姐音色，韵律回味十足 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列<br><br>Qwen3-Omni 系列 | **Qwen3.8-Omni 系列 / Qwen3.5-Omni 系列**：中文（普通话） ＋ [28 种外语](#omni-foreign-28-1)<br><br>**Qwen3-Omni 系列**：中文 ＋ [9 种外语](#omni-foreign-9-2) |
| 甜茶<br><br>`Ryan` | 节奏拉满，戏感炸裂，真实与张力共舞 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列<br><br>Qwen3-Omni 系列 | **Qwen3.8-Omni 系列 / Qwen3.5-Omni 系列**：中文（普通话） ＋ [28 种外语](#omni-foreign-28-1)<br><br>**Qwen3-Omni 系列**：中文 ＋ [9 种外语](#omni-foreign-9-2) |
| 温柔生活博主-舒然<br><br>`Mia` | 以细腻声音，传递慢生活美学与日常治愈力量的生活艺术家 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 绵绵<br><br>`Cici` | 邻家妹妹，活泼可爱，声线软糯 | Qwen3.8-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 予安<br><br>`Theo Calm` | 在静默处传递理解，在言语间疗愈人心。 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 苏瑶<br><br>`Serena` | 温柔小姐姐 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 四月<br><br>`Maia` | 知性与温柔的碰撞 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 江晨<br><br>`Evan` | 男大学生，年下奶狗 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 小乔妹<br><br>`Qiao` | 超关键！她不是普通可爱，而是'表面甜妹，个性十足' | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（台湾口音） ＋ [28 种外语](#omni-foreign-28-1) |
| 茉兔<br><br>`Momo` | 撒娇搞怪，逗你开心 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 伟伦<br><br>`Wil` | 在深圳长大的港台腔小哥哥 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 台普-安琪<br><br>`Angel` | 略带台式口音，她超甜的哦！ | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 东厂-李公公<br><br>`Li Cassian` | 话中三分留白、七分察言观色 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 喜剧担当-阿逗<br><br>`Joyner` | 搞笑、夸张、接地气 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 金爷<br><br>`Gold` | 西海岸黑人 Rapper | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 詹妮弗<br><br>`Jennifer` | 品牌级、电影质感般美语女声 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列<br><br>Qwen3-Omni 系列 | **Qwen3.8-Omni 系列 / Qwen3.5-Omni 系列**：中文（普通话） ＋ [28 种外语](#omni-foreign-28-1)<br><br>**Qwen3-Omni 系列**：中文 ＋ [9 种外语](#omni-foreign-9-2) |
| 艾登<br><br>`Aiden` | 精通厨艺的美语大男孩 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 敏儿<br><br>`Mione` | 成熟，知性英国邻家妹妹 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 四川-晴儿<br><br>`Sunny` | 甜到你心里的川妹子 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列<br><br>Qwen3-Omni 系列 | **Qwen3.8-Omni 系列 / Qwen3.5-Omni 系列**：中文（四川话） ＋ [28 种外语](#omni-foreign-28-1)<br><br>**Qwen3-Omni 系列**：中文（四川话） ＋ [9 种外语](#omni-foreign-9-2) |
| 北京-晓东<br><br>`Dylan` | 北京胡同里长大的少年 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列<br><br>Qwen3-Omni 系列 | **Qwen3.8-Omni 系列 / Qwen3.5-Omni 系列**：中文（北京话） ＋ [28 种外语](#omni-foreign-28-1)<br><br>**Qwen3-Omni 系列**：中文（北京话） ＋ [9 种外语](#omni-foreign-9-2) |
| 四川-程川<br><br>`Eric` | 一个跳脱市井的四川成都男子 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列<br><br>Qwen3-Omni 系列 | **Qwen3.8-Omni 系列 / Qwen3.5-Omni 系列**：中文（四川话） ＋ [28 种外语](#omni-foreign-28-1)<br><br>**Qwen3-Omni 系列**：中文（四川话） ＋ [9 种外语](#omni-foreign-9-2) |
| 天津-李彼得<br><br>`Peter` | 天津相声，专业捧哏 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列<br><br>Qwen3-Omni 系列 | **Qwen3.8-Omni 系列 / Qwen3.5-Omni 系列**：中文（天津话） ＋ [28 种外语](#omni-foreign-28-1)<br><br>**Qwen3-Omni 系列**：中文（天津话） ＋ [9 种外语](#omni-foreign-9-2) |
| 阿樸伯<br><br>`Joseph Chen` | 我是阿樸伯，本名陳志樸，南洋老華僑。 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（闽南话） ＋ [28 种外语](#omni-foreign-28-1) |
| 陕西-秦川<br><br>`Marcus` | 面宽话短，心实声沉——老陕的味道。 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列<br><br>Qwen3-Omni 系列 | **Qwen3.8-Omni 系列 / Qwen3.5-Omni 系列**：中文（陕西话） ＋ [28 种外语](#omni-foreign-28-1)<br><br>**Qwen3-Omni 系列**：中文（陕西话） ＋ [9 种外语](#omni-foreign-9-2) |
| 南京-老李<br><br>`Li` | 骂骂咧咧的南京话伯伯。 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列<br><br>Qwen3-Omni 系列 | **Qwen3.8-Omni 系列 / Qwen3.5-Omni 系列**：中文（南京话） ＋ [28 种外语](#omni-foreign-28-1)<br><br>**Qwen3-Omni 系列**：中文（南京话） ＋ [9 种外语](#omni-foreign-9-2) |
| 粤语-阿强<br><br>`Rocky` | 幽默风趣的阿强，在线陪聊 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列<br><br>Qwen3-Omni 系列 | **Qwen3.8-Omni 系列 / Qwen3.5-Omni 系列**：中文（广东话） ＋ [28 种外语](#omni-foreign-28-1)<br><br>**Qwen3-Omni 系列**：中文（粤语） ＋ [9 种外语](#omni-foreign-9-2) |
| 粤语-阿清<br><br>`Kiki` | 甜美的港妹闺蜜 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列<br><br>Qwen3-Omni 系列 | **Qwen3.8-Omni 系列 / Qwen3.5-Omni 系列**：中文（粤语） ＋ [28 种外语](#omni-foreign-28-1)<br><br>**Qwen3-Omni 系列**：中文（粤语） ＋ [9 种外语](#omni-foreign-9-2) |
| 素熙<br><br>`Sohee` | 温柔开朗，情绪丰富的韩国欧尼 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 艾莉卡<br><br>`Eliška` | 每个单词都传递中欧的匠心与温度 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 阿列克<br><br>`Alek` | 一开口，是战斗民族的冷，也是毛呢大衣下的暖 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 阿尔达<br><br>`Arda` | 不高亢，也不低沉，干净利落中带着温润的气质 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 多尔切<br><br>`Dolce` | 慵懒的意大利大叔 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 莱恩<br><br>`Lenn` | 理性是底色，叛逆藏在细节里——穿西装也听后朋克的德国青年。 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 小野杏<br><br>`Ono Anna` | 鬼灵精怪的青梅竹马 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 索尼莎<br><br>`Sonrisa` | 热情开朗的拉美大姐 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 博德加<br><br>`Bodega` | 热情的西班牙大叔 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 安德雷<br><br>`Andre` | 声音磁性，自然舒服、沉稳男生 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 拉迪奥·戈尔<br><br>`Radio Gol` | 足球诗人 Rádio Gol！今天我要用名字为你们解说足球。 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 阿力<br><br>`Rizky` | 印尼的青年小伙，声线个性 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 萝雅<br><br>`Roya` | 热爱运动的女孩，拥有一颗自由的心。 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 阿幸<br><br>`Hana` | 爱狗狗的越南成熟姐姐 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 雅克<br><br>`Jakub` | 波兰小镇文艺青年，声线磁性性感 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 海娜<br><br>`Griet` | 荷兰成熟又文艺的女性 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 玛丽娜<br><br>`Marina` | 一个在多元文化城市中长大的女孩。 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 西芮<br><br>`Siiri` | 内敛温柔，语速舒缓如湖面微澜 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 林恩<br><br>`Ingrid` | 挪威乡村姑娘 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 海娜<br><br>`Sigga` | 冰岛小镇的知性女青年 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 雅娜<br><br>`Bea` | 爱喝咖啡的菲律宾甜甜小姐姐 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 思怡<br><br>`Chloe` | 马来西亚白领女生 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 埃米尔安<br><br>`Emilien` | 浪漫的法国大哥哥 | Qwen3.8-Omni 系列<br><br>Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 龙安灵心<br><br>`longanlingxin` | 知心温暖音<br><br>暂无试听。 | Qwen3.8-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 知芝<br><br>`Sunnybobi` | 大大咧咧的社恐邻家姑娘 | Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 晨煦<br><br>`Ethan` | 标准普通话，带部分北方口音。阳光 温暖 活力 朝气 | Qwen3.5-Omni 系列<br><br>Qwen3-Omni 系列 | **Qwen3.5-Omni 系列**：中文（普通话） ＋ [28 种外语](#omni-foreign-28-1)<br><br>**Qwen3-Omni 系列**：中文 ＋ [9 种外语](#omni-foreign-9-2) |
| 厚<br><br>`Harvey` | 我的声音来自岁月沉淀——低沉、温和，带着一点咖啡与旧书的气息。 | Qwen3.5-Omni 系列 | 中文（普通话） ＋ [28 种外语](#omni-foreign-28-1) |
| 芊悦<br><br>`Cherry` | 阳光积极、亲切自然小姐姐 | Qwen3-Omni 系列 | 中文 ＋ [9 种外语](#omni-foreign-9-2) |
| 不吃鱼<br><br>`Nofish` | 不会翘舌音的设计师 | Qwen3-Omni 系列 | 中文 ＋ [9 种外语](#omni-foreign-9-2) |
| 墨讲师<br><br>`Elias` | 既保持学科严谨性，又通过叙事技巧将复杂知识转化为可消化的认知模块 | Qwen3-Omni 系列 | 中文 ＋ [9 种外语](#omni-foreign-9-2) |
| 上海-阿珍<br><br>`Jada` | 风风火火的沪上阿姐 | Qwen3-Omni 系列 | 中文（上海话） ＋ [9 种外语](#omni-foreign-9-2) |
| 闽南-阿杰<br><br>`Roy` | 诙谐直爽、市井活泼的台湾哥仔形象 | Qwen3-Omni 系列 | 中文（闽南语） ＋ [9 种外语](#omni-foreign-9-2) |

<a id="livetranslate-音色"></a>

## LiveTranslate 音色

<a id="模型与默认音色-2"></a>

### 模型与默认音色

-   <a id="b9e4d3f2a1c5y"></a>
    
    **3.8 / 3.5 实时**：`qwen3.8-livetranslate-flash-realtime`、Qwen3.5-LiveTranslate-Flash-Realtime 系列；默认音色：`Tina`。
    
-   <a id="0a5bde7593gdk"></a>
    
    **3 非实时**：`qwen3-livetranslate-flash`；无默认音色。
    

<a id="共用语言范围-2"></a>

### 共用语言范围

以下清单只列外语；各音色的中文口音或方言在表格中单独注明。

<a id="livetranslate-foreign-28-1"></a>

**28 种外语**：英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语、泰语、印度尼西亚语、阿拉伯语、越南语、土耳其语、芬兰语、波兰语、印地语、荷兰语、捷克语、乌尔都语、菲律宾语、瑞典语、丹麦语、希伯来语、冰岛语、马来语、挪威语、波斯语。

<a id="livetranslate-foreign-9-2"></a>

**9 种外语**：英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语。

| 音色及 `voice` 值 | 描述与试听 | 适用模型 | 支持语言 |
| --- | --- | --- | --- |
| 甜甜<br><br>`Tina` | 我的声音像温热的奶茶，甜甜的、暖暖的，但解决问题可一点都不含糊哦！ | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 林欣宜<br><br>`Cindy` | 台湾说话嗲嗲的小姐姐 | 3.8 / 3.5 实时 | 中文（台湾口音） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 清欢<br><br>`Liora Mira` | 用声音织就烟火人间的温柔 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 知芝<br><br>`Sunnybobi` | 大大咧咧的社恐邻家姑娘 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 林川野<br><br>`Raymond` | 声音清亮，爱吃外卖的宅男 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 晨煦<br><br>`Ethan` | 标准普通话，带部分北方口音。阳光 温暖 活力 朝气 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 予安<br><br>`Theo Calm` | 在静默处传递理解，在言语间疗愈人心。 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 苏瑶<br><br>`Serena` | 温柔小姐姐 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 厚<br><br>`Harvey` | 我的声音来自岁月沉淀——低沉、温和，带着一点咖啡与旧书的气息。 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 四月<br><br>`Maia` | 知性与温柔的碰撞 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 江晨<br><br>`Evan` | 男大学生，年下奶狗 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 小乔妹<br><br>`Qiao` | 超关键！她不是普通可爱，而是'表面甜妹，个性十足' | 3.8 / 3.5 实时 | 中文（台湾口音） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 茉兔<br><br>`Momo` | 撒娇搞怪，逗你开心 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 伟伦<br><br>`Wil` | 在深圳长大的港台腔小哥哥 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 台普-安琪<br><br>`Angel` | 略带台式口音，她超甜的哦！ | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 东厂-李公公<br><br>`Li Cassian` | 话中三分留白、七分察言观色 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 温柔生活博主-舒然<br><br>`Mia` | 以细腻声音，传递慢生活美学与日常治愈力量的生活艺术家 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 喜剧担当-阿逗<br><br>`Joyner` | 搞笑、夸张、接地气 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 金爷<br><br>`Gold` | 西海岸黑人 Rapper | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 卡捷琳娜<br><br>`Katerina` | 御姐音色，韵律回味十足 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 甜茶<br><br>`Ryan` | 节奏拉满，戏感炸裂，真实与张力共舞 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 詹妮弗<br><br>`Jennifer` | 品牌级、电影质感般美语女声 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 艾登<br><br>`Aiden` | 精通厨艺的美语大男孩 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 敏儿<br><br>`Mione` | 成熟，知性英国邻家妹妹 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 素熙<br><br>`Sohee` | 温柔开朗，情绪丰富的韩国欧尼 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 莱恩<br><br>`Lenn` | 理性是底色，叛逆藏在细节里——穿西装也听后朋克的德国青年。 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 小野杏<br><br>`Ono Anna` | 鬼灵精怪的青梅竹马 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 索尼莎<br><br>`Sonrisa` | 热情开朗的拉美大姐 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 博德加<br><br>`Bodega` | 热情的西班牙大叔 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 埃米尔安<br><br>`Emilien` | 浪漫的法国大哥哥 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 安德雷<br><br>`Andre` | 声音磁性，自然舒服、沉稳男生 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 拉迪奥·戈尔<br><br>`Radio Gol` | 足球诗人 Rádio Gol！今天我要用名字为你们解说足球。 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 阿列克<br><br>`Alek` | 一开口，是战斗民族的冷，也是毛呢大衣下的暖 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 阿力<br><br>`Rizky` | 印尼的青年小伙，声线个性 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 萝雅<br><br>`Roya` | 热爱运动的女孩，拥有一颗自由的心。 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 阿尔达<br><br>`Arda` | 不高亢，也不低沉，干净利落中带着温润的气质 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 阿幸<br><br>`Hana` | 爱狗狗的越南成熟姐姐 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 多尔切<br><br>`Dolce` | 慵懒的意大利大叔 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 雅克<br><br>`Jakub` | 波兰小镇文艺青年，声线磁性性感 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 海娜<br><br>`Griet` | 荷兰成熟又文艺的女性 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 艾莉卡<br><br>`Eliška` | 每个单词都传递中欧的匠心与温度 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 玛丽娜<br><br>`Marina` | 一个在多元文化城市中长大的女孩。 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 西芮<br><br>`Siiri` | 内敛温柔，语速舒缓如湖面微澜 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 林恩<br><br>`Ingrid` | 挪威乡村姑娘 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 海娜<br><br>`Sigga` | 冰岛小镇的知性女青年 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 雅娜<br><br>`Bea` | 爱喝咖啡的菲律宾甜甜小姐姐 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 思怡<br><br>`Chloe` | 马来西亚白领女生 | 3.8 / 3.5 实时 | 中文（普通话） ＋ [28 种外语](#livetranslate-foreign-28-1) |
| 芊悦<br><br>`Cherry` | 阳光积极、亲切自然小姐姐 | 3 非实时 | 中文（普通话） ＋ [9 种外语](#livetranslate-foreign-9-2) |
| 不吃鱼<br><br>`Nofish` | 不会翘舌音的设计师 | 3 非实时 | 中文（普通话） ＋ [9 种外语](#livetranslate-foreign-9-2) |
| 上海-阿珍<br><br>`Jada` | 风风火火的沪上阿姐 | 3 非实时 | 中文（上海话） |
| 北京-晓东<br><br>`Dylan` | 北京胡同里长大的少年 | 3 非实时 | 中文（北京话） |
| 四川-晴儿<br><br>`Sunny` | 甜到你心里的川妹子 | 3 非实时 | 中文（四川话） |
| 天津-李彼得<br><br>`Peter` | 天津相声，专业捧哏 | 3 非实时 | 中文（天津话） |
| 粤语-阿清<br><br>`Kiki` | 甜美的港妹闺蜜 | 3 非实时 | 中文（粤语） |
| 四川-程川<br><br>`Eric` | 一个跳脱市井的四川成都男子 | 3 非实时 | 中文（四川话） |
