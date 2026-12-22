# -*- coding: utf-8 -*-
"""技能包脚本冒烟测试：语法编译 + 关键函数存在性检查；不联网、不执行副作用、不写文件。
用法：python smoke_test.py
"""
import ast, os, sys

D = os.path.dirname(os.path.abspath(__file__))
CORE = {
    "core_cost_model.py": ["calc_single", "check_redlines", "volume_weight"],
    "temu_pricing_calculator.py": ["calc_full", "full_cost_scenario", "minimum_price", "judge"],
    "monthly_profit_target.py": ["dual_track_report"],
    "crossborder_jurisdiction.py": [],
    "crossborder_unit_economics.py": [],
    "feature_demand_validator.py": ["norm_signal", "validate"],
    "hpi_signal_scoring.py": ["bait_adjusted_cogs", "safety_gate", "score", "rank"],
}


def main():
    ok, fail = [], []
    for name, funcs in CORE.items():
        p = os.path.join(D, name)
        if not os.path.exists(p):
            fail.append((name, "文件缺失"))
            continue
        try:
            src = open(p, encoding="utf-8").read()
            tree = ast.parse(src, filename=name)
            defined = {n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
            missing = [f for f in funcs if f not in defined]
            if missing:
                fail.append((name, "缺函数 %s" % ",".join(missing)))
            else:
                ok.append(name)
        except Exception as e:
            fail.append((name, "%s: %s" % (type(e).__name__, e)))
    print("SMOKE OK  : %d/%d" % (len(ok), len(CORE)))
    if fail:
        print("SMOKE FAIL: %d" % len(fail))
        for n, e in fail:
            print("  -", n, e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
