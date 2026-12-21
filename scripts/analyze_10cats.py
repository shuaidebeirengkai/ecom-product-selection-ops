import json, collections, statistics, re, os

SRC = r"C:\Users\Mayn\.workbuddy\skills\1688-data-harvest\scripts\candidates.json"
d = json.load(open(SRC, encoding="utf-8"))

# IP/卡通/品牌雷关键词（繁体，标题里带这些=有版权雷，需排除）
ip_kw = ['卡通','可愛','動漫','草莓','小熊','貓','狗','兔','獨角獸','卡皮','皮卡',
         '迪士尼','米奇','史努比','IP','耐克','adidas','奧特曼','冰雪','愛麗絲','庫洛米','玉桂狗']

cats = ['不鏽鋼量勺','矽膠刮刀','密封夾','數據線收納盒','化妝刷收納筒',
        '手機支架','醫用剪刀','硅膠保鮮袋','衣架夾','防撞條']

print(f"{'品类':<10} {'n':>4} {'价中位':>8} {'价Q1-Q3':>14} {'CR3':>7} {'回头率':>8} {'IP雷':>5}")
print("-" * 70)
for kw in cats:
    rows = [x for x in d if x['kw'] == kw and isinstance(x.get('price'), (int, float)) and x['price'] > 0]
    if not rows:
        continue
    prices = sorted(x['price'] for x in rows)
    med = statistics.median(prices)
    q1 = prices[len(prices)//4]; q3 = prices[3*len(prices)//4]
    sup = collections.Counter(x['supplier'] for x in rows)
    cr3 = sum(v for _, v in sup.most_common(3)) / len(rows) * 100
    rebuy = []
    for x in rows:
        m = re.search(r'(\d+)%', str(x.get('rebuy', '')))
        if m:
            rebuy.append(int(m.group(1)))
    avg_rebuy = statistics.mean(rebuy) if rebuy else 0
    ip_hits = sum(1 for x in rows if any(k in x['title'] for k in ip_kw))
    print(f"{kw:<10} {len(rows):>4} {med:>8.2f} {'['+str(q1)+','+str(q3)+']':>14} {cr3:>6.1f}% {avg_rebuy:>7.1f}% {ip_hits:>5}")
