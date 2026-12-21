# -*- coding: utf-8 -*-
# 5000本钱拼多多选品分析 - 中高客单候选品
import json, collections, statistics, re

# IP雷/卡通图案词
ip_kw = ['卡通','可愛','動漫','草莓','小熊','貓','狗','兔','獨角獸','卡皮','皮卡','迪士尼','米奇',
         '史努比','皮卡丘','hello','kitty','迪士尼','冰雪','愛麗絲','IP','網紅','ins風','少女心','粉色系']
# 结构/专利雷词（免打孔/自洁/多功能/自动等专利高发）
pat_kw = ['免打孔','無痕','自潔','自動','多功能','一鍵','智能','折疊','伸縮','萬向','磁吸','懶人']
# 合规/认证雷
cert_kw = ['充電','電池','插電','加熱','電動','紫外線','uv','消毒']

SRC = 'C:/Users/Mayn/.workbuddy/skills/1688-data-harvest/scripts/'
files = [SRC+f for f in ['pdd5k_candidates.json','pdd_candidates.json','candidates.json','candidates2.json']]
all_d = []
for f in files:
    try:
        all_d += json.load(open(f, encoding='utf-8'))
    except Exception as e:
        print('skip', f, e)

# 只看中高客单候选（新抓的9个）+ 之前干净的品做对照
focus = ['烘焙工具套裝','廚房電子秤','堅果開殼器','桌面收納盒','化妝鏡','真空壓縮袋','調味罐','油壺','文件收納盒',
         '不鏽鋼量勺','手動打蛋器','首飾收納盒','數據線收納盒','化妝刷套裝']

print('%-14s %5s %8s %14s %7s %7s %6s %6s %6s' % ('品类','n','价中位','价格区间','CR3','回头率','IP雷','结构雷','认证雷'))
print('-'*90)
results = []
for kw in focus:
    rows = [x for x in all_d if x['kw']==kw and isinstance(x.get('price'),(int,float)) and 0 < x['price'] < 200]
    if not rows: continue
    ps = sorted(x['price'] for x in rows)
    med = statistics.median(ps)
    q1 = ps[len(ps)//4]; q3 = ps[3*len(ps)//4]
    sup = collections.Counter(x['supplier'] for x in rows)
    cr3 = sum(v for _,v in sup.most_common(3))/len(rows)*100
    rebuy = []
    for x in rows:
        m = re.search(r'(\d+)%', str(x.get('rebuy','')))
        if m: rebuy.append(int(m.group(1)))
    avg_rebuy = statistics.mean(rebuy) if rebuy else 0
    ip_hits = sum(1 for x in rows if any(k in x['title'] for k in ip_kw))
    pat_hits = sum(1 for x in rows if any(k in x['title'] for k in pat_kw))
    cert_hits = sum(1 for x in rows if any(k in x['title'] for k in cert_kw))
    n = len(rows)
    print('%-14s %5d %8.2f %6.1f-%-6.1f %6.1f%% %6.1f%% %5d(%2.0f%%) %4d(%2.0f%%) %4d(%2.0f%%)' % (
        kw, n, med, q1, q3, cr3, avg_rebuy,
        ip_hits, ip_hits/n*100, pat_hits, pat_hits/n*100, cert_hits, cert_hits/n*100))
    results.append(dict(kw=kw,n=n,med=med,q1=q1,q3=q3,cr3=cr3,rebuy=avg_rebuy,
                        ip=ip_hits,ip_rate=ip_hits/n*100,pat=pat_hits,pat_rate=pat_hits/n*100,
                        cert=cert_hits,cert_rate=cert_hits/n*100))

json.dump(results, open('pdd5k_analysis.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n已保存 pdd5k_analysis.json')
