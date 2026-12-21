#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""宠物梳毛刷抖音同行拆解：找出头部成功路径 + 白牌切口"""
import json, re

F = r'C:\Users\Mayn\.workbuddy\projects\c-Users-Mayn-WorkBuddy-2026-12-21-10-09-24\5fc3700e-a7a4-4181-acf0-b43476bf95af\tool-results\chatcmpl-tool-a34e187f2f52e16d-32231de8.txt'
txt = open(F, encoding='utf-8').read()
d, _ = json.JSONDecoder().raw_decode(txt.lstrip())
lst = d['data']['data']['list']

def num(v):
    try: return float(v)
    except: return 0.0

# 估算客单价 = 销售额指数 / 销量指数
rows = []
for it in lst:
    sale_idx = num(it.get('周期内销售额指数'))
    vol_idx = num(it.get('周期内销量指数'))
    aov = sale_idx / vol_idx if vol_idx else 0
    rows.append({
        'title': it.get('商品的标题', '')[:30],
        'brand': it.get('所属品牌名称') or '白牌',
        'shop': it.get('所属店铺名称', ''),
        'sale_idx': sale_idx,
        'vol_idx': vol_idx,
        'aov': aov,
        'year_sale': it.get('近1年销售额', ''),
        'year_sale_idx': num(it.get('近1年销售额指数')),
        'dashu': int(it.get('关联带货达人数') or 0),
        '视频数': int(it.get('关联带货视频数') or 0),
        '直播数': int(it.get('关联带货直播数') or 0),
        'views': int(it.get('周期内浏览量') or 0),
        'card_sale': num(it.get('周期内商品卡销售额指数')),
        'video_sale': num(it.get('周期内的视频销售额指数')),
        'live_sale': num(it.get('周期内直播销售额指数')),
        'comm': it.get('商品公开佣金', '0'),
    })

print('样本数:', len(rows))
print('=' * 100)
print('【头部TOP10 按近1年销售额指数】')
print('%-32s %-14s %9s %7s %6s %6s %6s' % ('商品', '品牌', '年销额指数', '估客单', '达人', '视频', '浏览'))
print('-' * 100)
for r in sorted(rows, key=lambda x: -x['year_sale_idx'])[:10]:
    print('%-32s %-14s %9.0f %7.1f %6d %6d %6d' % (
        r['title'], r['brand'][:12], r['year_sale_idx'], r['aov'], r['dashu'], r['视频数'], r['views']))

print()
print('=' * 100)
print('【流量来源结构 TOP12：商品卡(搜索) vs 视频 vs 直播】')
print('%-30s %-12s %7s %7s %7s %s' % ('商品', '品牌', '商品卡%', '视频%', '直播%', '主路径'))
print('-' * 100)
for r in sorted(rows, key=lambda x: -x['sale_idx'])[:12]:
    tot = r['card_sale'] + r['video_sale'] + r['live_sale']
    if not tot: continue
    c, v, l = r['card_sale']/tot*100, r['video_sale']/tot*100, r['live_sale']/tot*100
    path = '搜索卡' if c > 60 else ('视频带货' if v > 50 else ('直播带货' if l > 40 else '混合'))
    print('%-30s %-12s %6.0f%% %6.0f%% %6.0f%% %s' % (
        r['title'][:28], r['brand'][:10], c, v, l, path))

print()
print('=' * 100)
print('【品牌 vs 白牌 分布】')
brand_cnt = {}
for r in rows:
    k = '品牌' if r['brand'] != '白牌' else '白牌'
    brand_cnt[k] = brand_cnt.get(k, 0) + 1
print('品牌店:', brand_cnt.get('品牌', 0), '款 | 白牌店:', brand_cnt.get('白牌', 0), '款')
top20 = sorted(rows, key=lambda x: -x['year_sale_idx'])[:20]
btop = sum(1 for r in top20 if r['brand'] != '白牌')
print('TOP20中品牌店:', btop, '款 | 白牌店:', 20-btop, '款')

print()
print('=' * 100)
print('【白牌成功样本：近1年销售100w+ 且无品牌】')
for r in sorted([x for x in rows if x['brand']=='白牌'], key=lambda x: -x['year_sale_idx'])[:8]:
    print('%-32s 年销%-8s 估客单¥%.1f 达人%d 视频%d 直播%d 浏览%d' % (
        r['title'], r['year_sale'], r['aov'], r['dashu'], r['视频数'], r['直播数'], r['views']))
