# -*- coding: utf-8 -*-
"""
Temu 核价与利润核算器（全托管 2026-12-28 口径修订 + 半托管模型）

【全托管第一原则】核定供货价是「已知输入」，不是从前台零售价按固定比例倒推出来的。
流程：商家提交报价 → 平台全网比价 → 返回核定供货价 → 商家接受/拒绝；销售期动态核价。
商家利润 = 核定供货价 − 六组成本（采购/包材/入仓物流/退货损耗/处罚/资金占用/税费）。
V4.1 的「前台价 × 45% × 汇率」是第三方经验值，非官方核价公式，已废止作核价入口，
仅保留历史对照字段，禁止用于反推供货价或判定全托管盈亏。

模型出处：
1. 666whatcanisay/TEMU-ERP — profit_model.py full-cost/2.0（主口径）
   六大费用组 + 基准/保守双情景 + 二分法求保本供货价与目标底价 + 防重复计算
2. heySu/kuajing-profit-calculator — profit-calculator.html
   比价诊断（砍幅>50%命中全网比价）+ 首报策略（期望价×1.15~1.22）
3. zhuhongyin/global-ecom-skills — temu-pricing-calculator V4.1
   仅历史对照，不得作为全托管收入输入

2026 平台规则（公开口径，以后台核价单与当期协议为准）：
- 美区全托管已关闭入驻，只开放半托管(Y1海外仓/Y2跨境直发)；全托管在欧洲/亚洲/拉美照常
- 全托管 0 佣金、约 0.5% 服务费、保证金 ¥1000 起、结算约 30~45 天、按核定供货价结算
- 全托管核价 = 全网比价（站内同款最低99折 / PDD主站9折 / 1688原价取最低 / 海外同款如亚马逊约85%），
  看的是市场可比价，不是卖家的成本；报价六项成本法：采购+入仓物流(含包材)+退货损耗分摊
  +处罚分摊(首报按供货价3%)+资金占用+目标利润(引流≥10%/常规15~20%/利润款≥25%)，首报上浮15~20%
- 2026-04 取消强制跟价，价格权重 70%→30%，动态调价通知有 24h 响应期
- 半托管佣金 6%~15%（家居百货 6~8%）、保证金 ¥10000 起、结算约 7~8 天
- 半托管 SLA 达标可享约 12% GMV 尾程运费补贴

用法：
  python temu_pricing_calculator.py                      # 跑内置验证案例
  python temu_pricing_calculator.py --json '<JSON>'      # 传单个商品
  python temu_pricing_calculator.py --file input.json    # 传 JSON 文件（支持 products 数组）

必填字段：name, purchase, mode
  mode = "full"（全托管）或 "semi"（半托管）
全托管必须提供：supply_price_cny（核定供货价，人民币）或 nucleus_usd（平台核定价，美元）；
  未提供则输出「待补核定供货价」，绝不从 temu_front_usd 反推
常用选填：packaging, domestic_freight, other_variable, fx, first_quote_usd,
          target_usd, temu_front_usd(仅市场对照，非收入输入), weight_kg, site,
          refund_percent, commission, head_freight, overseas_handling, last_mile,
          shipping_subsidy, batch_units, deposit, cash_days
"""

import sys
import json
import argparse
from decimal import Decimal, ROUND_HALF_UP, ROUND_CEILING

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

D = Decimal
FX_DEFAULT = D("6.7060")       # 中行折算价 2026-12-22；V4.1 原默认 7.2
V41_SHARE = D("0.45")          # 历史经验值，已废止作核价入口，仅对照用
V41_FULFILL = D("3.50")        # V4.1 国内履约费
V41_PROFIT_FLOOR = D("5.00")   # V4.1 净利铁律

