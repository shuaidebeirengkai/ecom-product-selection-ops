# -*- coding: utf-8 -*-
"""Temu 全托管 1000元本金 单位经济测算 — 不亏本红线"""

# Temu 全托管规则（来自公开资料，2026口径）
DEPOSIT = 1000          # 全托管现货保证金（常见值，需以后台为准）
FX = 7.2                # 美元兑人民币
DOMESTIC_FREIGHT_PER_KG = 2.0   # 国内头程 1-3元/kg
PACK_PER_UNIT = 0.5     # 包材+贴标 0.3-1元/件
SAMPLE_COST = 200       # 样品+质检 100-500元
RETURN_RATE = 0.05      # 退货/残次预留 5%
PRICE_CUT_BUFFER = 0.12 # 核价降价空间预留 10-15%

# 候选品：Temu US 全托管真实热销榜（月销4w-8w, 价格1.39-5.18美元）
# 字段: 名称, Temu售价USD, 月销量, 估算1688进货价RMB(单件), 估算重量g
products = [
    ("保鲜膜碗盖 100pcs",        1.51, 83226, 3.5, 120),
    ("弹性保鲜膜套 100/300pcs",  1.93, 65334, 4.0, 150),
    ("空气炸锅纸托 30/100pcs",   2.36, 43526, 2.5, 90),
    ("浴室清洁刷 11pcs",         2.88, 51000, 4.5, 180),
    ("发圈 100根装",             1.71, 64895, 2.0, 60),
    ("人形手机支架",             1.39, 54358, 1.8, 70),
    ("防水眉笔 6色",             1.49, 55000, 1.5, 20),
    ("车载玻璃清洁刮",           1.71, 47357, 2.2, 100),
    ("宠物弹力球 2pcs",          4.62, 52500, 3.0, 80),
    ("洗衣袋 1pc",               3.45, 47793, 1.5, 50),
    ("手动剃须刀 6层12刀片",     3.23, 48167, 5.0, 90),
    ("饺子挂件项链",             1.85, 68200, 1.2, 15),
]

print("="*100)
print("Temu 全托管 1000元本金 不亏本测算")
print("="*100)
print("规则前提: 保证金1000元(占用不消耗) | 平台承担跨境物流+尾程 | 卖家承担供货价+国内头程+包材")
print("核价机制: 平台压价, 需预留10-15%降价空间 | 回款周期: 签收后15-30天")
print()

results = []
for name, usd, m_sales, cost, weight_g in products:
    retail_rmb = usd * FX                      # Temu终端售价(人民币)
    # Temu全托管: 卖家供货价通常是终端售价的 50-65%（平台赚差价+承担物流）
    supply_price = retail_rmb * 0.58           # 乐观估计供货价
    cut_supply = supply_price * (1-PRICE_CUT_BUFFER)  # 被核价压价后的到手价
    freight = DOMESTIC_FREIGHT_PER_KG * weight_g/1000
    unit_full_cost = cost + freight + PACK_PER_UNIT
    unit_full_cost_with_return = unit_full_cost * (1 + RETURN_RATE)
    # 到手价 vs 成本
    gross_profit = cut_supply - unit_full_cost_with_return
    margin = gross_profit / cut_supply if cut_supply else 0

    results.append((name, usd, m_sales, cost, supply_price, cut_supply,
                    unit_full_cost_with_return, gross_profit, margin))

print(f"{'商品':<24}{'售价$':>7}{'进货¥':>7}{'到手价¥':>9}{'成本¥':>8}{'单件利润¥':>10}{'利润率':>8}{'月销':>8}")
print("-"*100)
for r in results:
    name, usd, m_sales, cost, supply, cut, full, profit, margin = r
    flag = "OK" if profit > 0.5 else ("薄" if profit > 0 else "亏")
    print(f"{name:<24}{usd:>7.2f}{cost:>7.1f}{cut:>9.2f}{full:>8.2f}{profit:>10.2f}{margin*100:>7.1f}%{m_sales:>8} {flag}")

print()
print("="*100)
print("1000元本金分配方案（保证金占用1000元 → 实际可动用需另备）")
print("="*100)
print("现实: 全托管保证金1000元 = 你的全部本金。保证金可退但不参与周转。")
print("若1000元即为全部可动用资金，可行路径: 选最低进货价品 + 极小批量 + Y2/全托管测款")
print()

# 用最便宜、最轻、退货率最低的品做1000元方案
best = min(results, key=lambda r: r[3])  # 最低进货价
print(f"最低成本品: {best[0]} (进货¥{best[3]}/件, 估算单件利润¥{best[7]:.2f})")
budget = 1000 - SAMPLE_COST  # 扣除样品费
qty = int(budget / best[3])
print(f"扣除样品质检¥{SAMPLE_COST}后剩¥{budget}, 按¥{best[3]}/件可进货约 {qty} 件")
print(f"预计毛利: ¥{qty * best[7]:.0f} (按单件利润¥{best[7]:.2f})")
print(f"注意: 此方案未含保证金1000元, 若保证金需另交, 总资金需求≈¥{1000+1000+budget}")
