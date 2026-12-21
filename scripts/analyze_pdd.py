# -*- coding: utf-8 -*-
# 拼多多选品分析：基于1688 tw镜像真实货源数据
import json, statistics, re, collections

d = json.load(open(r'C:\Users\Mayn\.workbuddy\skills\1688-data-harvest\scripts\pdd_candidates.json', encoding='utf-8'))

# IP/卡通/品牌雷关键词（拼多多对卡通IP处罚极重：每条侵权链接扣数百元保证金）
ip_kw = ['卡通','可愛','動漫','草莓','小熊','貓','狗','兔','獨角獸','卡皮','皮卡','迪士尼','米奇',
         '史努比','欣諾比','萊陽','IP','網紅','ins','可愛','公主','冰雪','蜘蛛','鋼鐵','漫威',
         '三麗鷗','Hello','Kitty','庫洛米','玉桂','美樂蒂','線條小狗','蠟筆小新','哆啦','彼得兔']
# 免打孔/免钉结构可能有专利雷（3M Command等）
patent_risk = ['免打孔','免釘','無痕','自動','磁吸','多功能','專利','升降','伸縮']

kws = ['廚房計時器','不鏽鋼量勺','手動打蛋器','密封夾','數據線收納盒',
       '牙刷收納架','首飾收納盒','衣架夾','免打孔掛鉤','筆筒']

results = []
for kw in kws:
    rows = [x for x in d if x['kw'] == kw and isinstance(x.get('price'), (int, float)) and 0 < x['price'] < 50]
    if not rows:
        continue
    prices = sorted(x['price'] for x in rows)
    med = statistics.median(prices)
    q1 = prices[len(prices)//4]
    q3 = prices[3*len(prices)//4]
    # 供应商集中度
    sup = collections.Counter(x['supplier'] for x in rows)
    cr3 = sum(v for _, v in sup.most_common(3)) / len(rows) * 100
    # 回头率
    rebuy = []
    for x in rows:
        m = re.search(r'(\d+)%', str(x.get('rebuy', '')))
        if m:
            rebuy.append(int(m.group(1)))
    avg_rebuy = statistics.mean(rebuy) if rebuy else 0
    # IP雷 / 专利结构雷标题数
    ip_hits = sum(1 for x in rows if any(k in x['title'] for k in ip_kw))
    pat_hits = sum(1 for x in rows if any(k in x['title'] for k in patent_risk))
    results.append({
        'kw': kw, 'n': len(rows), 'med': med, 'q1': q1, 'q3': q3,
        'cr3': cr3, 'rebuy': avg_rebuy, 'ip_hits': ip_hits, 'pat_hits': pat_hits,
        'ip_rate': ip_hits/len(rows)*100, 'pat_rate': pat_hits/len(rows)*100
    })

print(f"{'品类':<12}{'样本':>5}{'中位价':>8}{'区间':>14}{'CR3':>7}{'回头率':>8}{'IP雷':>7}{'结构雷':>7}")
print('-'*72)
for r in results:
    interval = "[%s,%s]" % (r['q1'], r['q3'])
    print("%-12s%5d%8.2f%14s%6.1f%%%7.1f%%%5d(%2.0f%%)%5d(%2.0f%%)" % (
        r['kw'], r['n'], r['med'], interval, r['cr3'], r['rebuy'],
        r['ip_hits'], r['ip_rate'], r['pat_hits'], r['pat_rate']))

json.dump(results, open(r'C:\Users\Mayn\WorkBuddy\2026-12-21-10-09-24\pdd_analysis.json','w',encoding='utf-8'), ensure_ascii=False, indent=2)
