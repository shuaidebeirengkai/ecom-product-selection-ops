# -*- coding: utf-8 -*-
"""通用：给定商品 + 本金 + 平台 + 目标月利润 -> 一个月能赚多少钱 / 差多少达标 / 百分比分解

口径纪律（沿用手册 v3.1~v3.7）：
  1. 先算单套贡献（不是单套毛利），两段运费分开：采购头程 vs 销售快递
  2. 月成交受「备货上限」与「广告预算上限」双重约束，取小；不凭空编绝对销量
  3. 不预设自然流量（无证据不加，属保守口径）
  4. 所有百分比分列：贡献率/净利率/广告占比/本金ROI/达标率/缺口%/需增长倍数
  5. 反推达标所需：净单数、点击量、转化率、广告预算、追加本金
  6. 已查证与推断严格标注

用法：改 SKU / PLAN 字典后运行，或 import 调用 monthly_report()
"""
import math
import json
from decimal import Decimal

# ============ 平台参数表【推断，需按实际后台核实】 ============
PLATFORMS = {
    "PDD": {
        "platform_rate": 0.006,   # 平台技术服务费
        "ship_ins": 1.00,         # 运费险/单
        "software": 0.24,         # 软件/打单摊销
        "sale_freight": 2.00,     # 销售快递（轻小件）
        "refund_rate": 0.06,      # 退货率
        "refund_loss_k": 0.35,    # 退货损耗系数 = 售价×退货率×0.35
        "cpc": 0.30,              # 搜索点击单价
        "cvr": {"保守": 0.015, "基准": 0.030, "乐观": 0.050},
        "stock_ratio": 0.55,      # 本金分配：备货
        "ad_ratio": 0.25,         # 本金分配：广告
        "cash_ratio": 0.20,       # 本金分配：周转/退款准备金
        "monthly_fixed": 0.0,     # 月固定费
    },
    "淘宝": {
        "platform_rate": 0.006,
        "ship_ins": 1.00,
        "software": 0.24,
        "sale_freight": 2.50,
        "refund_rate": 0.05,
        "refund_loss_k": 0.35,
        "cpc": 0.40,
        "cvr": {"保守": 0.020, "基准": 0.040, "乐观": 0.060},
        "stock_ratio": 0.55,
        "ad_ratio": 0.25,
        "cash_ratio": 0.20,
        "monthly_fixed": 0.0,
    },
    "抖音": {
        "platform_rate": 0.006,
        "ship_ins": 1.00,
        "software": 0.24,
        "sale_freight": 2.50,
        "refund_rate": 0.08,
        "refund_loss_k": 0.35,
        "cpc": 0.45,
        "cvr": {"保守": 0.015, "基准": 0.030, "乐观": 0.050},
        "stock_ratio": 0.45,
        "ad_ratio": 0.35,
        "cash_ratio": 0.20,
        "monthly_fixed": 0.0,
        "commission_rate": 0.20,   # 达人佣金（若走带货）
    },
}

# ============ 示范商品（已查证项标来源，推断项标【推断】） ============
PLAN = {
    "name": "示例商品（通用参数演示，须替换为当前商品）",
    "platform": "PDD",
    "sale_price": 20.90,        # 走量价（v3.2 总利润最大点，守20元红线）
    "purchase": 3.50,           # 示例参数，须替换为询盘实价
    "purchase_freight": 0.50,   # 【推断】头程摊销 250套/箱15kg
    "pack": 0.50,               # 【推断】OPP+气泡+提醒卡
    "budget": 1000.0,           # 用户本金
    "target_month_profit": 1000.0,  # 用户目标月净利（示范值，可替换）
    "rounds": 1,                # 月内资金周转次数上限（保守取1=不假设快速回款再投）
}


def r2(x):
    return round(float(x) + 1e-9, 2)


