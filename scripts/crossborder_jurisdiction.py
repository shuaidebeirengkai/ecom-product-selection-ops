# -*- coding: utf-8 -*-
"""
跨境分法域摸排模板（按法域独立判定，不预置具体商品数据）
口径：2026-12-22 公开检索；专利按法域独立判定，禁止美区专利否决全部站点。
已查证=公开页面/专利库原文；推断=头程/佣金/退货率等需按实际物流与平台费率核实。
"""

# 分站点法域矩阵
SITES = []  # 运行前按当前商品逐站点填入：站点/在售实据/价格带/IP检索库与检索式/三态结论/改口条件
# 硬纪律：专利按法域独立判定，禁止用单一法域专利否决全部跨境站点；「未见预警」≠ FTO 通过。

print("=" * 118)
print("一、跨境分法域摸排（2026-12-22，各站点口径独立，不可混加）")
print("=" * 118)
for name, demand, price, ip, verdict, note in SITES:
    print(f"[{name}] {verdict}")
    print(f"  需求: {demand}")
    print(f"  价格: {price}")
    print(f"  法域IP: {ip}")
    print(f"  备注: {note}")

# ---------- 澳洲盈亏平衡售价反推 ----------
# 单位：人民币元；头程/佣金/退货率/支付费均【推断，需核实】
PURCHASE = 3.50        # 义乌购四件套【已查证】
FREIGHT_FIRST = 15.00  # 国际小包头程(55g)【推断】
PACK = 1.00            # 包装【推断】
COMMISSION = 0.08      # TikTok Shop AU佣金【推断】
REFUND = 0.05          # 退货率【推断】
PAYMENT = 0.02         # 支付手续费【推断】

def au_net(price_rmb, refund_rate=REFUND, freight=FREIGHT_FIRST):
    commission = price_rmb * COMMISSION
    refund_loss = price_rmb * refund_rate * 0.35
    payment = price_rmb * PAYMENT
    total = PURCHASE + freight + PACK + commission + refund_loss + payment
    return price_rmb - total, total

# 二分求盈亏平衡售价
lo, hi = 1.0, 200.0
for _ in range(80):
    mid = (lo + hi) / 2
    if au_net(mid)[0] < 0:
        lo = mid
    else:
        hi = mid
breakeven = hi
net15, _ = au_net(15)
net35, total35 = au_net(35)
net45, total45 = au_net(45)
net60, total60 = au_net(60)

print("\n" + "=" * 118)
print("二、澳洲站盈亏平衡售价反推（人民币口径，进货3.50【已查证】，其余【推断】）")
print("=" * 118)
print(f"  成本结构：进货{PURCHASE:.2f} + 头程{FREIGHT_FIRST:.2f} + 包装{PACK:.2f} + 佣金8% + 退货损耗5%×0.35 + 支付2%")
print(f"  {'盈亏平衡售价':<18} ¥{breakeven:.2f}  (约 AU${breakeven/4.7:.2f}，按1 AUD≈4.7 CNY【推断】)")
for p in (15, 35, 45, 60):
    n, t = au_net(p)
    print(f"  售价¥{p:<5} 总成本¥{t:<6.2f} 净利¥{n:<6.2f} 净利率{n/p*100:>5.1f}%")
print("  注：TikTok Shop AU 4件套页面未公开单价，故不编实际零售价；")
print("      同站本地PETG耐热款AU$68.81(≈¥323)证明价格天花板高，需实测白牌4件套成交价后定档。")