# TEMU-ERP full-cost/2.0 默认参数（预算估值，非平台官方统一费率）
P = {
    "pack_labor": D("0.35"),
    "pre_sale_loss_pct": D("2"),
    "pre_sale_recovery_pct": D("20"),
    "refund_pct": D("2"),
    "refund_subsidy_pct": D("0"),
    "refund_stock_recovery_pct": D("0"),
    "return_pct": D("3"),
    "return_freight": D("4"),
    "return_handling": D("1"),
    "return_repack": D("0.50"),
    "delay_pct": D("0.5"),
    "delay_charge": D("10"),
    "quality_pct": D("0.3"),
    "quality_charge": D("25"),
    "claim_pct": D("1"),
    "claim_charge": D("3"),
    "platform_warehouse": D("0.25"),
    "relabel_pct": D("2"),
    "relabel_charge": D("1"),
    "epr": D("0.15"),
    "platform_fee_pct": D("0.5"),
    "fx_pct": D("0"),
    "salary_monthly": D("18000"),
    "rent_monthly": D("5000"),
    "software_monthly": D("500"),
    "company_weighted_units": D("30000"),
    "sku_weight": D("1"),
    "launch_cost": D("400"),
    "lifetime_units": D("3000"),
    "deposit": D("1000"),
    "annual_finance_pct": D("8"),
    "cash_days": D("60"),
    "indirect_tax_pct": D("1"),
    "income_tax_pct": D("25"),
    "tax_addback": D("0"),
    "target_net_margin_pct": D("15"),
}


def r2(x):
    return float(D(x).quantize(D("0.01"), rounding=ROUND_HALF_UP))


def r4(x):
    return float(D(x).quantize(D("0.0001"), rounding=ROUND_HALF_UP))


def dec(x, default="0"):
    return D(str(x if x is not None else default))


