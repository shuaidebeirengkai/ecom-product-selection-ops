# -*- coding: utf-8 -*-
"""10品套装化成本测算：两段运费 + 抛货体积重 + 退货损耗 + 平台费。
口径全部来自记忆固化的淘宝模型 v2，标【推断】的是套装进货成本估算。
"""
import json

# 套装方案：售价、套装进货成本(1688套装价推断)、体积重kg(长宽高/6000)、退货率、头程运费/单
# 头程：1688供应商->卖家，按批量分摊；销售快递：卖家->买家(省内/跨省取中)
items = [
    # name, 售价, 套装进货成本, 体积重kg, 退货率, 类目退货基准说明
    ("不锈钢光面量勺8件套",      29.9, 9.0,  0.18, 0.05, "厨房小工具5-10%"),
    ("不锈钢手动打蛋器2只装",    25.9, 7.5,  0.15, 0.05, "厨房小工具5-10%"),
    ("示例商品B（收纳筒）",     26.9, 8.5,  0.22, 0.06, "收纳/美妆周边6%"),
    ("数据线收纳盒(套装)",       29.9, 9.5,  0.25, 0.05, "收纳/3C配件3-8%"),
    ("免打孔牙刷收纳架2个装",    24.9, 6.5,  0.20, 0.06, "家居日用6-12%"),
    ("化妆刷套装12支(纯色)",     49.9, 18.0, 0.28, 0.08, "美妆工具5-10%"),
    ("三合一数据线(1.2m)",       28.9, 7.0,  0.09, 0.04, "3C配件3-5%"),
    ("首饰收纳盒(多层)",         39.9, 14.0, 0.30, 0.07, "收纳类6-12%"),
    ("衣架夹50只装",             22.9, 6.0,  0.22, 0.04, "家居日用3-8%"),
    ("密封夹30只装(纯色)",       19.9, 5.0,  0.16, 0.04, "家居日用3-8%"),
]

# 成本参数（记忆固化）
PLATFORM_FEE = 0.006      # 淘宝软件服务费0.6%
INSURANCE = 0.8           # 运费险 0.5-3元/单，取中0.8
RETURN_COST_COEF = 0.3    # 退货真实成本=售价×0.2-0.4，取中0.3
HEAD_FREIGHT = 1.0        # 采购头程/单（批量分摊，轻小件）
SALES_FREIGHT = 5.5       # 销售快递/单（轻小件≤0.3kg，跨省首重，取中）

print(f"{'品名':<22}{'售价':>6}{'进货':>6}{'头程':>5}{'快递':>5}{'运费险':>6}{'平台费':>6}{'退货损':>7}{'总成本':>7}{'净利':>7}{'净利率':>7}")
print("-"*102)
results = []
for name, price, cost, vol, rrate, _ in items:
    head = HEAD_FREIGHT
    sales = SALES_FREIGHT  # 体积重均≤0.3kg，不抛货，按实重首重
    ins = INSURANCE
    fee = price * PLATFORM_FEE
    ret_loss = price * rrate * RETURN_COST_COEF
    total = cost + head + sales + ins + fee + ret_loss
    profit = price - total
    margin = profit / price * 100
    flag = "OK" if profit > 0 else "否决"
    results.append(dict(name=name, price=price, cost=cost, vol=vol, rrate=rrate,
                        head=head, sales=sales, ins=ins, fee=round(fee,2),
                        ret_loss=round(ret_loss,2), total=round(total,2),
                        profit=round(profit,2), margin=round(margin,1), flag=flag))
    print(f"{name:<22}{price:>6}{cost:>6}{head:>5}{sales:>5}{ins:>6}{fee:>6.2f}{ret_loss:>7.2f}{total:>7.2f}{profit:>7.2f}{margin:>6.1f}% {flag}")

json.dump(results, open(r"C:\Users\Mayn\WorkBuddy\2026-12-21-10-09-24\cost_10_results.json","w",encoding='utf-8'), ensure_ascii=False, indent=2)
print("\n1000元本钱按每品首批备货测算见后续方案")
