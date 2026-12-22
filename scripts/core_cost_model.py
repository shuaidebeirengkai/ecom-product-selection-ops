# -*- coding: utf-8 -*-
"""
通用电商选品成本模型（技能默认工具）
====================================
用途：给定商品参数，核算净利/净利率/保本ROAS，判断亏不亏。
核心纪律（来自实战教训）：
  1. 两段运费分开算：采购头程(1688->卖家) + 销售快递(卖家->买家)
  2. 抛货按体积重(长×宽×高÷6000)与实重取大值计费
  3. 退款后净成交口径，退货损耗/运费险/平台费/佣金都要扣
  4. 售价必须锚定真实市场成交价，不信模型拍脑袋价
  5. 达人佣金是隐性成本，必须计入

用法：
  python core_cost_model.py
  或修改 PRODUCTS 列表后重跑。也可 from core_cost_model import calc_single 直接调用。

运费规则来源：wiki.1688.com 官方物流，2026-12-21 查证。
"""
import json

# ============ 可配置参数 ============
BUBBLE_DIVISOR = 6000        # 体积重系数：长×宽×高÷6000（保守；泡货特惠可到8000）
PURCHASE_RATE_PER_M3 = 200   # 采购头程：泡货特惠浙江->广东150元/方，保守取200元/方
PURCHASE_RATE_PER_KG = 0.4   # 零担大件 0.3-0.5元/kg
SALES_FIRST_PROV = 4         # 销售快递省内首重(1kg内)
SALES_FIRST_NAT = 10         # 销售快递跨省首重(1kg内)
SALES_EXTRA_PROV = 1.5       # 省内续重元/kg
SALES_EXTRA_NAT = 4          # 跨省续重元/kg
SOFT_SERVICE = 0.006         # 平台技术服务费 0.6%（淘宝/拼多多）
RETURN_COST_COEF = 0.35      # 退货损耗系数 0.2-0.4（退货处理+双向运费+贬值+沉没）

# 商品参数：名称, 售价, 进货价, 长宽高(cm), 毛重(g), 退货率, 运费险, 达人佣金率, 包材, 认证摊销
# 售价务必锚定平台真实成交价；佣金率抖音白牌常30-50%，淘宝自然流量=0
PRODUCTS = [
    # 示例：园艺9件套（5000本钱主推，售价锚拼多多真实成交价）
    ("示例商品A（9件套）", 39.9, 13.0, 30, 20, 8, 700, 0.08, 1.0, 0.0, 1.5, 0.0),
    # 示例：手机支架（售价<20元 negative，演示红线）
    ("升降折叠手机支架", 5.10, 1.5, 10, 8, 5, 150, 0.05, 0.8, 0.0, 0.3, 0.0),
]


def volume_weight(l, w, h, divisor=BUBBLE_DIVISOR):
    """体积重(kg)：抛货按体积重与实重取大值计费。"""
    return l * w * h / divisor


def purchase_freight(l, w, h, weight_g):
    """采购头程：1688供应商->卖家，按体积/重量取大。"""
    vol_m3 = l * w * h / 1_000_000
    by_vol = vol_m3 * PURCHASE_RATE_PER_M3
    vw = volume_weight(l, w, h)
    chargeable = max(vw, weight_g / 1000)
    by_weight = chargeable * PURCHASE_RATE_PER_KG
    return max(by_vol, by_weight), vw


def sales_freight(l, w, h, weight_g, cross_province=True):
    """销售快递：卖家->买家，抛货按体积重。"""
    vw = volume_weight(l, w, h)
    chargeable = max(vw, weight_g / 1000)
    first, extra = (SALES_FIRST_NAT, SALES_EXTRA_NAT) if cross_province else (SALES_FIRST_PROV, SALES_EXTRA_PROV)
    return first if chargeable <= 1 else first + (chargeable - 1) * extra


