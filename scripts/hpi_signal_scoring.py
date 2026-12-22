# -*- coding: utf-8 -*-
"""HPI 5D 信号排序器（v4.1，源自 Sorftime Seller Agent hpi-signal-scoring.md）。

仅用于通过 G1/G2/R 硬门槛后的候选连续排序，不替代 G0-G6，不输出统一结论四词。
含安全前置、评论数置信度惩罚、毛利率封顶、风险旗标与 1688 诱饵价修正。
用法：python hpi_signal_scoring.py
"""
import sys


def bait_adjusted_cogs(title_price, low=1.3, high=1.5):
    """1688 标题最低价 SKU 诱饵修正，仅初筛估计，必须询盘实价复核。"""
    return round(title_price * low, 2), round(title_price * high, 2)


def safety_gate(star_rating=None, title="", known_brand=False):
    """安全前置：命中返回剔除原因，否则 None。"""
    banned = ("food", "pet food", "supplement", "medical", "baby food", "食品", "补剂", "药品", "婴幼食品")
    if star_rating is not None and star_rating < 3.8:
        return "星级 <3.8"
    if any(w in title.lower() for w in banned):
        return "标题含食品/补剂/医疗/婴幼食品等高合规品类"
    if known_brand:
        return "已知大牌"
    return None


def review_confidence(reviews):
    if reviews < 5:
        return 0.5
    if reviews <= 10:
        return 0.7
    if reviews <= 20:
        return 0.85
    return 1.0


def score(item):
    """输入 dict，返回 HPI 0-100 与风险旗标；缺字段记 None 不猜测。"""
    excluded = safety_gate(item.get("star_rating"), item.get("title", ""), item.get("known_brand", False))
    if excluded:
        return {"asin": item.get("asin"), "excluded": excluded, "hpi": None, "flags": []}

    organic = item.get("organic_share")
    if organic is None:
        a = None
    else:
        a = 1.0 if organic > 0.60 else 0.7 if organic >= 0.30 else 0.4 if organic >= 0.10 else 0.1

    reviews = item.get("reviews")
    monthly_sales = item.get("monthly_sales")
    if reviews is None or monthly_sales is None:
        b = None
    else:
        b = min(monthly_sales / (reviews + 1), 25.0) / 25.0 * review_confidence(reviews)

    trend = item.get("price_trend")  # "stable"/"rising"/"slight_decline"/"significant_decline"
    margin = item.get("margin")
    if trend is None:
        p = None
    else:
        p = {"stable": 1.0, "rising": 1.0, "slight_decline": 0.6, "significant_decline": 0.2}.get(trend)
        if margin is not None and margin < 0.20:
            p = min(p, 0.3) if p is not None else 0.3

    g = item.get("sales_trend")  # "accelerating"/"steady"/"flat"/"declining"
    if g is None:
        s = None
    elif item.get("new_product_months"):
        s = min(monthly_sales / (item["new_product_months"] * 300.0), 1.0)
    else:
        s = {"accelerating": 1.0, "steady": 0.7, "flat": 0.3, "declining": 0.1}.get(g)

    m = item.get("bsr_trend")  # "climbed_gt50"/"slow_climb"/"stable"/"falling"
    bsr = None if m is None else {"climbed_gt50": 1.0, "slow_climb": 0.7, "stable": 0.3, "falling": 0.1}.get(m)

    parts = [a, b, p, s, bsr]
    known = [x for x in parts if x is not None]
    # 5 维等权 20%，只有 5 维齐备才给完整 0-100 HPI；缺维只给 partial_sum 并标 missing_dims
    hpi = round(20.0 * sum(known), 2) if len(known) == 5 else None

    flags = []
    if reviews is not None and reviews < 5:
        flags.append("LOW_CONFIDENCE")
    if margin is not None and margin < 0.20:
        flags.append("LOW_MARGIN")
    if item.get("amz_owned_share", 0) > 0.50:
        flags.append("AMZ_TRAP")
    if item.get("top3_brand_share", 0) > 0.60:
        flags.append("BRAND_MONOPOLY")
    if item.get("defect_keyword_hits", 0) >= 3:
        flags.append("REVIEW_RED_FLAG")
    return {"asin": item.get("asin"), "excluded": None, "hpi": hpi,
            "missing_dims": 5 - len(known), "partial_sum": round(20.0 * sum(known), 2) if known else None,
            "flags": flags}


def rank(items):
    """全排序：HPI 完整者在前，缺维者按 partial_sum 置后并标 partial。"""
    out = [score(i) for i in items]
    out = [r for r in out if not r["excluded"]]
    return sorted(out, key=lambda r: (r["hpi"] is not None, r["hpi"] if r["hpi"] is not None else r["partial_sum"] or 0), reverse=True)


def demo():
    items = [
        {"asin": "A", "star_rating": 4.6, "title": "yoga mat", "organic_share": 0.72,
         "reviews": 13, "monthly_sales": 106, "price_trend": "stable", "margin": 0.38,
         "sales_trend": "steady", "bsr_trend": "climbed_gt50", "top3_brand_share": 0.25},
        {"asin": "B", "star_rating": 4.4, "title": "generic sample B", "organic_share": 0.45,
         "reviews": 400, "monthly_sales": 3000, "price_trend": "significant_decline", "margin": 0.15,
         "sales_trend": "flat", "bsr_trend": "stable", "defect_keyword_hits": 4},
        {"asin": "C", "star_rating": 3.5, "title": "cheap case"},
    ]
    for r in rank(items):
        print(r)
    print("1688 标题价 ¥1.00 → 诱饵修正区间", bait_adjusted_cogs(1.00))
    return 0


if __name__ == "__main__":
    sys.exit(demo())
