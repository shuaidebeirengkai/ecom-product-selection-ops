# -*- coding: utf-8 -*-
"""资产自检：版本号唯一、HTML 闭合、章节顺序、脚本清单、四处 MD5、JSON 有效、测试通过、隔离基线。
用法：python system/verify_assets.py
刷新基线（仅在明确授权体系维护时）：python system/verify_assets.py --refresh-baseline
"""
import os, re, json, hashlib, subprocess, sys

BASE = r"C:\Users\Mayn\WorkBuddy\2026-12-21-10-09-24"
SYS = os.path.join(BASE, "system")
SKILL = r"C:\Users\Mayn\.workbuddy\skills\ecom-product-selection-ops"
REPO = os.path.join(BASE, "ecom-product-selection-ops-repo")
VER = json.load(open(os.path.join(SYS, "rules.json"), encoding="utf-8"))["version"]
CHECKS = []


def ck(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print("%-46s %s %s" % (name, "PASS" if ok else "FAIL", detail))


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest().upper() if os.path.exists(p) else None


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


htmls = ["电商运营学习手册.html", "选品能力与技能沉淀_考核包.html", "证据与决策台账.html"]
BASELINE = os.path.join(SYS, "isolation_baseline.json")


def protected_files():
    """受保护底层文件清单：路径标记 -> SHA256；不含个人桌面与历史快照。"""
    out = {}
    for tag, root in (("SKILL", SKILL), ("SYS", SYS), ("REPO", REPO)):
        for dp, dn, fn in os.walk(root):
            if ".git" in dp or "snapshots" in dp:
                continue
            for f in sorted(fn):
                p = os.path.join(dp, f)
                if p == BASELINE:
                    continue
                rel = os.path.relpath(p, root).replace(os.sep, "/")
                out["%s:%s" % (tag, rel)] = sha256(p)
    for name in htmls:
        p = os.path.join(BASE, name)
        if os.path.exists(p):
            out["BASE:" + name] = sha256(p)
    return out


def main():
    if "--refresh-baseline" in sys.argv:
        data = {
            "version": VER,
            "purpose": "选品/核价隔离基线：仅含底层路径与SHA256，不含任何具体商品数据",
            "scope": "SKILL / SYS(不含 snapshots 与基线自身) / REPO / BASE 三份 HTML",
            "file_count": len(protected_files()),
            "files": protected_files(),
        }
        with open(BASELINE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, sort_keys=True)
        print("BASELINE REFRESHED: %s (%d files)" % (BASELINE, data["file_count"]))
        return 0

    # 1 JSON 有效
    for f in ("rules.json", "evidence_ledger.json", "cases.json", "decisions.json", "changelog.json"):
        try:
            json.load(open(os.path.join(SYS, f), encoding="utf-8"))
            ck("JSON 有效 " + f, True)
        except Exception as e:
            ck("JSON 有效 " + f, False, str(e))

    # 2 三份 HTML
    for name in htmls:
        p = os.path.join(BASE, name)
        s = open(p, encoding="utf-8").read()
        bal = all(len(re.findall(r"<%s(?:\s|>)" % t, s)) == s.count("</%s>" % t) for t in ("tr", "td", "th", "b", "code", "span", "section", "details", "p", "div", "table"))
        ck("HTML 标签闭合 " + name, bal, "tr=%d/%d td=%d/%d" % (s.count("<tr"), s.count("</tr>"), s.count("<td"), s.count("</td>")))
        ck("无字面 \\n " + name, "\\n" not in s)
        ck("版本号唯一 v%s " % VER + name, ("版本 v%s" % VER) in s and not re.search(r"版本 v(?!%s)\d" % re.escape(VER), s))
    h = open(os.path.join(BASE, htmls[0]), encoding="utf-8").read()
    ids = [int(x) for x in re.findall(r'<section id="s(\d+)"', h)]
    ck("章节顺序 0..14", ids == list(range(15)), str(ids))
    ck("v3.x 铁律已迁回正文", all(k in h for k in ("放行三关", "保底预期值", "F_norm", "可做·小单测款", "待补证据", "evidence_id")))
    ck("禁用词表已统一", "<td><b>谨慎可做</b></td>" not in h and "<td><b>TEST_ONLY</b></td>" not in h and "可做·放量" in h)

    # 3 四处手册 MD5 一致（工作区 / 技能包 / 仓库镜像 / 仓库根，不含个人桌面副本）
    targets = [os.path.join(BASE, htmls[0]), os.path.join(SKILL, "assets", htmls[0]),
               os.path.join(REPO, "assets", htmls[0]), os.path.join(REPO, htmls[0])]
    digests = [md5(p) for p in targets]
    ck("手册四处 MD5 一致", all(d and d == digests[0] for d in digests), " ".join(str(d)[:8] for d in digests))

    # 4 脚本资产
    sdir = os.path.join(SKILL, "scripts")
    fs = sorted(f for f in os.listdir(sdir) if f.endswith(".py"))
    core = ["core_cost_model.py", "temu_pricing_calculator.py", "monthly_profit_target.py",
            "crossborder_jurisdiction.py", "crossborder_unit_economics.py", "scorecard_v2.py",
            "smoke_test.py", "feature_demand_validator.py", "hpi_signal_scoring.py",
            "build_system.py", "verify_assets.py"]
    ck("核心脚本 + smoke test 在技能包", all(f in fs for f in core), "共 %d 个 .py" % len(fs))
    pack = open(os.path.join(BASE, htmls[1]), encoding="utf-8").read()
    ck("考核包脚本清单目录生成", ("共 %d 个 .py" % len(fs)) in pack)
    r = subprocess.run([sys.executable, os.path.join(sdir, "smoke_test.py")], capture_output=True, text=True)
    ck("脚本冒烟测试", r.returncode == 0, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "")
    r2 = subprocess.run([sys.executable, os.path.join(SYS, "scorecard_v2.py")], capture_output=True, text=True)
    ck("评分卡 v2 空跑校验", r2.returncode == 0, "归一化与门槛分离")

    # 5 证据与校准纪律
    ev = json.load(open(os.path.join(SYS, "evidence_ledger.json"), encoding="utf-8"))
    no_url = [x["evidence_id"] for x in ev["records"] if not x["source_url"] and x["data_level"] != "Assumed"]
    ck("无 URL 必为 Assumed", not no_url, str(no_url))
    dec = json.load(open(os.path.join(SYS, "decisions.json"), encoding="utf-8"))
    ck("校准样本不足时不重拟权重", dec["calibration"]["samples_with_actual"] < 5 and not dec["calibration"]["reweight_allowed"])

    # 6 商品隔离与缺陷修复（v4.2）
    cases = json.load(open(os.path.join(SYS, "cases.json"), encoding="utf-8"))
    ck("案例库默认空（无具体商品）", cases == [])
    ck("决策记录默认空（无具体商品）", not dec["adr"] and not dec["experiment_cards"] and not dec["backfill_ledger"])
    eids = [x["evidence_id"] for x in ev["records"]]
    ck("证据 ID 唯一", len(eids) == len(set(eids)), "%d 条" % len(eids))
    ck("证据无具体商品前台快照", not any(re.search(r"temu\.com/mx-en/|thieve\.co/products", x["source_url"] or "") for x in ev["records"]))
    cl_all = json.load(open(os.path.join(SYS, "changelog.json"), encoding="utf-8"))
    ck("日志仅保留体系问题与规则版本", all(str(x["version"]).startswith("4.") for x in cl_all),
       ",".join(str(x["version"]) for x in cl_all))
    rl = json.load(open(os.path.join(SYS, "rules.json"), encoding="utf-8"))
    rl_s = json.dumps(rl, ensure_ascii=False)
    ck("规则层无商品假设", "H-02" not in rl_s and "v3.15" not in rl_s)
    ck("隔离纪律已入规则层", any(x["id"] == "C-07" for x in rl["rule_layers"][0]["items"]))
    leg = open(os.path.join(SYS, "legacy_rules.html"), encoding="utf-8").read()
    ck("历史规则正文已脱敏", not any(k in leg for k in ("已验证案例：", "已查证品类结论", "踩雷案例库")))

    # 7 商品残留全量复扫（底层三目录 + 三份 HTML；排除自检关键词表自身）
    kw = ["化妆刷", "数据线", "宠物梳毛", "防猫抓", "对齐尺", "导向尺", "雨伞袋",
          "草球", "亚克力", "棘轮", "空气炸锅", "量勺", "量杯", "漏食球", "弹力球",
          "宠有引力", "魅丝蔻", "MSQ", "OPM", "FURminator", "tshirt_ruler",
          "petbrush", "pet_toy", "umbrella bag", "便携榨汁杯", "手动打蛋器"]
    hits = []
    def scan_file(p):
        if os.path.basename(p) == "verify_assets.py":
            return
        try:
            txt = open(p, encoding="utf-8").read()
        except Exception:
            return
        found = [k for k in kw if k in txt]
        if found:
            hits.append("%s:%s" % (os.path.relpath(p, BASE), ",".join(found)))
    for rt in (SKILL, SYS, REPO):
        for dp, dn, fn in os.walk(rt):
            if ".git" in dp or "snapshots" in dp:
                continue
            for f in fn:
                if os.path.splitext(f)[1].lower() not in (".py", ".md", ".json", ".html", ".txt"):
                    continue
                scan_file(os.path.join(dp, f))
    for name in htmls:
        scan_file(os.path.join(BASE, name))
    ck("底层无具体商品残留", not hits, "; ".join(hits[:6]))

    # 8 隔离基线一致（底层任何写入、新增或缺失都会触发 FAIL）
    if not os.path.exists(BASELINE):
        ck("隔离基线一致（0 写入）", False, "基线文件缺失，需 --refresh-baseline")
    else:
        base_data = json.load(open(BASELINE, encoding="utf-8"))
        cur = protected_files()
        old = base_data.get("files", {})
        diff = sorted((set(cur) ^ set(old)) | {k for k in set(cur) & set(old) if cur[k] != old[k]})
        ck("隔离基线一致（0 写入）", not diff, "差异 %d 项: %s" % (len(diff), ", ".join(diff[:4])))

    # 9 全托管核价口径防回潮：收入必须是核定供货价，禁止前台×45%反推
    f6 = open(os.path.join(SYS, "formulas.md"), encoding="utf-8").read()
    r13 = open(os.path.join(SKILL, "references", "13-temu-pricing.md"), encoding="utf-8").read()
    calc = open(os.path.join(SKILL, "scripts", "temu_pricing_calculator.py"), encoding="utf-8").read()
    ok_caliber = ("核定供货价" in f6 and "禁止用于反推供货价" in f6 and
                  "禁止用前台价乘 45%" in r13 and "supply_price_cny" in calc and
                  "待补核定供货价" in calc)
    ck("全托管核价以核定供货价为输入", ok_caliber, "废止前台×45%反推")

    print("\n合计 %d/%d 通过" % (sum(1 for _, ok, _ in CHECKS if ok), len(CHECKS)))
    return 0 if all(ok for _, ok, _ in CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
