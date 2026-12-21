# -*- coding: utf-8 -*-
import json, statistics, collections, re
p = r'C:\Users\Mayn\.workbuddy\skills\1688-data-harvest\scripts\pdd_new_candidates.json'
d = json.load(open(p, encoding='utf-8'))

# IP/卡通/品牌雷
ip_kw = ['卡通','可愛','動漫','草莓','小熊','貓咪圖','皮卡','迪士尼','米奇','史努比','獨角獸','公主','艾莎','蜘蛛','漫威','正版','授權','IP']
# 结构/专利雷（多功能/一键/自动/专利设计）
pat_kw = ['多功能','一鍵','自動','電動','專利','升降','折疊收納','磁吸','感應','智能','遙控','伸縮']
# 合规雷
cert_kw = ['充電','電池','插電','USB','藍牙','食品級','嬰兒','寶寶']

kws = ['寵物益智玩具','逗貓棒','狗狗玩具','漏食球','美甲工具套裝','園藝工具套裝','汽車收納盒','化妝收納盒']
print(f"{'品类':<12}{'n':>4}{'价中位':>8}{'价区间':>13}{'CR3':>7}{'回头率':>8}{'IP雷':>7}{'结构雷':>8}{'合规雷':>8}")
print('-'*78)
for kw in kws:
    rows = [x for x in d if x['kw']==kw and isinstance(x.get('price'),(int,float)) and 0<x['price']<80]
    if not rows: continue
    ps = sorted(x['price'] for x in rows)
    med = statistics.median(ps)
    q1 = ps[len(ps)//4]; q3 = ps[3*len(ps)//4]
    sup = collections.Counter(x['supplier'] for x in rows)
    cr3 = sum(v for _,v in sup.most_common(3))/len(rows)*100
    rebuy=[]
    for x in rows:
        m = re.search(r'(\d+)%', str(x.get('rebuy','')))
        if m: rebuy.append(int(m.group(1)))
    avg_rebuy = statistics.mean(rebuy) if rebuy else 0
    ip_hits = sum(1 for x in rows if any(k in x['title'] for k in ip_kw))
    pat_hits = sum(1 for x in rows if any(k in x['title'] for k in pat_kw))
    cert_hits = sum(1 for x in rows if any(k in x['title'] for k in cert_kw))
    print(f"{kw:<12}{len(rows):>4}{med:>8.2f}{f'[{q1},{q3}]':>13}{cr3:>6.1f}%{avg_rebuy:>7.1f}%{ip_hits:>5}({ip_hits/len(rows)*100:3.0f}%){pat_hits:>5}({pat_hits/len(rows)*100:3.0f}%){cert_hits:>5}({cert_hits/len(rows)*100:3.0f}%)")