def unit_contribution(p):
    """单套贡献 = 售价 - 全部变动成本（含退货损耗），不扣广告"""
    pf = PLATFORMS[p["platform"]]
    price = p["sale_price"]
    fee = price * pf["platform_rate"]
    comm = price * pf.get("commission_rate", 0.0)
    refund_loss = price * pf["refund_rate"] * pf["refund_loss_k"]
    items = {
        "售价": price,
        "进货": p["purchase"],
        "头程": p["purchase_freight"],
        "销售快递": pf["sale_freight"],
        "包材": p["pack"],
        "平台费": fee,
        "达人佣金": comm,
        "运费险": pf["ship_ins"],
        "退货损耗": refund_loss,
        "软件摊销": pf["software"],
    }
    cost = sum(v for k, v in items.items() if k != "售价")
    contrib = price - cost
    landed = p["purchase"] + p["purchase_freight"] + p["pack"]  # 压货占用现金/套
    return {
        "items": {k: r2(v) for k, v in items.items()},
        "变动成本": r2(cost),
        "单套贡献": r2(contrib),
        "贡献率%": r2(contrib / price * 100),
        "到手占用现金_每套": r2(landed),
    }


def monthly_report(p, target=None):
    pf = PLATFORMS[p["platform"]]
    uc = unit_contribution(p)
    contrib = uc["单套贡献"]
    landed = uc["到手占用现金_每套"]
    budget = p["budget"]
    target = target if target is not None else p["target_month_profit"]
    cpc = pf["cpc"]

    # 本金分配
    stock_cash = budget * pf["stock_ratio"]
    ad_cash = budget * pf["ad_ratio"]
    cash_reserve = budget * pf["cash_ratio"]
    max_stock_units = int(stock_cash // landed)
    # 广告保本 CVR：单均广告 = CPC/CVR <= 单套贡献
    be_cvr = cpc / contrib if contrib > 0 else float("inf")

    scenarios = {}
    for tier, cvr in pf["cvr"].items():
        ad_per_order = cpc / cvr
        net_per_order = contrib - ad_per_order  # 扣广告后的单净贡献
        ad_cap_orders = ad_cash / ad_per_order if ad_per_order > 0 else 0
        # 双重约束取小，再受周转次数限制
        order_cap = min(max_stock_units * p["rounds"], ad_cap_orders)
        orders = int(order_cap)
        ad_spend = orders * ad_per_order
        gross_contrib = orders * contrib
        net_profit = gross_contrib - ad_spend - pf["monthly_fixed"]
        revenue = orders * p["sale_price"]
        margin = net_profit / revenue * 100 if revenue else 0.0
        roi = net_profit / budget * 100
        attainment = net_profit / target * 100 if target else 0.0
        gap = target - net_profit
        gap_pct = gap / target * 100 if target else 0.0
        mult = target / net_profit if net_profit > 0 else None
        # 达标反推（在同 CVR 下）
        if net_per_order > 0:
            need_orders = math.ceil((target + pf["monthly_fixed"]) / net_per_order)
            need_clicks = math.ceil(need_orders / cvr)
            need_ad = need_orders * ad_per_order
            need_stock_units = need_orders
            need_stock_cash = need_stock_units * landed
            # 达标所需本金必须同时满足备货与广告两项约束，取大值（不能只按备货占比反推，否则严重低估）
            need_total_budget = max(need_stock_cash / pf["stock_ratio"],
                                    need_ad / pf["ad_ratio"])
            add_budget = max(0.0, need_total_budget - budget)
        else:
            need_orders = need_clicks = need_ad = need_stock_cash = need_total_budget = add_budget = None
        scenarios[tier] = {
            "CVR%": r2(cvr * 100),
            "单均广告": r2(ad_per_order),
            "扣广告后单净贡献": r2(net_per_order),
            "广告占比TACOS%": r2(ad_per_order / p["sale_price"] * 100),
            "月成交单量": orders,
            "月成交额": r2(revenue),
            "月广告费": r2(ad_spend),
            "月净利": r2(net_profit),
            "净利率%": r2(margin),
            "本金ROI%": r2(roi),
            "每100元本金月产出": r2(net_profit / budget * 100),
            "目标月利润": r2(target),
            "达标率%": r2(attainment),
            "缺口金额": r2(gap),
            "距目标还差%": r2(gap_pct),
            "需增长倍数": r2(mult) if mult else None,
            "达标所需单量": need_orders,
            "达标所需点击": need_clicks,
            "达标所需广告预算": r2(need_ad) if need_ad is not None else None,
            "达标所需备货货款": r2(need_stock_cash) if need_stock_cash is not None else None,
            "达标所需本金_同比例": r2(need_total_budget) if need_total_budget is not None else None,
            "需追加本金": r2(add_budget) if add_budget is not None else None,
            "约束": "广告先耗尽" if ad_cap_orders <= max_stock_units * p["rounds"] else "备货先耗尽",
        }

    # 本金锁死时，达到目标所需 CVR（先按广告约束解析求解，再校验备货上限）
    cpc_need = pf["cpc"] / contrib * (1 + target / ad_cash) if contrib > 0 else float("inf")
    orders_at_cvr = ad_cash * cpc_need / pf["cpc"]
    if orders_at_cvr > max_stock_units * p["rounds"]:
        cpc_need = None  # 备货先耗尽，单靠提 CVR 无法达标
    cvr_lift_pct = (cpc_need / pf["cvr"]["基准"] - 1) * 100 if cpc_need else None
    max_realistic = scenarios["乐观"]["月净利"]
    feasibility = ("本金不足：达标需CVR远超乐观档，须加本金" if (cpc_need is None or cpc_need > pf["cvr"]["乐观"] * 1.5)
                   else ("需把转化做到乐观档以上" if cpc_need > pf["cvr"]["乐观"] else "本金内可达，重点做转化"))

    return {
        "商品": p["name"],
        "平台": p["platform"],
        "售价": p["sale_price"],
        "本金": r2(budget),
        "目标月利润": r2(target),
        "单套贡献": uc,
        "本金分配": {
            "备货预算": r2(stock_cash), "备货占比%": r2(pf["stock_ratio"] * 100),
            "广告预算": r2(ad_cash), "广告占比%": r2(pf["ad_ratio"] * 100),
            "周转准备金": r2(cash_reserve), "周转占比%": r2(pf["cash_ratio"] * 100),
            "最大可压货套数": max_stock_units,
        },
        "平台参数_推断": {
            "CPC": cpc, "退货率%": r2(pf["refund_rate"] * 100),
            "广告保本CVR%": r2(be_cvr * 100),
            "月固定费": pf["monthly_fixed"],
        },
        "本金锁死达标反推": {
            "所需CVR%": r2(cpc_need * 100) if cpc_need else None,
            "相对基准CVR需提升%": r2(cvr_lift_pct) if cvr_lift_pct is not None else None,
            "乐观档最高月净利": r2(max_realistic),
            "乐观档达标率%": r2(max_realistic / target * 100) if target else None,
            "判定": feasibility,
        },
        "三档情景": scenarios,
    }


def dual_track_report(p, target=None):
    """固定交付：保底预期值 / 乐观预期值 两组 + 可行性判定

    保底轨 = 最坏压测成本(退货率×1.5、快递+2、促销2、CPC×1.2) + 底线转化(保守CVR)
    乐观轨 = 基准成本 + 优化到位转化(乐观CVR)
    两轨均受「备货上限」与「广告预算」双约束，均未计自然流量。
    """
    pf = PLATFORMS[p["platform"]]
    budget = p["budget"]
    target = target if target is not None else p["target_month_profit"]
    stock_cash, ad_cash = budget * pf["stock_ratio"], budget * pf["ad_ratio"]
    cpc = pf["cpc"]
    landed = p["purchase"] + p["purchase_freight"] + p["pack"]
    max_stock = int(stock_cash // landed)

    def track(mode):
        if mode == "保底":
            price = p["sale_price"]
            cvr = pf["cvr"]["保守"]
            c = cpc * 1.20
            refund_r = min(pf["refund_rate"] * 1.5, 0.15)
            sf = pf["sale_freight"] + 2.00
            promo = 2.00
        else:
            price = p["sale_price"]
            cvr = pf["cvr"]["乐观"]
            c = cpc
            refund_r = pf["refund_rate"]
            sf = pf["sale_freight"]
            promo = 0.0
        cost = (p["purchase"] + p["purchase_freight"] + sf + p["pack"] +
                price * pf["platform_rate"] + price * pf.get("commission_rate", 0.0) +
                pf["ship_ins"] + price * refund_r * pf["refund_loss_k"] + pf["software"] + promo)
        contrib = price - cost
        ad_per = c / cvr
        be_cvr = c / contrib if contrib > 0 else float("inf")
        orders = int(min(max_stock * p["rounds"], ad_cash / ad_per))
        ad_spend = orders * ad_per
        revenue = orders * price
        net = orders * contrib - ad_spend - pf["monthly_fixed"]
        return {
            "CVR%": r2(cvr * 100), "CPC": r2(c), "退货率%": r2(refund_r * 100),
            "单套贡献": r2(contrib), "贡献率%": r2(contrib / price * 100),
            "广告保本CVR%": r2(be_cvr * 100), "单均广告": r2(ad_per),
            "扣广告后单净贡献": r2(contrib - ad_per),
            "月成交单量": orders, "月成交额": r2(revenue), "月广告费": r2(ad_spend),
            "月净利": r2(net),
            "净利率%": r2(net / revenue * 100) if revenue else 0.0,
            "广告占比TACOS%": r2(ad_spend / revenue * 100) if revenue else 0.0,
            "本金ROI%": r2(net / budget * 100),
            "每100元本金月产出": r2(net / budget * 100),
            "达标率%": r2(net / target * 100) if target else 0.0,
            "缺口金额": r2(target - net),
            "距目标还差%": r2((target - net) / target * 100) if target else 0.0,
            "需增长倍数": r2(target / net) if net > 0 else None,
        }

    floor, opt = track("保底"), track("乐观")
    # 可行性判定（口径设定，非平台规则）
    if floor["月净利"] >= 0 and opt["达标率%"] >= 100:
        verdict, code = "可行：保底不亏且乐观能达标", "GO"
    elif floor["月净利"] >= 0:
        verdict, code = "商品能做，但该本金达不到目标，需加本金或提转化", "CONDITIONAL"
    elif opt["达标率%"] >= 100:
        verdict, code = "只可小额测款：保底会亏，达标全靠优化到位", "TEST_ONLY"
    else:
        verdict, code = "不可行：保底亏损且乐观也达不到目标", "PASS"
    return {
        "商品": p["name"], "平台": p["platform"], "售价": p["sale_price"],
        "本金": r2(budget), "目标月利润": r2(target),
        "本金分配": {"备货": r2(stock_cash), "广告": r2(ad_cash),
                  "周转": r2(budget - stock_cash - ad_cash), "最大压货套数": max_stock},
        "保底预期值": floor,
        "乐观预期值": opt,
        "两轨差额": {
            "月净利差": r2(opt["月净利"] - floor["月净利"]),
            "单量差": opt["月成交单量"] - floor["月成交单量"],
            "ROI差_百分点": r2(opt["本金ROI%"] - floor["本金ROI%"]),
        },
        "可行性判定": code + " · " + verdict,
    }


if __name__ == "__main__":
    print("=== 固定交付：保底 / 乐观 双轨 ===")
    print(json.dumps(dual_track_report(PLAN), ensure_ascii=False, indent=2))
    print("=== 三档参考 ===")
    print(json.dumps(monthly_report(PLAN), ensure_ascii=False, indent=2))
