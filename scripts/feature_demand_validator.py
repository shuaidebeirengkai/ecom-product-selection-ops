# -*- coding: utf-8 -*-
"""微创新功能三源需求验证器（v4.1，源自 zach-feature-demand-validator）。

规则：Review 信号 + 关键词信号 + 社区信号三源交叉；缺任一维写「未验证/待补充」，
不得把主观觉得合理当真实需求。不联网、不作 G0-G6 放行判断。
用法：python feature_demand_validator.py
"""
import sys


def norm_signal(review_quotes=0, keyword_volume=None, community_threads=0):
    """把三源原始观测转成 0/1/2 强度：0=无或缺失(None)，1=弱，2=强。"""
    r = None if review_quotes is None else (2 if review_quotes >= 3 else 1 if review_quotes >= 1 else 0)
    k = None if keyword_volume is None else (2 if keyword_volume >= 500 else 1 if keyword_volume >= 100 else 0)
    c = None if community_threads is None else (2 if community_threads >= 3 else 1 if community_threads >= 1 else 0)
    return {"review": r, "keyword": k, "community": c}


def validate(feature, signals, evidence=None):
    """三源交叉判定。返回 verdict / missing / reason。

    verdict 取值：真需求 / 弱需求 / 未验证 / 伪命题
    """
    evidence = evidence or {}
    missing = [k for k, v in signals.items() if v is None]
    present = [v for v in signals.values() if v is not None]
    if missing:
        return {
            "feature": feature, "signals": signals, "missing": missing,
            "verdict": "未验证",
            "reason": "缺 %s 维证据，按 G3 只能标「未验证/待补充」，不得作为主卖点" % "/".join(missing),
            "evidence": evidence,
        }
    if sum(present) == 0:
        return {"feature": feature, "signals": signals, "missing": [],
                "verdict": "伪命题", "reason": "三源均无用户提及，不得为该功能加成本", "evidence": evidence}
    strong = sum(1 for v in present if v == 2)
    if signals["review"] >= 1 and strong >= 2:
        verdict, reason = "真需求", "评论已提及且至少两源强信号，可进入改款与成本核算"
    elif signals["review"] >= 1 or strong >= 1:
        verdict, reason = "弱需求", "仅单源或弱信号，仅可做低成本附赠，不得抬采购价"
    else:
        verdict, reason = "伪命题", "信号过弱，不改款"
    return {"feature": feature, "signals": signals, "missing": [],
            "verdict": verdict, "reason": reason, "evidence": evidence}


def demo():
    cases = [
        ("加厚 16 丝（防撕裂）", norm_signal(review_quotes=7, keyword_volume=1200, community_threads=4),
         {"review": "they tear off the top too easily and they are extremely thin"}),
        ("双面网兜（猜测需求）", norm_signal(review_quotes=0, keyword_volume=0, community_threads=0), {}),
        ("自动收口（缺关键词证据）", norm_signal(review_quotes=2, keyword_volume=None, community_threads=1), {}),
    ]
    for feat, sig, ev in cases:
        r = validate(feat, sig, ev)
        print("%-22s %-6s %s" % (feat, r["verdict"], r["reason"]))
        if r["missing"]:
            print("   缺失维度：%s" % ", ".join(r["missing"]))
    return 0


if __name__ == "__main__":
    sys.exit(demo())
