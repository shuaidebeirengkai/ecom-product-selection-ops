# -*- coding: utf-8 -*-
"""
淘宝选品严谨成本模型 v2
修正 v1 的两个错误：
  错误1：漏算【采购头程运费】（1688供应商 -> 卖家），把进货价当成了到手成本
  错误2：销售快递费按固定值估，没考虑收纳箱是【抛货】，要按体积重计费
运费规则来源：1688官方物流 wiki.1688.com，2026-12-21 查证
"""
import json

# ============ 运费规则（查证来源见文末）============
BUBBLE_DIVISOR = 6000        # 体积重系数：长×宽×高÷6000（行业通用，保守取6000；泡货特惠可到8000）
PURCHASE_RATE_PER_M3 = 200   # 采购头程：泡货特惠浙江→广东150元/方，保守取200元/方
PURCHASE_RATE_PER_KG = 0.4   # 零担大件货运 0.3-0.5元/kg，取0.4
SALES_FIRST_PROV = 4         # 销售快递省内首重(1kg内)
SALES_FIRST_NAT = 10         # 销售快递跨省首重(1kg内)
SALES_EXTRA_PROV = 1.5       # 省内续重元/kg
SALES_EXTRA_NAT = 4          # 跨省续重元/kg
INSURANCE = 1.0              # 运费险（大件偏高）
SOFT_SERVICE = 0.006         # 软件服务费 0.6%
RETURN_RATE = 0.08           # 退货率（家居5-15%，取8%）

def volume_weight(l, w, h):
    """体积重(kg)：抛货按体积重与实重取大值计费"""
    return l * w * h / BUBBLE_DIVISOR

def purchase_freight(l, w, h, weight_g):
    """采购头程：1688 Supplier -> 卖家。批量走泡货特惠/零担，按体积和重量取大"""
    vol_m3 = l * w * h / 1_000_000          # cm3 -> m3
    by_vol = vol_m3 * PURCHASE_RATE_PER_M3
    vw = volume_weight(l, w, h)
    chargeable = max(vw, weight_g / 1000)
    by_weight = chargeable * PURCHASE_RATE_PER_KG
    return max(by_vol, by_weight), vw

def sales_freight(l, w, h, weight_g, cross_province=True):
    """销售快递：卖家 -> 买家。单个发，抛货按体积重"""
    vw = volume_weight(l, w, h)
    chargeable = max(vw, weight_g / 1000)
    if cross_province:
        first, extra = SALES_FIRST_NAT, SALES_EXTRA_NAT
    else:
        first, extra = SALES_FIRST_PROV, SALES_EXTRA_PROV
    if chargeable <= 1:
        return first
    return first + (chargeable - 1) * extra

# 商品：名称, 售价, 进货价(1688标价), 长宽高(cm), 毛重(g)
products = [
    ("升降折叠手机支架", 5.10, 1.5,  10, 8,  5,  150),
    ("桌面塑料收纳盒",   10.9, 4.0,  20,15, 10,  300),
    ("小黄鸭儿童收纳箱", 28.0, 10.0, 30,22, 18,  600),
    ("家用矮款收纳箱",   30.0, 11.0, 35,25, 20,  800),
    ("塑料周转箱大号",   24.0, 8.0,  40,30, 25, 1200),
    ("欧标EU周转箱",     42.0, 15.0, 60,40, 30, 2500),
]

print("=" * 108)
print("严谨成本模型 v2：补上【采购头程】+ 抛货按【体积重】算销售快递")
print("=" * 108)
hdr = f"{'商品':<18}{'售价':>6}{'进货':>6}{'体积重kg':>9}{'采购头程':>9}{'销售快递跨省':>13}{'总成本跨省':>11}{'净利跨省':>10}{'净利省内':>10}"
print(hdr)
print("-" * 108)
results = []
for name, price, cost, l, w, h, weight in products:
    pf, vw = purchase_freight(l, w, h, weight)
    sf_nat = sales_freight(l, w, h, weight, True)
    sf_prov = sales_freight(l, w, h, weight, False)
    ret_nat = RETURN_RATE * (cost + pf + sf_nat)
    total_nat = cost + pf + sf_nat + INSURANCE + price * SOFT_SERVICE + ret_nat
    net_nat = price - total_nat
    ret_prov = RETURN_RATE * (cost + pf + sf_prov)
    total_prov = cost + pf + sf_prov + INSURANCE + price * SOFT_SERVICE + ret_prov
    net_prov = price - total_prov
    results.append(dict(name=name, price=price, cost=cost, vw=vw, pf=pf,
                        sf_nat=sf_nat, sf_prov=sf_prov, total_nat=total_nat,
                        net_nat=net_nat, net_prov=net_prov))
    print(f"{name:<18}{price:>6.1f}{cost:>6.1f}{vw:>9.2f}{pf:>9.2f}{sf_nat:>13.2f}{total_nat:>11.2f}{net_nat:>10.2f}{net_prov:>10.2f}")

print()
print("=" * 108)
print("对比 v1（我之前漏算的版本）：")
print("  v1 收纳箱净利 ≈ ¥9.6（只算销售快递6元，没算采购头程，没按抛货算）")
for r in results:
    if "儿童收纳箱" in r["name"]:
        print(f"  v2 儿童收纳箱：跨省净利 ¥{r['net_nat']:.2f} / 省内净利 ¥{r['net_prov']:.2f}")
        print(f"      其中采购头程 ¥{r['pf']:.2f} + 销售快递跨省 ¥{r['sf_nat']:.2f} = 两段运费共 ¥{r['pf']+r['sf_nat']:.2f}")
print()
print("规则来源：wiki.1688.com 官方物流")
print("  - 泡货特惠：计泡比8000，浙江→广东150元/方起；省内63元/方起")
print("  - 跨省快递：首重10-12元，续重3-5元/kg；省内首重3-5元，续重1-2元/kg")
print("  - 体积重 = 长×宽×高÷6000（通用）或÷8000（泡货特惠），与实重取大值计费")
print("本模型取保守值（6000泡比、200元/方），实际以1688实时报价为准")

json.dump(results, open("cost_v2_results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