def full_cost_scenario(supply_price, sku, stress=False):
    """TEMU-ERP full-cost/2.0 单情景核算；supply_price 为人民币供货价。"""
    v = dict(P)
    if stress:
        for k in ("refund_pct", "return_pct", "delay_pct", "quality_pct",
                  "claim_pct", "pre_sale_loss_pct"):
            v[k] = min(v[k] * 2, D("95"))
        v["company_weighted_units"] *= D("0.70")
        v["lifetime_units"] *= D("0.70")
        v["cash_days"] *= D("1.5")

    p = D(str(supply_price))
    purchase = sku["purchase"] * (D("1.10") if stress else 1)
    packaging = sku["packaging"] * (D("1.20") if stress else 1)
    logistics = sku["domestic_freight"] * (D("1.20") if stress else 1)
    other = sku["other_variable"] * (D("1.20") if stress else 1)
    labor = v["pack_labor"] * (D("1.20") if stress else 1)
    direct = purchase + packaging + logistics + other + labor
    cash = direct

    rows = []
    def add(group, key, label, amount, formula):
        rows.append(dict(group=group, key=key, label=label,
                         amount=r4(amount), formula=formula))
        return D(str(r4(amount)))

    # direct：录入原始成本 + 操作人工（与 TEMU-ERP sku.costs 同口径，计入 rows）
    add("direct", "purchase", "商品采购", purchase,
        "录入1688/义乌购每销售单位成本" + ("；保守+10%" if stress else ""))
    add("direct", "packaging", "包装耗材", packaging,
        "录入包材每销售单位成本" + ("；保守+20%" if stress else ""))
    add("direct", "logistics", "国内正向运费/揽收", logistics,
        "录入工厂到Temu国内仓运费" + ("；保守+20%" if stress else ""))
    add("direct", "other_variable", "入库/验货等其他变动费", other,
        "录入入库验货杂费" + ("；保守+20%" if stress else ""))
    add("direct", "pack_labor", "打包与仓库操作人工", labor,
        "每销售单位操作人工；与包材分开" + ("；保守+20%" if stress else ""))

    # risk
    refund_charge = add("risk", "refunds", "商家责任退款/货款追缴",
                        p * v["refund_pct"] / 100, "供货价 × 2%")
    add("risk", "refund_subsidy", "非商家责任补贴冲回",
        -refund_charge * v["refund_subsidy_pct"] / 100, "退款额 × 0%（无实证补贴）")
    add("risk", "refund_recovery", "退款商品可回收价值冲回",
        -purchase * v["refund_pct"] / 100 * v["refund_stock_recovery_pct"] / 100,
        "采购 × 2% × 0%（成本已计一次，不重复扣货值）")
    loss = v["pre_sale_loss_pct"] / 100
    add("risk", "stock_loss", "售前拒收/滞销核销分摊",
        loss / (1 - loss) * (purchase * (1 - v["pre_sale_recovery_pct"] / 100)
                             + packaging + logistics + other),
        "2%/(1-2%) × [采购×80% + 包材 + 国内运费 + 入库杂费]")
    add("risk", "return_services", "退回运费/分拣/重新包装",
        v["return_pct"] / 100 * (v["return_freight"] + v["return_handling"] + v["return_repack"]),
        "3% × (4 + 1 + 0.50)")
    add("risk", "delay", "备货时效扣款准备",
        v["delay_pct"] / 100 * v["delay_charge"], "0.5% × 10元/次")
    add("risk", "quality", "质量事故扣款准备",
        v["quality_pct"] / 100 * v["quality_charge"], "0.3% × 25元/次")
    add("risk", "claim", "额外售后赔付准备",
        v["claim_pct"] / 100 * v["claim_charge"], "1% × 3元/次")

    # fulfillment
    add("fulfillment", "platform_warehouse", "平台仓储综合服务",
        v["platform_warehouse"], "预算；不重复计揽收/退回/贴标")
    add("fulfillment", "relabel", "额外平台贴标服务",
        v["relabel_pct"] / 100 * v["relabel_charge"], "2% × 1元/次")
    add("fulfillment", "epr", "EPR及合规代扣预留", v["epr"], "预算，按实际账单替换")
    add("fulfillment", "platform_fee", "其他平台扣费预留",
        p * v["platform_fee_pct"] / 100, "供货价 × 0.5%（未分类部分）")
    add("fulfillment", "fx", "收款/换汇成本", p * v["fx_pct"] / 100, "人民币同币种 0")

    # allocation
    unit_fixed = ((v["salary_monthly"] + v["rent_monthly"] + v["software_monthly"])
                  / v["company_weighted_units"] * v["sku_weight"])
    for key, label, money in (
        ("salary", "运营人工分摊", v["salary_monthly"] / v["company_weighted_units"] * v["sku_weight"]),
        ("rent", "自有仓租赁水电分摊", v["rent_monthly"] / v["company_weighted_units"] * v["sku_weight"]),
        ("software", "软件管理费用分摊", v["software_monthly"] / v["company_weighted_units"] * v["sku_weight"]),
    ):
        add("allocation", key, label, money, "全店月固定费 / 全店加权结算量 × SKU权重")
    add("allocation", "launch", "打样/拍摄/检测开发摊销",
        v["launch_cost"] / v["lifetime_units"], "400 / 预计生命周期结算单位")

    # capital
    finance = (cash + sku["deposit"] / sku["batch_units"]) * (v["annual_finance_pct"] / 100) * v["cash_days"] / 365
    add("capital", "finance", "备货及保证金资金占用", finance,
        "(现金成本 + 保证金/首批件数) × 8% × 账期天数/365；保证金本金不计损失")

    # tax
    add("tax", "indirect_tax", "间接税净负担预留",
        p * v["indirect_tax_pct"] / 100, "供货价 × 1%（非法定增值税率）")
    before_cost = sum(D(str(x["amount"])) for x in rows)
    before_tax = p - before_cost
    income_tax = max(before_tax + v["tax_addback"], D("0")) * v["income_tax_pct"] / 100
    add("tax", "income_tax", "企业所得税情景", income_tax,
        "max(税前净收益, 0) × 25%（一般企业情景，非申报）")

    total = sum(D(str(x["amount"])) for x in rows)
    net = p - total
    groups = {}
    for g in ("direct", "risk", "fulfillment", "allocation", "capital", "tax"):
        groups[g] = r2(sum(D(str(x["amount"])) for x in rows if x["group"] == g))
    target = v["target_net_margin_pct"] / 100
    status = "LOSS" if net < 0 else ("MEETS_TARGET" if net >= p * target else "BELOW_TARGET")
    return {
        "supply_price": r2(p),
        "direct_group": r2(direct),
        "groups": groups,
        "total_cost": r2(total),
        "net_profit": r2(net),
        "net_margin_pct": r2(net / p * 100),
        "before_tax_profit": r2(before_tax),
        "status": status,
        "initial_cash_required": r2(cash * sku["batch_units"] + sku["deposit"] + v["launch_cost"]),
        "rows": rows,
    }


