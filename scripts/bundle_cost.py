# -*- coding: utf-8 -*-
# 切割垫差异化套装成本模型 - 1000元本金 / 淘宝为主
# 进货价来自1688实抓(3.7-4.3/片)，配件为1688常见价，运费按两段模型

def calc(name, mats_cost, parts_cost, weight_kg, sale_price, refund_rate, platform_fee=0.006, shipping_ins=2.0):
    # 两段运费：采购头程(1688->手) 摊薄 + 销售快递(手->客)
    # 12x12 PVC垫单片约0.15kg，5片约0.75kg；套装加配件约0.9kg
    purchase_freight = 1.5          # 采购头程摊到单套(1688批量发货分摊)
    vol_weight = weight_kg          # 体积重(垫子薄,实重≈体积重,取大)
    sale_freight = max(4.5, 3.0 + vol_weight*4.0)  # 销售快递首重+续重
    platform = sale_price*platform_fee
    # 退货损耗: 退回运费+不可复售损耗,按售价*退款率*0.35
    refund_loss = sale_price*refund_rate*0.35
    total_cost = mats_cost + parts_cost + purchase_freight + sale_freight + platform + shipping_ins + refund_loss
    net = sale_price - total_cost
    margin = net/sale_price*100
    print(f"【{name}】")
    print(f"  售价 {sale_price:.1f} | 垫子{mats_cost:.1f} + 配件{parts_cost:.1f} + 头程{purchase_freight:.1f} + 快递{sale_freight:.1f} + 平台{platform:.2f} + 运费险{shipping_ins:.1f} + 退货损耗{refund_loss:.2f}")
    print(f"  总成本 {total_cost:.2f} | 净利 {net:.2f} 元/单 | 净利率 {margin:.1f}%")
    print()
    return net

print("="*60)
print("方案B · 差异化套装（淘宝国内为主）")
print("="*60)
# 引流款: 4片组合(3绿+1蓝) + 对照卡 + 保护膜
calc("引流款·4片组合+对照卡", mats_cost=4.0*4, parts_cost=1.2, weight_kg=0.65, sale_price=29.9, refund_rate=0.05)
# 主推款: 5片(3绿+1蓝+1紫) + 粘性管理全包(对照卡+开垫指南+清洁修复包+刮刀+保护膜) + 防弯包装
calc("主推款·5片粘性管理全包", mats_cost=4.0*5, parts_cost=4.5, weight_kg=0.9, sale_price=49.9, refund_rate=0.06)
# 高阶款: 7片(含布用粉) + 全包 + 收纳盒
calc("高阶款·7片全场景+收纳盒", mats_cost=4.0*7, parts_cost=8.0, weight_kg=1.2, sale_price=69.9, refund_rate=0.06)

print("="*60)
print("对照：不做差异化的纯低价单品（方案A反证）")
print("="*60)
# 单片散卖
calc("单片散卖·无差异化", mats_cost=4.0, parts_cost=0.2, weight_kg=0.16, sale_price=12.0, refund_rate=0.12)
# 纯多片无配件
calc("6片纯垫·无配件", mats_cost=4.0*6, parts_cost=0.5, weight_kg=0.95, sale_price=35.0, refund_rate=0.10)
