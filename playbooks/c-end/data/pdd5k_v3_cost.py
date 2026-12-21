# -*- coding: utf-8 -*-
"""PDD 5000本钱 v3 考核 —— 仓鼠磨牙20件套 单位经济 + 敏感性 + 最坏压测"""
import json

def calc(name, purchase, purchase_freight, sale_freight, pack,
         sale_price, refund_rate, ship_ins=1.0, platform_rate=0.006,
         promo=0, refund_cost_coef=0.35):
    platform = sale_price*platform_rate
    refund_loss = sale_price*refund_rate*refund_cost_coef
    total = purchase+purchase_freight+sale_freight+pack+platform+ship_ins+refund_loss+promo
    net = sale_price-total
    return {"方案":name,"售价":sale_price,"进货":purchase,"头程":round(purchase_freight,2),
            "销售快递":sale_freight,"包装":pack,"平台费":round(platform,2),
            "运费险":ship_ins,"退货损耗":round(refund_loss,2),"促销":promo,
            "总成本":round(total,2),"净利":round(net,2),"净利率":round(net/sale_price*100,1)}

# 血缘：进货17.8=1688 offer 782077269552 抓取价(采集器1688_tw_mirror_scrape,2026-12-21,样本566);
# 重量308g纸盒/420g袋装=1688详情页; 体积重0.26/0.22kg不抛货,按实重0.31/0.42kg
# 销售快递:浙江->全国 0.31kg 约7元,0.42kg约8元(1688 wiki跨省首重10-12续重3-5,批量件折后)
PURCHASE = 17.8
FREIGHT_IN = 1.0   # 头程:浙江义乌->本仓,批量分摊约1元/件
FREIGHT_OUT = 7.5  # 销售快递:0.31-0.42kg跨省折后约7.5元
PACK = 0.8
INS = 1.0
REFUND = 0.05      # 异宠耗材退货率约5%(行业文章+类目基准),未踩红线

rows = []
for price in [39.9, 45.9, 49.9, 55.9]:
    rows.append(calc(f"20件套@{price}", PURCHASE, FREIGHT_IN, FREIGHT_OUT, PACK, price, REFUND, INS))
# 最坏压测:退货率+5pct=10%,销售快递+2元,促销3元
rows.append(calc("最坏压测@49.9(退货10%/快递+2/促销3)", PURCHASE, FREIGHT_IN, FREIGHT_OUT+2, PACK, 49.9, 0.10, INS, promo=3))
# 保守:换更便宜源头 菲洛8元套装(但62cm抛货,仅作对比)
rows.append(calc("低价源头对比@39.9(进货8元/快递+3抛货)", 8.0, FREIGHT_IN, FREIGHT_OUT+3, PACK, 39.9, REFUND, INS))

print("="*118)
print(f"{'方案':<38}{'售价':>7}{'进货':>7}{'头程':>6}{'快递':>6}{'包装':>6}{'平台':>6}{'险':>5}{'退货损':>7}{'促销':>6}{'净利':>7}{'净利率':>8}")
print("="*118)
for r in rows:
    print(f"{r['方案']:<38}{r['售价']:>7}{r['进货']:>7}{r['头程']:>6}{r['销售快递']:>6}{r['包装']:>6}{r['平台费']:>6}{r['运费险']:>5}{r['退货损耗']:>7}{r['促销']:>6}{r['净利']:>7}{r['净利率']:>7}%")

# 5000本钱分账
print("\n=== 5000元本钱分账（主推49.9元款）===")
net49 = [r for r in rows if r['方案']=='20件套@49.9'][0]['净利']
budget = {"首批备货(150件×17.8)":2670, "样品(3款各1件)":60, "物流发货预备金":600,
          "推广测试(搜索自定义日限30×10天)":300, "运费险预备":150, "退款周转金":200,
          "机动预留":1020}
for k,v in budget.items(): print(f"  {k}: {v}元")
print(f"  合计: {sum(budget.values())}元")
print(f"  150件全售净利(49.9元/件净利{net49}): {round(net49*150)}元")
print(f"  最坏压测单件净利: {[r for r in rows if '最坏' in r['方案']][0]['净利']}元")

json.dump(rows, open("pdd5k_v3_cost.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