def minimum_price(sku, stress, target):
    """二分法求满足 net >= p*target 的最小供货价，向上取整到分。"""
    def passes(p):
        return D(str(full_cost_scenario(p, sku, stress)["net_profit"])) >= D(str(p)) * target
    lo, hi = D("0.01"), D("10")
    for _ in range(30):
        if passes(hi):
            break
        hi *= D("2")
    else:
        return None
    for _ in range(70):
        mid = (lo + hi) / 2
        if passes(mid):
            hi = mid
        else:
            lo = mid
    ans = hi.quantize(D("0.01"), rounding=ROUND_CEILING)
    while not passes(ans):
        ans += D("0.01")
    return r2(ans)


def calc_full(item):
    fx = dec(item.get("fx"), FX_DEFAULT)
    sku = {
        "purchase": dec(item.get("purchase")),
        "packaging": dec(item.get("packaging")),
        "domestic_freight": dec(item.get("domestic_freight")),
        "other_variable": dec(item.get("other_variable")),
        "batch_units": dec(item.get("batch_units"), 1000),
        "deposit": dec(item.get("deposit"), P["deposit"]),
    }
    front_usd = dec(item.get("temu_front_usd"))
    front_cny = front_usd * fx
    first_usd = dec(item.get("first_quote_usd"))
    first_cny = dec(item.get("first_quote_cny")) if dec(item.get("first_quote_cny")) > 0 else first_usd * fx
    nucleus_usd = dec(item.get("nucleus_usd"))
    supply_cny_input = dec(item.get("supply_price_cny"))
    target_usd = dec(item.get("target_usd"))

    # 主口径：核定供货价是已知输入，绝不由前台零售价按固定比例倒推
    if supply_cny_input > 0:
        supply_main = supply_cny_input
        supply_basis = "核定供货价(实测/后台核价单,CNY)"
    elif nucleus_usd > 0:
        supply_main = nucleus_usd * fx
        supply_basis = "平台核定价USD×汇率"
    else:
        supply_main = D("0")
        supply_basis = "待补核定供货价（禁止用前台价×45%反推）"

    out = {"name": item.get("name"), "mode": "全托管", "site": item.get("site", "欧洲/亚洲/拉美（美区已关闭全托管入驻）"),
           "fx": float(fx), "inputs": {k: float(v) for k, v in sku.items()},
           "供货收入口径": supply_basis, "核定供货价_CNY": r2(supply_main),
           "temu_front_usd": float(front_usd), "temu_front_cny": r2(front_cny),
           "前台价用途": "仅作市场对照，不作为全托管收入输入"}

    be_supply = minimum_price(sku, False, D("0"))
    be_supply_cons = minimum_price(sku, True, D("0"))
    tgt_supply = minimum_price(sku, False, P["target_net_margin_pct"] / 100)
    tgt_supply_cons = minimum_price(sku, True, P["target_net_margin_pct"] / 100)

    # L1 历史对照（已废止作核价入口，保留仅为兼容历史脚本）
    if front_usd > 0:
        v41_revenue_cny = front_usd * V41_SHARE * fx
        v41_cost = sku["purchase"] + V41_FULFILL
        v41_net = v41_revenue_cny - v41_cost
        out["L1_V41_survival"] = {
            "已废止": True,
            "禁止用途": "不得据此反推核定价或判定全托管盈亏；仅作历史经验对照",
            "回款预估_USD": r2(front_usd * V41_SHARE),
            "回款预估_CNY": r2(v41_revenue_cny),
            "总成本_CNY": r2(v41_cost),
            "净利润_CNY": r2(v41_net),
            "盈亏平衡前台价_USD": r2(v41_cost / (V41_SHARE * fx)),
        }

    # L2 完整成本模型：收入 = 核定供货价；报价底线 = 二分法求出的保本供货价
    if supply_main > 0:
        base = full_cost_scenario(supply_main, sku, stress=False)
        cons = full_cost_scenario(supply_main, sku, stress=True)
        out["L2_full_cost"] = {
            "供货收入口径": supply_basis,
            "主口径供货价_CNY": r2(supply_main),
            "基准": {k: v for k, v in base.items() if k != "rows"},
            "保守": {k: v for k, v in cons.items() if k != "rows"},
            "保本供货价_基准": be_supply,
            "保本供货价_保守": be_supply_cons,
            "目标底价15%_基准": tgt_supply,
            "目标底价15%_保守": tgt_supply_cons,
            "距保本线_基准_CNY": r2(supply_main - D(str(be_supply))),
            "距保本线_保守_CNY": r2(supply_main - D(str(be_supply_cons))),
            "基准费用明细": base["rows"],
        }
    else:
        out["L2_full_cost"] = {
            "供货收入口径": supply_basis,
            "主口径供货价_CNY": r2(D("0")),
            "status": "待补核定供货价",
            "说明": "全托管禁止由前台价×45%反推收入；请填入后台核价单/实测供货价 supply_price_cny",
            "保本供货价_基准": be_supply,
            "保本供货价_保守": be_supply_cons,
            "目标底价15%_基准": tgt_supply,
            "目标底价15%_保守": tgt_supply_cons,
            "基准费用明细": [],
        }

    # L3 核价博弈（以核定供货价为收入，核对砍幅与报价底线）
    l3 = {}
    if supply_main > 0:
        revenue = supply_main
        simple_cost = sku["purchase"] + sku["packaging"] + sku["domestic_freight"] + dec(item.get("simple_loss"))
        profit = revenue - simple_cost
        margin = profit / revenue * 100 if revenue > 0 else D("0")
        l3["核价收入_CNY"] = r2(revenue)
        l3["简易总成本_CNY"] = r2(simple_cost)
        l3["单件毛利_CNY"] = r2(profit)
        l3["毛利率_pct"] = r2(margin)
        l3["判定"] = ("亏损单" if margin < 0 else "毛利不足10%" if margin < 10 else
                    "勉强及格10-20%" if margin < 20 else "健康毛利>=20%")
        l3["完整成本净利_CNY"] = full_cost_scenario(revenue, sku, False)["net_profit"]
        l3["完整成本保守净利_CNY"] = full_cost_scenario(revenue, sku, True)["net_profit"]
        if first_cny > 0:
            gap = (first_cny - revenue) / first_cny * 100
            l3["首报砍幅_pct"] = r2(gap)
            l3["比价诊断"] = ("砍幅>50%：命中全网比价，系统在站内/1688找到远低同款" if gap > 50
                           else "15-40%属正常博弈区间")
    if target_usd > 0:
        l3["建议首报区间_USD"] = [r2(target_usd * D("1.15")), r2(target_usd * D("1.22"))]
        l3["1688高危线_USD"] = r2(sku["purchase"] * D("1.3") / fx)
    out["L3_核价博弈"] = l3
    return out


