# 方法参考与归属

本包为本项目重新编写的精简方法，未复制第三方 Skill 正文。不是 Lovart 原版或其提示词还原。

- Lovart 当前账号实测：research/lovart-poster-20260912/实测结论.md；仅观察公开给当前用户的执行事件、提示与产出，未获得 Skill 原文。
- eachlabs/skills：poster-design-generation，https://github.com/eachlabs/skills/blob/main/skills/poster-design-generation/SKILL.md ，参考用途、主体、风格、色彩的输入组织。
- agentara/skills：video-poster-design，https://github.com/agentara/skills/blob/main/skills/aigc/video-poster-design/SKILL.md ，参考直接生图及字体与场景融合。
- JimLiu/baoyu-skills：baoyu-cover-image，https://github.com/JimLiu/baoyu-skills/blob/main/skills/baoyu-cover-image/SKILL.md ，参考视觉维度与文字要求的分离。
- caorachel-lab/frontend-posters，https://github.com/caorachel-lab/frontend-posters/blob/main/SKILL.md ，参考信息层级与缩略图可读性；未采用代码排版流程。
- 本项目已授权 MiniMax 海报资料：phase4/skills/bex-mm-poster-design；参考准确文案和硬约束，不复制其正文及评分表，不推定其许可为开源。

第三方各自保留权利。本文件为维护资料，不要求每次生成读取或另写来源报告。研究日期：2026-09-12。


## 2026-09-20 功能入口整合

保留原作者和许可；专业正文移入根 SKILL.md，资料、脚本和数据移到根目录的对应子目录。百炼工具与现有任务边界直接合入执行步骤，移除运行时上游跳转和来源使用报告。修改后的文本属于适配版本，不代表上游原文。原上传包完整保存在开发交接目录 source-archives/bailian-poster-light.zip，运行时无需读取。
