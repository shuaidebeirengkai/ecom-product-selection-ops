# -*- coding: utf-8 -*-
# 5000本钱 拼多多选品成本模型
# 真实进货价来自1688 tw镜像实抓；两段运费；合规检测一次性投入摊销
# 平台费0.6%技术服务费(退款退)；快递新店2.5-4元；退货损耗系数

def calc(name, purchase, purchase_freight, sale_freight, pack,
         sale_price, refund_rate, ship_ins, promo, cert_amort=0, target_profit=0):
    platform = sale_price*0.006
    refund_loss = sale_price*refund_rate*0.35
    total = purchase+purchase_freight+sale_freight+pack+platform+ship_ins+promo+refund_loss+cert_amort
    net = sale_price-total
    margin = net/sale_price*100
    print('【%s】' % name)
    print('  售价%.1f | 进货%.1f+头程%.1f+快递%.1f+包装%.1f+平台%.2f+运费险%.1f+推广%.1f+退货损耗%.2f+检测摊销%.1f' % (
        sale_price,purchase,purchase_freight,sale_freight,pack,platform,ship_ins,promo,refund_loss,cert_amort))
    print('  总成本%.2f | 净利%.2f元/单 | 净利率%.1f%%' % (total,net,margin))
    print()
    return net

print('='*66)
print('方案一：空气炸锅专用烘焙小套装（差异化切口，防比价）')
print('='*66)
# 进货：6寸活底模+小刮刀+油纸+量勺 1688约8-11元，取10；合规检测摊销
# GB4806检测报告约1200元，按首批测款+放量共1500单摊销=0.8元/单
for price in [29.9, 39.9, 49.9]:
    calc('空气炸锅专用套装 @%.1f' % price,
         purchase=10.0, purchase_freight=0.8, sale_freight=3.2, pack=1.2,
         sale_price=price, refund_rate=0.05, ship_ins=1.0, promo=0, cert_amort=0.8)

print('='*66)
print('方案二：新手零失败烘焙礼盒（配方卡+教程，礼盒化）')
print('='*66)
for price in [49.9, 59.9, 69.9]:
    calc('新手零失败礼盒 @%.1f' % price,
         purchase=15.0, purchase_freight=1.0, sale_freight=3.5, pack=2.0,
         sale_price=price, refund_rate=0.06, ship_ins=1.0, promo=0, cert_amort=0.8)

print('='*66)
print('对照：通货烘焙套装（无差异化，被比价）')
print('='*66)
calc('通货10件套 @19.9（跟卖价）',
     purchase=7.0, purchase_freight=0.8, sale_freight=3.0, pack=0.5,
     sale_price=19.9, refund_rate=0.08, ship_ins=1.0, promo=0, cert_amort=0)

print('='*66)
print('敏感性：差异化款一旦投流（投产比1.5-2，推广费按GMV 10-20%）')
print('='*66)
for promo in [4.0, 8.0]:
    calc('空气炸锅套装@49.9 推广%.1f' % promo,
         purchase=10.0, purchase_freight=0.8, sale_freight=3.2, pack=1.2,
         sale_price=49.9, refund_rate=0.05, ship_ins=1.0, promo=promo, cert_amort=0.8)