def calc_semi(item):
    """半托管（美区唯一开放模式）全链路核算，人民币口径，前台价 USD。"""
    fx = dec(item.get("fx"), FX_DEFAULT)
    p_usd = dec(item.get("temu_front_usd"))
    revenue = p_usd * fx
    commission = dec(item.get("commission"), "8")       # 家居百货 6~8%
    sub_pct = dec(item.get("shipping_subsidy"), "12")   # SLA 达标 12% GMV 尾程补贴
    refund_pct = dec(item.get("refund_pct"), "5")       # 半托管退货预留 5~10%
    purchase = dec(item.get("purchase"))
    packaging = dec(item.get("packaging"))
    head = dec(item.get("head_freight"))
    wh = dec(item.get("overseas_handling"))
    last_mile = dec(item.get("last_mile"))
    penalty = dec(item.get("penalty_reserve"), "0.02")  # 罚款准备按售价 2%

    def run(price_usd, stress=False):
        rev = price_usd * fx
        comm = rev * commission / 100
        sub = rev * sub_pct / 100 if item.get("shipping_subsidy", "12") != "0" else D("0")
        rr = refund_pct * (D("2") if stress else D("1"))
        pu = purchase * (D("1.10") if stress else D("1"))
        hd = head * (D("1.20") if stress else D("1"))
        lm = last_mile * (D("1.20") if stress else D("1"))
        refund_loss = rr / 100 * (pu + packaging + hd + lm)
        penalty_cost = rev * penalty
        fixed_cost = pu + packaging + hd + wh + lm + refund_loss + penalty_cost
        net = rev - comm - fixed_cost + sub
        return {
            "售价_USD": r2(price_usd), "售价_CNY": r2(rev),
            "类目佣金": r2(comm), "尾程补贴冲回": r2(sub),
            "采购": r2(pu), "包材": r2(packaging), "头程": r2(hd),
            "海外仓操作": r2(wh), "尾程配送": r2(lm),
            "退货货损": r2(refund_loss), "罚款准备": r2(penalty_cost),
            "净利_CNY": r2(net), "净利率_pct": r2(net / rev * 100) if rev else 0,
        }
    base = run(p_usd, False)
    cons = run(p_usd, True)
    lo, hi = D("0.1"), D("500")
    for _ in range(80):
        mid = (lo + hi) / 2
        if run(mid, False)["净利_CNY"] >= 0:
            hi = mid
        else:
            lo = mid
    be_usd = r2(hi)
    return {
        "name": item.get("name"), "mode": "半托管(Y1海外仓/Y2直发)",
        "site": item.get("site", "美国站（全托管已关闭入驻）"),
        "fx": float(fx),
        "commission_pct": float(commission), "shipping_subsidy_pct": float(sub_pct),
        "refund_pct": float(refund_pct), "保证金": "¥10000起（高风险类目上浮）",
        "结算周期": "约7-8天（合同上限90天）",
        "基准": base, "保守": cons, "保本售价_USD": be_usd,
        "定价模板_折前价": "(采购+头程+海外仓+尾程+其他费) / [(1-利润率-手续费-折损率-佣金) × 折扣率]",
    }


