# -*- coding: utf-8 -*-
"""
跨境多平台单位经济与定价核算 v3.6
方法论来源（2026-12-22 实读源码/文档）：
  1. dannybosie/breakeven-roas (MIT): CM1 -> CM2(=Max CPA) -> CM3, Break-even ROAS
  2. nexscope-ai/eCommerce-Skills: profit-margin-calculator-amazon/tiktok, 联动佣金/广告/退货/定价反解
  3. MakeSomeFakeNews/lemon-ecom: 订单口径 vs 结算口径、结算报告回写真实佣金配送费、
     VAT/GST 单独区分、头程单件成本、月度汇率折算本位币、汇兑差额
  4. heySu/kuajing-profit-calculator: Temu核价+TikTok费率与达人寄样ROI
  5. gitee huguan-xiapi/shopee-roas-pricing-calculator: 折后成交价反推公式
汇率：2026-12-22 中国人民银行中间价 / 中国银行折算价【已查证】
"""
import json

FX = {"AUD": 4.3511, "EUR": 7.1751, "AED": 1.8248, "USD": 6.7060, "CNY": 1.0}

# 产品基础：通用参数演示模板（实际选品时逐项替换为当前商品询盘实价与实测参数）
GOODS = {
    "采购价_CNY": 3.50,
    "国内头程_CNY": 0.50,      # 【推断】1688->集货仓
    "包装_CNY": 0.80,          # 【推断】硬卡/OPP+提醒卡
    "实重_kg": 0.050,          # 47.6~54g【已查证】
    "体积重_kg": 0.27 * 0.22 * 0.01 / 6000 * 1000,  # 27x22x1cm /6000 = 0.099kg
    "计费重_kg": 0.099,
}


def waterfall(name, price_gross, currency, vat_rate, landed_cny,
              commission, payment_fee, fixed_fee_cny, outbound_cny,
              return_rate, ad_rate=0.0, affiliate_rate=0.0,
              loss_on_return=True, note=""):
    """从含税前台价 -> 不含税净收入 -> CM1 -> CM2 -> CM3 全链路"""
    fx = FX[currency]
    p_gross_cny = price_gross * fx
    vat_cny = p_gross_cny * vat_rate / (1 + vat_rate)   # 代收上缴税局，不是收入
    p_net_cny = p_gross_cny - vat_cny                    # 不含税商品净收入（结算口径基数）

    comm_cny = p_net_cny * commission
    pay_cny = p_net_cny * payment_fee
    ret_cny = p_net_cny * return_rate                    # 退货冲减收入（结算口径）
    # 退回不二次销售时，额外损失到岸货值+ outbound（按退货率摊）
    ret_goods_cny = (landed_cny + outbound_cny + fixed_fee_cny) * return_rate if loss_on_return else 0.0
    ad_cny = p_net_cny * ad_rate
    aff_cny = p_net_cny * affiliate_rate

    cm1 = p_net_cny - landed_cny
    cm2 = cm1 - comm_cny - pay_cny - fixed_fee_cny - outbound_cny - ret_cny - ret_goods_cny
    cm3 = cm2 - ad_cny - aff_cny
    max_cpa = max(cm2, 0.0001)
    be_roas = p_net_cny / max_cpa if cm2 > 0 else None
    return {
        "方案": name,
        "前台含税价": f"{price_gross:.2f} {currency} (¥{p_gross_cny:.2f})",
        "代收GST_VAT": f"¥{vat_cny:.2f}",
        "不含税净收入": f"¥{p_net_cny:.2f}",
        "到岸成本": f"¥{landed_cny:.2f}",
        "CM1": f"¥{cm1:.2f}",
        "-平台佣金": f"¥{comm_cny:.2f} ({commission*100:.1f}%)",
        "-支付费": f"¥{pay_cny:.2f} ({payment_fee*100:.1f}%)",
        "-固定订单费": f"¥{fixed_fee_cny:.2f}",
        "-尾程配送": f"¥{outbound_cny:.2f}",
        "-退货冲减+货损": f"¥{ret_cny + ret_goods_cny:.2f}",
        "CM2_广告前贡献": f"¥{cm2:.2f}",
        "-广告": f"¥{ad_cny:.2f}",
        "-达人佣金": f"¥{aff_cny:.2f}",
        "CM3_净利": f"¥{cm3:.2f}",
        "净利率(对含税价)": f"{cm3/p_gross_cny*100:.1f}%",
        "保本ROAS": f"{be_roas:.2f}x" if be_roas else "亏损无解",
        "备注": note,
    }


def breakeven_price(currency, vat_rate, fixed_cost_cny, variable_rates, note=""):
    """反推含税前台最低挂牌价（Lemon Ecom + Shopee藏价倒推口径）"""
    denom = 1 - sum(variable_rates)
    p_net_min = fixed_cost_cny / denom
    return {
        "站点": note,
        "不含税保本净收入": f"¥{p_net_min:.2f}",
        "含税保本前台价": f"{p_net_min*(1+vat_rate)/FX[currency]:.2f} {currency} (¥{p_net_min*(1+vat_rate):.2f})",
        "扣点合计": f"{sum(variable_rates)*100:.1f}%",
    }


rows = []