def calc_single(name, price, purchase, l, w, h, weight_g,
                refund_rate=0.08, ship_ins=1.0, commission=0.0,
                pack=0.0, cert_amort=0.0, cross_province=True,
                target_profit=0.0):
    """
    完整单件测算。返回各成本项与净利、净利率、可承受广告费、保本ROAS。
    commission: 达人佣金率(0-1)；淘宝自然流量填0，抖音白牌常0.3-0.5
    """
    pf, vw = purchase_freight(l, w, h, weight_g)
    sf = sales_freight(l, w, h, weight_g, cross_province)
    platform = price * SOFT_SERVICE
    commission_cost = price * commission
    refund_loss = price * refund_rate * RETURN_COST_COEF
    total_cost = (purchase + pf + sf + pack + platform + ship_ins
                  + commission_cost + refund_loss + cert_amort)
    net = price - total_cost
    net_margin = net / price * 100 if price else 0

    # 投流前贡献（退款后净，未扣广告费）：用于算可承受广告费
    pre_ad_contribution = net  # 本模型已把佣金计入，广告费另算
    affordable_ad = pre_ad_contribution - target_profit
    # 保本ROAS = 退款后买家实付 / 保本广告费；保本广告费=投流前贡献(目标利润=0)
    breakeven_ad = pre_ad_contribution
    breakeven_roas = price / breakeven_ad if breakeven_ad > 0 else None

    return dict(
        name=name, price=price, purchase=purchase, volume_weight=round(vw, 3),
        purchase_freight=round(pf, 2), sales_freight=round(sf, 2),
        pack=pack, platform=round(platform, 2), ship_ins=ship_ins,
        commission=round(commission_cost, 2), refund_loss=round(refund_loss, 2),
        cert_amort=cert_amort, total_cost=round(total_cost, 2),
        net=round(net, 2), net_margin=round(net_margin, 1),
        affordable_ad=round(affordable_ad, 2),
        breakeven_roas=round(breakeven_roas, 2) if breakeven_roas else None,
        verdict="可做" if net > 0 else "不做(亏本)",
    )


def check_redlines(price, volume_weight_kg, net):
    """红线快检：售价<20元 / 抛货>1kg / 净利<=0。"""
    flags = []
    if price < 20:
        flags.append("售价<20元")
    if volume_weight_kg > 1:
        flags.append("抛货体积重>1kg")
    if net <= 0:
        flags.append("净利<=0")
    return flags


def main():
    print("=" * 120)
    print("通用电商选品成本模型：两段运费 + 抛货体积重 + 退款后净成交 + 佣金")
    print("=" * 120)
    hdr = (f"{'商品':<20}{'售价':>7}{'进货':>7}{'体积重':>8}{'采购头程':>9}{'销售快递':>9}"
           f"{'佣金':>7}{'退货损耗':>9}{'总成本':>9}{'净利':>8}{'净利率':>8}{'保本ROAS':>9}{'红线':>10}")
    print(hdr)
    print("-" * 120)
    results = []
    for p in PRODUCTS:
        (name, price, purchase, l, w, h, weight, refund, ins,
         comm, pack, cert) = p
        r = calc_single(name, price, purchase, l, w, h, weight,
                        refund_rate=refund, ship_ins=ins, commission=comm,
                        pack=pack, cert_amort=cert)
        flags = check_redlines(price, r["volume_weight"], r["net"])
        r["redlines"] = flags
        results.append(r)
        print(f"{name:<20}{price:>7.2f}{purchase:>7.2f}{r['volume_weight']:>8.2f}"
              f"{r['purchase_freight']:>9.2f}{r['sales_freight']:>9.2f}{r['commission']:>7.2f}"
              f"{r['refund_loss']:>9.2f}{r['total_cost']:>9.2f}{r['net']:>8.2f}"
              f"{r['net_margin']:>7.1f}%{str(r['breakeven_roas']):>9}{'/'.join(flags) or '-':>10}")
    print()
    print("纪律提醒：售价必须锚定真实市场成交价；净利率异常高(>50%)先怀疑售价拍高。")
    print("          达人佣金是隐性成本，抖音白牌30-50%会吃光利润。")
    print("规则来源：wiki.1688.com 官方物流。实际以1688实时报价为准。")
    json.dump(results, open("cost_model_results.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    return results


if __name__ == "__main__":
    main()