def judge(out):
    """汇总决策：取三层核算的交集，不靠单一口径放行。"""
    if out["mode"] == "全托管":
        l2c = out["L2_full_cost"]
        if l2c.get("status") == "待补核定供货价":
            return {"decision": "待补证据", "reasons": ["缺核定供货价，禁止以前台价×45%反推"]}
        l2 = l2c["基准"]["status"]
        l2_cons = l2c["保守"]["status"]
        reasons = []
        if l2 == "LOSS":
            reasons.append("完整成本基准亏损")
        elif l2 == "BELOW_TARGET":
            reasons.append("基准净利率低于15%目标")
        if l2_cons == "LOSS":
            reasons.append("保守情景亏损")
        return {"decision": "PASS" if reasons else ("CONDITIONAL_GO" if l2_cons == "BELOW_TARGET" else "GO"),
                "reasons": reasons}
    else:
        base = out["基准"]["净利_CNY"]
        cons = out["保守"]["净利_CNY"]
        reasons = []
        if base <= 0:
            reasons.append("半托管基准亏损")
        if cons <= 0:
            reasons.append("半托管保守情景亏损")
        return {"decision": "PASS" if reasons else "GO", "reasons": reasons}


def run_item(item):
    mode = item.get("mode", "full")
    out = calc_full(item) if mode == "full" else calc_semi(item)
    out["决策"] = judge(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", help="单个商品 JSON 字符串")
    ap.add_argument("--file", help="JSON 文件路径（支持 products 数组）")
    args = ap.parse_args()

    if args.json:
        items = [json.loads(args.json)]
    elif args.file:
        data = json.load(open(args.file, encoding="utf-8"))
        items = data.get("products", [data])
    else:
        # 内置演示参数（仅校验算法闭合，不对应任何具体商品）
        items = [
            {
                "name": "演示案例A·全托管通用参数",
                "mode": "full", "site": "全托管",
                "purchase": 11.9, "packaging": 0, "domestic_freight": 2.5,
                "other_variable": 0, "simple_loss": 0.5,
                "temu_front_usd": 6.5, "first_quote_cny": 23.5,
                "supply_price_cny": 20.5, "target_usd": 6.5,
                "batch_units": 1000, "deposit": 1000,
            },
            {
                "name": "演示案例B·全托管通用参数",
                "mode": "full", "site": "全托管(欧洲/亚洲/拉美)",
                "purchase": 3.5, "packaging": 0.8, "domestic_freight": 1.5,
                "other_variable": 0.3, "simple_loss": 0.18,
                "temu_front_usd": 2.75, "first_quote_cny": 7.2,
                "supply_price_cny": 6.0, "target_usd": 2.75,
                "batch_units": 1000, "deposit": 1000,
            },
            {
                "name": "演示案例B2·半托管直发通用参数",
                "mode": "semi", "site": "美国站",
                "purchase": 3.5, "packaging": 0.8,
                "head_freight": 18, "overseas_handling": 3, "last_mile": 28,
                "temu_front_usd": 7.99, "commission": 8, "shipping_subsidy": 12,
                "refund_pct": 5,
            },
        ]

    results = [run_item(i) for i in items]
    print(json.dumps(results if len(results) > 1 else results[0], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