# ============ 1. 澳洲 TikTok Shop ============
# 头程两档：ePacket $2.50/500g≈¥16.8【已查证ShippingCalc】vs TTSL首重500g AU$12~16≈¥52~70【已查证大数跨境】
landed_au_epacket = GOODS["采购价_CNY"] + GOODS["国内头程_CNY"] + GOODS["包装_CNY"] + 16.8
landed_au_ttsl = GOODS["采购价_CNY"] + GOODS["国内头程_CNY"] + GOODS["包装_CNY"] + 52.2  # AU$12 下限
# 佣金 8%【保守，大数跨境5-8%】+ 支付 2.9%【大数跨境】+ GST 10%【ATO】+ 退货 5%【nexscope TikTok 5-15%】
for label, price_aud, landed, out_cny in [
    ("AU-ePacket 售AU$12 (≈¥52)", 12.0, landed_au_epacket, 0.0),
    ("AU-ePacket 售AU$15 (≈¥65)", 15.0, landed_au_epacket, 0.0),
    ("AU-TTSL 售AU$15 (≈¥65)", 15.0, landed_au_ttsl, 0.0),
    ("AU-TTSL 售AU$20 (≈¥87)", 20.0, landed_au_ttsl, 0.0),
    ("AU-TTSL 售AU$25 (≈¥109)", 25.0, landed_au_ttsl, 0.0),
]:
    rows.append(waterfall(label, price_aud, "AUD", 0.10, landed,
                          commission=0.08, payment_fee=0.029, fixed_fee_cny=0.0,
                          outbound_cny=out_cny, return_rate=0.05,
                          note="GST10%结账代收按含运费总价(ATO QC52551); 佣金8%保守; 退货5%不二次销售"))

# 达人带货叠加 15% 佣金（TikTok 常态 10-30%）
rows.append(waterfall("AU-TTSL 售AU$25 + 达人15%", 25.0, "AUD", 0.10, landed_au_ttsl,
                      commission=0.08, payment_fee=0.029, fixed_fee_cny=0.0,
                      outbound_cny=0.0, return_rate=0.05, affiliate_rate=0.15,
                      note="叠加达人佣金15%后的CM3"))

rows.append(breakeven_price("AUD", 0.10, landed_au_ttsl,
                            [0.08, 0.029, 0.05, 0.05], "澳洲TikTok(TTSL首重AU$12,无达人/无广告)"))
rows.append(breakeven_price("AUD", 0.10, landed_au_epacket,
                            [0.08, 0.029, 0.05, 0.05], "澳洲TikTok(ePacket,无达人/无广告)"))

# ============ 2. 欧盟 Amazon.nl (FBA) ============
# 头程空运 $5~8/kg x 0.099kg ≈ ¥3.4~5.4，取 ¥4.5【推断】
landed_nl = GOODS["采购价_CNY"] + GOODS["国内头程_CNY"] + GOODS["包装_CNY"] + 4.5
# 佣金 Everything else 15% 最低€0.30【官方2026-01-05】，VAT 21%【官方】，月租€39/100单≈¥2.80，FBA €4.39(900g)保守【O1 2026-10】
for label, price_eur in [("NL 售€10.99 (对标#11)", 10.99), ("NL 售€15.00", 15.00),
                         ("NL 售€20.00", 20.00), ("NL 售€35.99 (对标#5)", 35.99)]:
    rows.append(waterfall(label, price_eur, "EUR", 0.21, landed_nl,
                          commission=0.15, payment_fee=0.0,
                          fixed_fee_cny=2.80 + 0.30 * FX["EUR"],  # 月租分摊 + 最低佣金补足近似
                          outbound_cny=4.39 * FX["EUR"], return_rate=0.05, ad_rate=0.10,
                          note="佣金15%EverythingElse+最低€0.30; BTW21%价内; FBA€4.39保守; 月租€39/100单; 广告10%"))

rows.append(breakeven_price("EUR", 0.21, landed_nl + 4.39 * FX["EUR"] + 2.80,
                            [0.15, 0.05, 0.10], "荷兰Amazon.nl(FBA,含广告10%,不含最低€0.30)"))

# ============ 3. 中东 Noon UAE FBN ============
# 头程中国->UAE 空运小包 ¥30/0.1kg【推断，需货代报价】
landed_ae = GOODS["采购价_CNY"] + GOODS["国内头程_CNY"] + GOODS["包装_CNY"] + 30.0
# 佣金 15%家居厨房【官方2026-09-10】+ 5%VAT加在费用上【官方】+ FBN小信封 AED7.5(>AED25)【官方】+ COD拒收损耗8%【推断】
for label, price_aed in [("Noon 售AED25", 25.0), ("Noon 售AED35", 35.0), ("Noon 售AED49", 49.0)]:
    out_aed = 7.5 if price_aed > 25 else 5.5
    # 平台费上的5% VAT单独算入固定费
    fee_vat_cny = (price_aed * 0.15 + out_aed) * 0.05 * FX["AED"]
    rows.append(waterfall(label, price_aed, "AED", 0.05, landed_ae,
                          commission=0.15, payment_fee=0.0,
                          fixed_fee_cny=out_aed * FX["AED"] + fee_vat_cny + 0.37 * FX["AED"],
                          outbound_cny=0.0, return_rate=0.08, ad_rate=0.08,
                          note="佣金15%+FBN出库AED7.5+费用VAT5%+仓储AED0.37+COD拒收8%+广告8%; 货值VAT5%价内"))

rows.append(breakeven_price("AED", 0.05, landed_ae + 7.5 * FX["AED"] + 0.37 * FX["AED"],
                            [0.15, 0.05 * 0.15 + 0.08, 0.08], "Noon UAE FBN(含广告8%与COD8%,不含费用VAT近似)"))

for r in rows:
    print(json.dumps(r, ensure_ascii=False))
