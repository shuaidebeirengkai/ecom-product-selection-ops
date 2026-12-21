# -*- coding: utf-8 -*-
import json, re, os

BASE = r'C:\Users\Mayn\.workbuddy\projects\c-Users-Mayn-WorkBuddy-2026-12-21-10-09-24\5fc3700e-a7a4-4181-acf0-b43476bf95af\tool-results'

FILES = {
    '便携咖啡机': 'chatcmpl-tool-929316a23ad46e34-fbfc1925.txt',
    '小家电': 'chatcmpl-tool-abe9d74e7f2286fc-4cf27545.txt',
}

def load_first_json(path):
    txt = open(path, encoding='utf-8').read()
    dec = json.JSONDecoder()
    obj, idx = dec.raw_decode(txt.lstrip())
    return obj

def fnum(x):
    try:
        return float(str(x).replace(',', ''))
    except Exception:
        return None

def parse_range(s):
    """'1w~2.5w' -> 17500 ; '1000~2500' -> 1750 ; '100w+' -> 1500000 ; '0' -> 0"""
    if s is None:
        return None
    s = str(s).strip()
    def conv(t):
        t = t.replace(',', '')
        m = re.match(r'^([\d.]+)\s*([wW万])?$', t)
        if not m:
            return None
        v = float(m.group(1))
        if m.group(2):
            v *= 10000
        return v
    if s.endswith('+'):
        base = conv(s[:-1])
        return base * 1.5 if base is not None else None
    if '~' in s:
        parts = s.split('~')
        a, b = conv(parts[0]), conv(parts[1])
        if a is None or b is None:
            return None
        return (a + b) / 2
    return conv(s)

rows = []
for cat, fn in FILES.items():
    obj = load_first_json(os.path.join(BASE, fn))
    lst = obj['data']['data']['list']
    for it in lst:
        title = it.get('商品的标题', '')
        brand = it.get('所属品牌名称', '') or ''
        shop = it.get('所属店铺名称', '') or ''
        cls = it.get('分类信息', {}) or {}
        sales_idx = fnum(it.get('周期内销量指数'))
        amt_idx = fnum(it.get('周期内销售额指数'))
        year_idx = fnum(it.get('近1年销售额指数'))
        sales_rng = it.get('周期内销量')
        amt_rng = it.get('周期内销售额')
        sales_mid = parse_range(sales_rng)
        amt_mid = parse_range(amt_rng)
        # 估算客单价：优先用区间中位数比值；否则用指数比值
        price = None
        if sales_mid and amt_mid and sales_mid > 0:
            price = amt_mid / sales_mid
        elif sales_idx and amt_idx and sales_idx > 0:
            price = amt_idx / sales_idx
        # 佣金
        comm = it.get('蝉选佣金比例') or it.get('商品公开佣金') or ''
        comm = fnum(comm)
        rows.append({
            'src': cat, 'title': title, 'brand': brand, 'shop': shop,
            'c1': cls.get('一级分类', ''), 'c3': cls.get('三级分类', ''),
            'sales_idx': sales_idx or 0, 'amt_idx': amt_idx or 0,
            'year_idx': year_idx or 0, 'sales_rng': sales_rng, 'amt_rng': amt_rng,
            'sales_mid': sales_mid or 0, 'amt_mid': amt_mid or 0,
            'price': price, 'comm': comm,
            'daren': it.get('关联带货达人数', 0),
            'video': it.get('关联带货视频数', 0),
            'live': it.get('关联带货直播数', 0),
            'views': it.get('商品的总浏览量', 0),
        })

print('TOTAL ROWS:', len(rows))
valid = [r for r in rows if r['price'] and 1 < r['price'] < 100000]
print('VALID PRICE ROWS:', len(valid))
prices = sorted([r['price'] for r in valid])
print('PRICE MIN/MED/MAX: %.1f / %.1f / %.1f' % (prices[0], prices[len(prices)//2], prices[-1]))

# 价位带切分（人民币，参考方法论：低价<50按5元档，50-200按10元档，>200按20-30元档；这里按用户口径粗切）
BANDS = [
    ('0-50元', 0, 50),
    ('50-100元', 50, 100),
    ('100-300元', 100, 300),
    ('300-1000元', 300, 1000),
    ('1000元+', 1000, 10**9),
]

def band_of(p):
    for name, lo, hi in BANDS:
        if lo <= p < hi:
            return name
    return None

from collections import defaultdict
g = defaultdict(list)
for r in valid:
    b = band_of(r['price'])
    if b:
        g[b].append(r)

total_sales = sum(r['sales_idx'] for r in valid)
total_amt = sum(r['amt_idx'] for r in valid)
print('\n=== 价位带结构（估算客单价 = 销售额中位数/销量中位数）===')
print('总样本: %d 商品 | 销量指数合计 %.0f | 销售额指数合计 %.0f' % (len(valid), total_sales, total_amt))
print('带 | 商品数 | SKU占比 | 销量占比 | 销额占比 | 供需比(销量%/SKU%) | 平均佣金 | 均达人数')
for name, lo, hi in BANDS:
    items = g[name]
    n = len(items)
    if n == 0:
        continue
    sku_pct = n / len(valid)
    sales_pct = sum(r['sales_idx'] for r in items) / total_sales if total_sales else 0
    amt_pct = sum(r['amt_idx'] for r in items) / total_amt if total_amt else 0
    ratio = sales_pct / sku_pct if sku_pct else 0
    comms = [r['comm'] for r in items if r['comm'] is not None and r['comm'] > 0]
    avg_comm = sum(comms) / len(comms) if comms else 0
    avg_daren = sum(r['daren'] for r in items) / n
    print('%s | %d | %.0f%% | %.0f%% | %.0f%% | %.2f | %.1f%% | %.0f' % (
        name, n, sku_pct*100, sales_pct*100, amt_pct*100, ratio, avg_comm, avg_daren))

# 每带 TOP 爆品（按销售额指数）
print('\n=== 各价位带 TOP 爆品（按销售额指数）===')
for name, lo, hi in BANDS:
    items = sorted(g[name], key=lambda r: -r['amt_idx'])[:6]
    if not items:
        continue
    print('\n【%s】' % name)
    for r in items:
        print('  ¥%.0f | 销额指数%.0f | 销量指数%.0f | 佣金%s | 达人%d | %s | %s' % (
            r['price'], r['amt_idx'], r['sales_idx'],
            ('%.1f%%' % r['comm']) if r['comm'] else '-', r['daren'],
            (r['brand'][:14] or r['c3'][:14] or '白牌'),
            r['title'][:40]))
