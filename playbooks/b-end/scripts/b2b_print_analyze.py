# -*- coding: utf-8 -*-
"""印刷类目 B 端选品量化分析：复购/定制壁垒/成本优势/账期友好度"""
import json, re, statistics

FILES = {
    '快递袋': 'print_a.json',
    '标签贴纸': 'print_b.json',
    '纸杯餐饮包装': 'print_c.json',
    '彩盒礼盒': 'print_d.json',
    '无纺布袋/吊牌': 'print_e.json',
    '名片画册海报': 'print_f.json',
}
BASE = r'C:/Users/Mayn/.workbuddy/skills/1688-data-harvest/scripts/'

def rb(x):
    m = re.search(r'([\d.]+)%', x.get('rebuy', '') or '')
    return float(m.group(1)) if m else 0

def den(data, words):
    return round(100*sum(1 for x in data if any(w in (x.get('title','') or '') for w in words))/max(1,len(data)), 1)

def parse_price(x):
    p = x.get('price')
    return p if isinstance(p,(int,float)) and p>0 else None

results = []
for label, fn in FILES.items():
    d = json.load(open(BASE+fn, encoding='utf-8'))
    prices = sorted([parse_price(x) for x in d if parse_price(x)])
    rebuys = [rb(x) for x in d if rb(x)>0]
    # 定制非标信号：标题含"定制/定做/印logo/印刷"=定制壁垒
    custom = den(d, ['定製','定制','定做','訂做','印logo','印刷','來圖','来图','設計','设计'])
    # 耗材复购信号：起订量/批量词
    bulk = den(d, ['件起','個起','只起','批發','批发','整箱','1000個','500個','卷','卷装'])
    # 资质/认证雷（B端更关注食品接触/环保）
    cert = den(d, ['食品級','食品级','SGS','FDA','環保','环保','可降解','檢測','检测','資質','资质'])
    # IP雷（印刷品最怕侵权图案）
    ip = den(d, ['迪士尼','三麗鷗','Hello','Kitty','皮卡丘','卡通','漫威','庫洛米','原神','初音','寶可夢','明星','應援','動漫'])
    results.append({
        '方向': label, '样本': len(d),
        '中位价': round(statistics.median(prices),2) if prices else 0,
        'Q1': round(prices[len(prices)//4],2) if prices else 0,
        'Q3': round(prices[3*len(prices)//4],2) if prices else 0,
        '回头率中位': round(statistics.median(rebuys),1) if rebuys else 0,
        '定制壁垒信号%': custom, '耗材批量信号%': bulk,
        '食品/环保认证%': cert, 'IP雷%': ip,
    })

print('='*128)
print(f"{'方向':<16}{'样本':>6}{'中位价':>8}{'Q1':>7}{'Q3':>7}{'回头率%':>9}{'定制%':>7}{'耗材批量%':>10}{'认证%':>7}{'IP雷%':>7}")
print('='*128)
for r in results:
    print(f"{r['方向']:<16}{r['样本']:>6}{r['中位价']:>8}{r['Q1']:>7}{r['Q3']:>7}{r['回头率中位']:>9}{r['定制壁垒信号%']:>7}{r['耗材批量信号%']:>10}{r['食品/环保认证%']:>7}{r['IP雷%']:>7}")

json.dump(results, open(r'C:/Users/Mayn/WorkBuddy/2026-12-21-10-09-24/b2b_print_analysis.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
