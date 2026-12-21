# -*- coding: utf-8 -*-
# 拼多多选品成本模型 - 1000元本金 / 白牌新店 / 1688代发 or 小批量自发货
# 拼多多成本结构（已查证2026）：0佣金 + 0.6%技术服务费 + 退款退服务费
# 快递：新店2.5-4元/单（走量1.5元拿不到），取3.5保守
# 运费险：0.3-6元/单，厨房低退货类取1.0
# 退货损耗 = 售价 × 退货率 × 0.35（厨房工具退货率约5%）
# 推广：新店靠自然流量+新品活动，先按1元/单保守（不投付费或极少投）

def calc(name, purchase, purchase_freight, sale_freight, pack, sale_price,
         refund_rate, ship_ins, promo, fee=0.006):
    platform = sale_price * fee
    refund_loss = sale_price * refund_rate * 0.35
    total = purchase + purchase_freight + sale_freight + pack + platform + ship_ins + refund_loss + promo
    net = sale_price - total
    margin = net / sale_price * 100
    print("【%s】" % name)
    print("  售价 %.1f | 进货%.1f + 头程%.1f + 快递%.1f + 包装%.1f + 平台%.2f + 运费险%.1f + 退货损耗%.2f + 推广%.1f" %
          (sale_price, purchase, purchase_freight, sale_freight, pack, platform, ship_ins, refund_loss, promo))
    print("  总成本 %.2f | 净利 %.2f元/单 | 净利率 %.1f%%" % (total, net, margin))
    print()
    return net

print("="*68)
print("方案：不锈钢量勺8件套（木柄设计款）+ 差异化配件 = 主推品")
print("="*68)
# 主推：纯量勺8件套(6勺+量尺, 义乌购12.96元【已查证】) + 收纳环(1) + 配方卡(0.3) = 14.3
# 注：木柄"量杯+量勺8件套"批发33元太贵，弃用；用纯量勺8件套避开比价
# 一款一价，看不同售价档的净利
for price in [19.9, 24.9, 29.9, 34.9]:
    calc("量勺8件套·纯量勺款 @%.1f" % price,
         purchase=14.3, purchase_freight=0.8, sale_freight=3.5, pack=0.5,
         sale_price=price, refund_rate=0.05, ship_ins=1.0, promo=1.0)

print("="*68)
print("对照：通货款（拼多多5.99元4支，我们若跟卖）")
print("="*68)
# 通货4支进货约2元，卖5.99
calc("通货4支勺·跟卖 @5.99", purchase=2.0, purchase_freight=0.3, sale_freight=3.5,
     pack=0.3, sale_price=5.99, refund_rate=0.05, ship_ins=0.8, promo=0.0)

print("="*68)
print("备选1：数据线收纳盒（木制/轻奢款，抛货风险测试）")
print("="*68)
# 木制收纳盒进货18，体积重约0.6kg(30x20x12/6000=0.72)，快递加钱
calc("数据线收纳盒·木制 @39.9", purchase=18.0, purchase_freight=1.5, sale_freight=5.5,
     pack=0.8, sale_price=39.9, refund_rate=0.06, ship_ins=1.2, promo=1.0)

print("="*68)
print("备选2：手动打蛋器2只装（避开多功能/半自动专利雷）")
print("="*68)
calc("打蛋器2只·普通款 @19.9", purchase=10.0, purchase_freight=0.5, sale_freight=3.0,
     pack=0.4, sale_price=19.9, refund_rate=0.05, ship_ins=1.0, promo=1.0)
