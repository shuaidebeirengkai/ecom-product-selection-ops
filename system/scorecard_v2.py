# -*- coding: utf-8 -*-
"""评分卡 v2：硬门槛（单项淘汰）与 6 维加权分分开；缺失维度记 null，只在有数据维度上归一。
用法：python scorecard_v2.py [--demo]
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "rules.json"),
              os.path.join(os.path.dirname(HERE), "assets", "system", "rules.json"),
              os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "system", "rules.json")]
SYS = next((os.path.dirname(p) for p in CANDIDATES if os.path.exists(p)), HERE)
RULES = json.load(open(os.path.join(SYS, "rules.json"), encoding="utf-8"))
DIMS = RULES["scorecard_v2"]["dimensions"]


def hard_gates(gates):
    """gates: dict，True=通过，False=未过/未知；任一 False 直接淘汰。"""
    return all(gates.get(g, False) for g in ("G1", "G2", "G4"))


def score(dim_scores):
    """dim_scores: {维度名: 0~5 或 None}；返回 (总分0-100, 缺失维度列表)。"""
    num = den = 0.0
    missing = []
    for d in DIMS:
        name, w = d["name"], d["weight"]
        x = dim_scores.get(name)
        if x is None:
            missing.append(name)
            continue
        if not (0 <= x <= 5):
            raise ValueError("维度 %s 分数须在 0~5，实际 %s" % (name, x))
        num += w * x
        den += w
    total = round(num / den * 20, 1) if den > 0 else 0.0
    return total, missing


def evaluate(name, gates, dim_scores):
    if not hard_gates(gates):
        return {"name": name, "gated_out": True, "score": None, "missing": list(DIMS and [d["name"] for d in DIMS]), "conclusion": "不可做"}
    total, missing = score(dim_scores)
    return {"name": name, "gated_out": False, "score": total, "missing": missing, "conclusion": "待补证据" if missing else ("可做·放量" if total >= 75 else "可做·小单测款" if total >= 55 else "不可做")}


def demo():
    # 空跑校验：G0/G3/G4 未过（证据缺 URL、采购价 Assumed、压测贡献为负）→ 硬门槛直接淘汰
    r1 = evaluate("示例商品A（空跑校验）",
                  {"G1": True, "G2": True, "G4": False},
                  {"需求证据": 3, "竞争结构": 3, "利润质量": 0, "差异化空间": 5, "供应可行性": None, "季节与趋势": None})
    # 假想全门槛通过但缺 2 维的归一化校验
    r2 = evaluate("空跑校验（全门槛过、缺2维）",
                  {"G1": True, "G2": True, "G4": True},
                  {"需求证据": 3, "竞争结构": 3, "利润质量": 3, "差异化空间": 5, "供应可行性": None, "季节与趋势": None})
    for r in (r1, r2):
        print(json.dumps(r, ensure_ascii=False))
    assert r1["gated_out"] is True
    assert r2["score"] == 67.1 and len(r2["missing"]) == 2, r2
    return r1, r2


if __name__ == "__main__":
    if "--demo" in sys.argv or len(sys.argv) == 1:
        demo()
