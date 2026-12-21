# -*- coding: utf-8 -*-
"""印刷源头厂 B 端选品模型：B端六维评分 + 印刷报价成本构成 + 账期现金流 + 最坏压测
报价公式源自 GitHub 开源项目 QHI-automation/utils/price_calculator.py（数码印刷计价引擎）"""
import json

# ============ 1. B端六维评分（区别于C端：复购/定制/产能/账期优先）============
# 权重：复购25% 定制壁垒20% 源头厂产能匹配20% 账期友好15% 市场容量10% 季节稳定10%
W = {'复购': 0.25, '定制壁垒': 0.20, '产能匹配': 0.20, '账期友好': 0.15, '市场容量': 0.10, '季节稳定': 0.10}
# 评分基于 print_*.json 3287条真实货源的量化 + 行业常识（1-10分）
cands = {
    '定制彩盒/飞机盒': {'复购':8, '定制壁垒':8, '产能匹配':10, '账期友好':8, '市场容量':9, '季节稳定':7,
        'note': '电商卖家刚需、印logo防比价、纸印刷主业直接匹配；Q4大促波峰'},
    '快递袋/包装耗材': {'复购':10, '定制壁垒':6, '产能匹配':8, '账期友好':9, '市场容量':10, '季节稳定':9,
        'note': '复购最强(耗材批量信号50.3%)、电商卖家现款多、全年刚需；客单低靠走量'},
    '不干胶标签': {'复购':9, '定制壁垒':7, '产能匹配':9, '账期友好':8, '市场容量':9, '季节稳定':9,
        'note': '每次出货都要、全行业刚需、复购强；回头率27%'},
    '纸杯/餐饮包装': {'复购':8, '定制壁垒':5, '产能匹配':7, '账期友好':7, '市场容量':8, '季节稳定':7,
        'note': '食品级认证门槛5.9%、餐饮店账期参差；复购强但竞争烈'},
    '无纺布袋/手提袋': {'复购':6, '定制壁垒':9, '产能匹配':5, '账期友好':7, '市场容量':7, '季节稳定':6,
        'note': '定制壁垒42.9%高、但非纸印刷主业、环保认证信号8.3%'},
    '名片/画册/海报': {'复购':3, '定制壁垒':10, '产能匹配':9, '账期友好':6, '市场容量':6, '季节稳定':8,
        'note': '定制壁垒最高88.7%但复购低(一年一次)、获客难、IP雷7.4%'},
}
print('='*100)
print('B端六维评分（复购25%/定制20%/产能20%/账期15%/容量10%/季节10%）')
print('='*100)
print(f"{'品类':<18}{'复购':>5}{'定制':>5}{'产能':>5}{'账期':>5}{'容量':>5}{'季节':>5}{'总分':>7}  判定")
scores = {}
for name, s in cands.items():
    total = sum(s[k]*W[k] for k in W)*10  # 换算成百分制
    scores[name] = round(total,1)
    verdict = '主推' if total>=80 else ('副推' if total>=70 else ('观察' if total>=60 else '放弃'))
    print(f"{name:<18}{s['复购']:>5}{s['定制壁垒']:>5}{s['产能匹配']:>5}{s['账期友好']:>5}{s['市场容量']:>5}{s['季节稳定']:>5}{total:>7.1f}  {verdict}")

# ============ 2. B端成本-报价模型（印刷报价公式）============
# 公式：总报价 = (纸张+印刷Click+工艺+开机费)×(1+人工10%)×(1+利润25%)
# 源头厂优势：纸张集采价低、开机费摊薄、拼版利用率高 → 成本低于贸易商
print()
print('='*100)
print('B端报价构成（源头厂成本优势量化）—— 以定制彩盒/飞机盒为例')
print('='*100)

def print_quote(name, paper, click, process, setup, qty, labor=0.10, profit=0.25,
                trade_multiplier=1.35):
    """报价 = (纸+印+工艺+开机)×(1+人工)×(1+利润)；贸易商加价倍数用于对比"""
    subtotal = paper + click + process + setup
    cost = subtotal*(1+labor)                 # 源头厂总成本
    quote = cost*(1+profit)                   # 源头厂对外报价
    unit = quote/qty
    trade_price = cost*trade_multiplier       # 贸易商拿货后转售价（无源头优势）
    return {'品类':name,'数量':qty,'纸张':round(paper,1),'印刷':round(click,1),
            '工艺':round(process,1),'开机':round(setup,1),'总成本':round(cost,1),
            '报价':round(quote,1),'单价':round(unit,3),'贸易商价':round(trade_price,1),
            '成本优势':round((trade_price-quote)/trade_price*100,1)}

# 参数【推断：行业典型值，需用用户自己厂的真实成本替换】
# 纸印刷：157g铜版纸A4 1000个彩盒，纸0.35元/个、印刷0.2元/个、覆膜0.15元/个、开机300元
rows = [
    print_quote('彩盒1000个', paper=350, click=200, process=150, setup=300, qty=1000),
    print_quote('彩盒5000个', paper=1750, click=1000, process=750, setup=300, qty=5000),
    print_quote('快递袋1万个', paper=0, click=800, process=0, setup=200, qty=10000),   # PE袋无纸
    print_quote('标签卷10万张', paper=600, click=0, process=400, setup=150, qty=100000),
]
print(f"{'方案':<14}{'数量':>8}{'总成本':>9}{'报价':>9}{'单价':>8}{'贸易商价':>10}{'成本优势':>9}")
for r in rows:
    print(f"{r['品类']:<14}{r['数量']:>8}{r['总成本']:>9}{r['报价']:>9}{r['单价']:>8}{r['贸易商价']:>10}{r['成本优势']:>8}%")

# ============ 3. 账期现金流测算（B端最大风险）============
print()
print('='*100)
print('账期现金流风险（B端vs C端最大差异）')
print('='*100)
# 假设月供货10万，账期分档
monthly = 100000
for days, label in [(0,'现款现货'),(30,'月结30天'),(60,'月结60天'),(90,'月结90天')]:
    occupied = monthly*days/30  # 占用资金
    print(f'  {label:<10} 月供货{monthly}元 → 资金占用{occupied:>8.0f}元', end='')
    if days==0: print('  ✅ 现金流健康，优先接')
    elif days<=30: print('  ⚠️ 可控，需留备货金')
    elif days<=60: print('  ⚠️ 高风险，只接大客户且毛利>30%')
    else: print('  ❌ 一票否决，中小厂扛不住')

# ============ 4. 最坏压测 ============
print()
print('='*100)
print('最坏压测（源头厂版）：纸张涨价+客户压价+坏账')
print('='*100)
base = rows[1]  # 彩盒5000个
stress_cost = base['总成本']*1.15       # 纸张涨价15%
stress_price = base['报价']*0.92        # 客户压价8%
stress_baddebt = 0.03                   # 坏账率3%
net = stress_price*(1-stress_baddebt) - stress_cost
print(f"  基准: 报价{base['报价']}元 成本{base['总成本']}元 毛利{round(base['报价']-base['总成本'],1)}元")
print(f"  压测: 成本+15%={round(stress_cost,1)} 报价-8%={round(stress_price,1)} 坏账3% → 净{round(net,1)}元", end='')
print('  ✅ 仍盈利' if net>0 else '  ❌ 亏损')

json.dump({'scores':scores,'quotes':rows,'b2b_weights':W},
          open('b2b_print_model.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
