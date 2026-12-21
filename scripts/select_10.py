import json, collections, statistics, re

files = [
    r"C:\Users\Mayn\.workbuddy\skills\1688-data-harvest\scripts\candidates.json",
    r"C:\Users\Mayn\.workbuddy\skills\1688-data-harvest\scripts\candidates2.json",
]
d = []
for f in files:
    d += json.load(open(f, encoding="utf-8"))

ip_kw = ['卡通','可愛','動漫','草莓','小熊','貓','狗','兔','獨角獸','卡皮','皮卡',
         '迪士尼','米奇','史努比','IP','耐克','adidas','奧特曼','冰雪','愛麗絲','庫洛米','玉桂狗','嬰兒']
# 电子/电器/认证门槛品类关键词（避开CCC/电池）
cert_kw = ['電動','充電','電池','LED','發光','智能','藍牙','感應','紫外線','UV']

cats = sorted(set(x['kw'] for x in d))
print(f"{'品类':<12}{'n':>4}{'价中位':>8}{'Q1-Q3':>13}{'CR3':>7}{'回头%':>7}{'IP雷':>5}{'认证雷':>6}")
print("-"*72)
stats = {}
for kw in cats:
    rows = [x for x in d if x['kw'] == kw and isinstance(x.get('price'), (int,float)) and x['price'] > 0]
    if not rows: continue
    prices = sorted(x['price'] for x in rows)
    med = statistics.median(prices)
    q1 = prices[len(prices)//4]; q3 = prices[3*len(prices)//4]
    sup = collections.Counter(x['supplier'] for x in rows)
    cr3 = sum(v for _,v in sup.most_common(3))/len(rows)*100
    rebuy = []
    for x in rows:
        m = re.search(r'(\d+)%', str(x.get('rebuy','')))
        if m: rebuy.append(int(m.group(1)))
    avg_rebuy = statistics.mean(rebuy) if rebuy else 0
    ip_hits = sum(1 for x in rows if any(k in x['title'] for k in ip_kw))
    cert_hits = sum(1 for x in rows if any(k in x['title'] for k in cert_kw))
    stats[kw] = dict(n=len(rows), med=med, q1=q1, q3=q3, cr3=cr3, rebuy=avg_rebuy, ip=ip_hits, cert=cert_hits)
    print(f"{kw:<12}{len(rows):>4}{med:>8.2f}{'['+str(q1)+','+str(q3)+']':>13}{cr3:>6.1f}%{avg_rebuy:>6.1f}%{ip_hits:>5}{cert_hits:>6}")

out = r"C:\Users\Mayn\WorkBuddy\2026-12-21-10-09-24\cat_stats.json"
json.dump(stats, open(out,'w',encoding='utf-8'), ensure_ascii=False, indent=2)
print("\nsaved ->", out)
