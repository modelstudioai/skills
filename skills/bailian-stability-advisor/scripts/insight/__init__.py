# -*- coding: utf-8 -*-
"""insight 包：bailian-stability-advisor 技能的确定性执行体。

本文件只是包标记（使 insight/ 成为显式包，`from insight import ...` 在任意
cwd 下可解析），不含业务逻辑。模块职责：

  data.py         单一事实源：LINKS 白名单 / 阈值 / CAUSE_META / PARAM_RULES / 模态表
  fetch.py        两层取数编排（bl CLI 只读命令；网络类错误原样重试一次）
  normalize.py    原始/归一化键名兼容（metricName/aggMethod/points[] 等）
  classify.py     定性优先级（9 条）与 URL 类报错分流
  param_rules.py  参数级诊断（规则带 provenance 标注）
  schema.py       StabilityInsightData 组装与硬约束校验
"""
