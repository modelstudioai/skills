# 预演 MTU 预付实例操作

购买、续费、扩缩容和退订前，先用 `bl finetune mtu instances --help` 核实本机支持对应操作。以下命令只生成本地请求草稿。预演完成后交付原站点、工作空间、拟变更内容和仍待核实的费用；实际订购或变更需要单独授权。

先将 `action` 设为本次的 `purchase`、`renew`、`scale` 或 `unsubscribe`，用实际执行的 CLI 查该子命令。返回 `true` 后只运行对应示例；旧版缺少入口时交付所需版本，停在这里。

```bash
bl --introspect | jq -e --arg action "${action:?}" '.commands | any(.path==["finetune","mtu","instances",$action])'
```

购买前按[当前模型、计费方式和规格](commands.md#查规格预付实例和报价)核对预付规格、容量步长和库存。已有实例先用同页的详情查询核实其归属，将原实例 ID 设为 `instance_id`。空间、实例或当前容量有歧义时先查清。下列 `--config` 沿用已核 profile；预演回显不含工作空间，归属依据来自前一步的回执。

## 购买

`capacity` 是拟购的总单元数；`duration` 是计费周期数，两者均为正整数。明确用 `week` 或 `month` 填 `billing_cycle`。示例省略自动续订；仅当用户明确选择自动续订时，在同一预演命令加 `--auto-renewal`。

```bash
bl finetune mtu instances purchase --config "${profile:?}" --spec-code "${mtu_spec:?}" \
  --capacity "${capacity:?}" --duration "${duration:?}" --billing-cycle "${billing_cycle:?}" --dry-run --output json
```

核对 `action` 和 `request` 中的 `spec_code`、`capacity`、`duration`、`billing_cycle`。选择自动续订时还应有 `auto_renewal: true`。金额与币种另查本站预付报价；后付 MTU 小时价仅适用于后付方案。

## 续费

```bash
bl finetune mtu instances renew --config "${profile:?}" --instance-id "${instance_id:?}" \
  --duration "${duration:?}" --billing-cycle "${billing_cycle:?}" --dry-run --output json
```

核对回显的 `instance_id`、增加的周期数和周期单位，交付原到期时间和续费计划。新的实际到期时间、结算金额仍待平台确认。

## 扩容或缩容

```bash
bl finetune mtu instances scale --config "${profile:?}" --instance-id "${instance_id:?}" \
  --target-capacity "${target_capacity:?}" --dry-run --output json
```

`request.target_capacity` 是变更后的**总容量**。例如原有 8 个单元，加 4 个填 12，减 2 个填 6。连同原 `instance_id`、当前容量和占用量核对；缩容目标低于占用量时交付冲突。实际扩容会按新增容量计费，预演不会计算差价。

## 退订

```bash
bl finetune mtu instances unsubscribe --config "${profile:?}" --instance-id "${instance_id:?}" --dry-run --output json
```

回显只有 `action` 和原 `instance_id`。实际退订不可撤销，运行中的训练会阻止退订。交付时列出已知的占用作业和退款待核项。以上四项预演都没有订单 ID 或支付结果。
