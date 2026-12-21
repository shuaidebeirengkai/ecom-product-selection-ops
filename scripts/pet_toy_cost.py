# -*- coding: utf-8 -*-
# 拼多多成本模型 - 5000本钱 - 宠物漏食球/美甲套装
# 参数：0佣金+0.6%技术服务费(退款退)、新店快递2.5-4元、仅退款损耗、合规检测摊销

def calc(name, purchase, purchase_freight, sale_freight, pack, sale_price,
         refund_rate, ship_ins=1.0, promo=0, cert_amort=0):
    platform = sale_price*0.006
    refund_loss = sale_price*refund_rate*0.35
    total = purchase+purchase_freight+sale_freight+pack+platform+ship_ins+refund_loss+promo+cert_amort
    net = sale_price-total
    print(f"{name:34s} 售价{sale_price:5.1f} 总cost{total:6.2f} 净利{net:6.2f} ({net/sale_price*100:5.1f}%)")
    return net

print("="*78)
print("A. 宠物漏食球多难度套装（主推候选）")
print("   组货：镂空球4.9 + 棉绳漏食4.0 + 不倒翁5.0 + 嗅闻球18(高阶) 混合")
print("="*78)
# 引流款：2个通用球组合
for p in [19.9, 24.9, 29.9]:
    calc("引流·2球组合(进8.9)", 8.9, 0.8, 3.5, 0.8, p, 0.06, cert_amort=0.5)
# 主推款：3难度组合(易/中/难) 进货约 4.9+5.6+6.9=17.4
for p in [29.9, 34.9, 39.9]:
    calc("主推·3难度训练套装(进17.4)", 17.4, 1.0, 3.8, 1.5, p, 0.06, cert_amort=0.8)
# 高阶：4件含嗅闻球
for p in [39.9, 44.9, 49.9]:
    calc("高阶·4件含嗅闻(进30)", 30.0, 1.0, 4.0, 2.0, p, 0.06, cert_amort=1.0)

print()
print("="*78)
print("B. 对照：美甲16件套（备选）")
print("="*78)
for p in [19.9, 24.9, 29.9]:
    calc("美甲16件套(进11.8)", 11.8, 0.6, 3.0, 0.8, p, 0.05)

print()
print("="*78)
print("C. 反证：通货单球跟卖（拼多多比价绞肉机）")
print("="*78)
calc("通货单球散卖(进4.9卖9.9)", 4.9, 0.5, 3.0, 0.3, 9.9, 0.08)
