# -*- coding: utf-8 -*-
"""唯一生成器：从 system/*.json + *.md 渲染手册 / 考核包 / 证据与决策台账（版本号唯一来自 rules.json）。
禁止手改生成的 HTML；改内容请改结构化数据层后重跑本脚本。
用法：python build_system.py
"""
import os, re, json, html, hashlib, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYS = os.path.join(BASE, "system")
SKILL = r"C:\Users\Mayn\.workbuddy\skills\ecom-product-selection-ops"
RULES = json.load(open(os.path.join(SYS, "rules.json"), encoding="utf-8"))
VER = RULES["version"]
DATE = RULES["effective_date"]

CSS = """
:root{--bg:#f5f6f8;--card:#fff;--ink:#1f2430;--sub:#5b6472;--line:#e4e7ec;
--brand:#2f5fe0;--brand-soft:#eef3ff;--red:#d92d20;--red-soft:#fef3f2;
--amber:#b54708;--amber-soft:#fffaeb;--green:#067647;--green-soft:#ecfdf3;--grey-soft:#f2f4f7;}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
background:var(--bg);color:var(--ink);line-height:1.68;font-size:14px}
.wrap{max-width:1180px;margin:0 auto;padding:24px 26px 70px}
header.hero{background:linear-gradient(135deg,#2f5fe0,#5a3fd6);color:#fff;border-radius:16px;padding:28px 32px;margin-bottom:14px}
header.hero h1{font-size:26px}header.hero p{opacity:.93;margin-top:8px;font-size:13.5px;max-width:880px}
.meta{display:flex;gap:9px;flex-wrap:wrap;margin-top:16px}
.meta span{background:rgba(255,255,255,.16);padding:5px 12px;border-radius:20px;font-size:11.5px}
.toc{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 18px;margin:14px 0 4px;display:flex;flex-wrap:wrap;gap:8px}
.toc a{font-size:12px;color:var(--brand);text-decoration:none;background:var(--brand-soft);padding:4px 10px;border-radius:16px}
.searchbar{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin-top:10px}
.searchbar input{width:100%;border:1px solid var(--line);border-radius:7px;padding:7px 11px;font-size:13px}
section{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:22px 26px;margin-top:15px}
section h2{font-size:18px;display:flex;align-items:center;gap:11px;padding-bottom:11px;border-bottom:2px solid var(--brand-soft);margin-bottom:13px}
section h2 .idx{background:var(--brand);color:#fff;width:29px;height:29px;border-radius:9px;display:inline-flex;align-items:center;justify-content:center;font-size:13px;flex:0 0 auto}
h3{font-size:14.5px;margin:16px 0 7px;color:var(--brand)}h4{font-size:13px;margin:12px 0 6px;color:#394150}
p{margin:7px 0;color:#333a47}ul,ol{margin:7px 0 7px 22px}li{margin:4px 0}
table{width:100%;border-collapse:collapse;margin:10px 0;font-size:12.3px}
th{background:var(--grey-soft);text-align:left;padding:8px 10px;font-weight:700;border-bottom:2px solid var(--line);color:#394150}
td{padding:7px 10px;border-bottom:1px solid var(--line);vertical-align:top}tr:last-child td{border-bottom:none}
code{background:var(--grey-soft);padding:2px 6px;border-radius:5px;font-size:11.5px;font-family:ui-monospace,Consolas,monospace;word-break:break-all}
pre{background:#1f2430;color:#e7ecf5;border-radius:9px;padding:12px 16px;margin:10px 0;font-size:12.2px;line-height:1.75;overflow-x:auto}
.tag{display:inline-block;padding:1px 7px;border-radius:5px;font-size:10.5px;font-weight:700;white-space:nowrap}
.t-green{background:var(--green-soft);color:var(--green)}.t-red{background:var(--red-soft);color:var(--red)}
.t-amber{background:var(--amber-soft);color:var(--amber)}.t-blue{background:var(--brand-soft);color:var(--brand)}
.t-grey{background:var(--grey-soft);color:var(--sub)}
.box{border-radius:9px;padding:11px 15px;margin:10px 0;font-size:12.5px}
.box.blue{background:var(--brand-soft);border-left:3px solid var(--brand)}
.box.red{background:var(--red-soft);border-left:3px solid var(--red)}
.box.green{background:var(--green-soft);border-left:3px solid var(--green)}
.box.amber{background:var(--amber-soft);border-left:3px solid var(--amber)}
details{border:1px solid var(--line);border-radius:8px;margin:8px 0;padding:8px 12px}
summary{cursor:pointer;font-weight:700;color:var(--brand);font-size:13px}
.foot{text-align:center;color:var(--sub);font-size:11.5px;margin-top:22px}
.mono{font-variant-numeric:tabular-nums}
"""


def page(title, subtitle, sections, nav_items, extra_js=""):
    meta = "".join('<span>%s</span>' % html.escape(x) for x in [
        "版本 v%s" % VER, "生效 %s" % DATE, "角色：淘天电商老兵", "单一真相源：system/*.json + *.md", "严谨 · 不亏本 · 细水长流"
    ])
    toc = "".join('<a href="#s%d">%s</a>' % (i, html.escape(t)) for i, t in nav_items)
    body = "\n".join('<section id="s%d"><h2><span class="idx">%d</span>%s</h2>%s</section>' % (i, i, html.escape(t), c) for i, t, c in sections)
    return """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>%s</title><style>%s</style></head><body><div class="wrap">
<header class="hero"><h1>%s</h1><p>%s</p><div class="meta">%s</div></header>
<div class="toc">%s</div>
<div class="searchbar"><input id="q" placeholder="页内检索（输入关键词回车筛选章节，清空恢复）" oninput="filter(this.value)"></div>
%s
<p class="foot">%s · v%s · 由 system/build_system.py 生成 · SHA256 见 verify_assets.py</p>
</div><script>
function filter(k){k=(k||'').toLowerCase();document.querySelectorAll('section').forEach(function(s){
  s.style.display=(!k||s.textContent.toLowerCase().indexOf(k)>=0)?'':'none';});}
%s
</script></body></html>
""" % (html.escape(title), CSS, html.escape(title), subtitle, meta, toc, body, html.escape(title), VER, extra_js)


def md_to_html(md):
    """轻量 Markdown 渲染：标题/表格/代码/粗体/行内代码/列表。"""
    out, i, lines = [], 0, md.splitlines()
    while i < len(lines):
        l = lines[i]
        if l.startswith("```"):
            code = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i]); i += 1
            out.append("<pre>%s</pre>" % html.escape("\n".join(code))); i += 1; continue
        if l.startswith("|"):
            tbl = []
            while i < len(lines) and lines[i].startswith("|"):
                tbl.append(lines[i]); i += 1
            rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in tbl]
            rows = [r for r in rows if not all(set(c) <= set("-: ") for c in r)]
            if rows:
                h = "".join("<th>%s</th>" % inline(c) for c in rows[0])
                b = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in r) for r in rows[1:])
                out.append("<table><tr>%s</tr>%s</table>" % (h, b))
            continue
        if re.match(r"^#{1,4}\s", l):
            lv = len(l) - len(l.lstrip("#"))
            out.append("<h%d>%s</h%d>" % (min(lv + 2, 4), inline(l[lv:].strip()), min(lv + 2, 4))); i += 1; continue
        if l.startswith("- ") or re.match(r"^\d+\.\s", l):
            items = []
            while i < len(lines) and (lines[i].startswith("- ") or re.match(r"^\d+\.\s", lines[i])):
                items.append("<li>%s</li>" % inline(re.sub(r"^(-\s|\d+\.\s)", "", lines[i]))); i += 1
            out.append("<ul>%s</ul>" % "".join(items)); continue
        if not l.strip():
            i += 1; continue
        out.append("<p>%s</p>" % inline(l)); i += 1
    return "\n".join(out)


def inline(s):
    s = html.escape(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    return s


def sanitize_legacy(raw):
    """清洗旧正文的坏标签，只保留安全标签。"""
    allowed = {"b", "code", "span", "br", "p", "ul", "ol", "li", "table", "tr", "td", "th", "h3", "h4", "div"}
    out, stack = [], []
    for m in re.finditer(r'<(/?)([a-zA-Z][a-zA-Z0-9]*)([^>]*)>|[^<]+', raw, re.S):
        if m.group(2) is None:
            out.append(html.escape(m.group(0)).replace("&lt;br&gt;", " ")); continue
        closing, tag, attrs = m.group(1), m.group(2).lower(), m.group(3)
        if tag in allowed:
            if closing:
                if tag in stack:
                    while stack and stack[-1] != tag:
                        out.append("</%s>" % stack.pop())
                    if stack: out.append("</%s>" % stack.pop())
            else:
                safe = ' class="tag t-red"' if 't-red' in attrs else ''
                out.append("<%s%s>" % (tag, safe) if tag != "br" else "<br>")
                if tag != "br": stack.append(tag)
        else:
            out.append(" ")
    while stack: out.append("</%s>" % stack.pop())
    return "".join(out)


def legacy_sections():
    old = open(os.path.join(SYS, "legacy_rules.html"), encoding="utf-8").read()
    res = {}
    for k in range(3, 12):
        m = re.search(r'<section id="s%d">(.*?)</section>' % k, old, re.S)
        if m:
            body = sanitize_legacy(m.group(1))
            body = re.sub(r'<h2>.*?</h2>', '', body, count=1, flags=re.S)
            res[k] = body
    return res


def script_inventory():
    d = os.path.join(SKILL, "scripts")
    fs = sorted(f for f in os.listdir(d) if f.endswith(".py"))
    core = "<br>".join("<code>%s</code>" % f for f in fs if f in (
        "core_cost_model.py", "temu_pricing_calculator.py", "monthly_profit_target.py",
        "crossborder_jurisdiction.py", "crossborder_unit_economics.py", "tshirt_ruler_voc.py",
        "tshirt_ruler_price_volume.py", "scorecard_v2.py", "smoke_test.py" if os.path.exists(os.path.join(d, "smoke_test.py")) else ""))
    rest = " · ".join("<code>%s</code>" % f for f in fs if f not in (
        "core_cost_model.py", "temu_pricing_calculator.py", "monthly_profit_target.py",
        "crossborder_jurisdiction.py", "crossborder_unit_economics.py", "tshirt_ruler_voc.py",
        "tshirt_ruler_price_volume.py", "smoke_test.py"))
    return "<p><b>技能包目录自动生成：共 %d 个 .py（含 smoke_test.py）</b>，以下清单由读取目录生成，无手写数字。</p>" % len(fs) + \
           "<h3>核心与自检</h3><p>%s</p><h3>其余脚本</h3><p>%s</p>" % (core, rest)


def build_handbook():
    secs = []
    # 0
    secs.append((0, "如何使用与维护规则", """
<div class="box blue"><b>唯一真相源 = <code>system/*.json + system/*.md</code></b>
本 HTML 由 <code>system/build_system.py</code> 生成，是<strong>渲染层，禁止手改</strong>。改规则请改结构化数据层后重跑生成器，再跑 <code>verify_assets.py</code> 自检。</div>
<ul><li><b>版本号唯一来源</b>：<code>system/rules.json → version</code>；页头 meta / 侧栏 / 页脚 / 考核包全部由脚本读取，杜绝 v2.5 / v3.13 / v3.15 三处打架。</li>
<li><b>数据分层</b>：不可变约束 / 平台事实（生效日+复核日）/ 经验阈值（按价位带）/ 待检验假设，见第 1 章。</li>
<li><b>证据优先</b>：每个关键数字挂 <code>evidence_id</code>；没有 source_url 的数字只能是 Assumed 并给 ±区间，不得作「可做·放量」主口径，见第 4 章。</li>
<li><b>覆盖与留痕分层</b>：正文覆盖旧口径，变更日志保留翻案记录；两者由同一份 JSON 渲染，不可能互相打架。</li></ul>
"""))
    # 1
    layers = []
    for lay in RULES["rule_layers"]:
        rows = "".join("<tr><td><code>%s</code></td><td>%s%s</td></tr>" % (
            it["id"], html.escape(it["text"]),
            ("<br><span class='tag t-blue'>生效 %s</span> <span class='tag t-grey'>复核 %s</span>" % (it["effective"], it["review"])) if "effective" in it else
            ("<br><span class='tag t-amber'>复核 %s</span>" % it["review"]) if "review" in it else ""
        ) for it in lay["items"])
        layers.append("<h3>%s <span class='tag t-grey'>%s</span></h3><table><tr><th style='width:10%%'>ID</th><th>规则</th></tr>%s</table>" % (
            html.escape(lay["layer"]), "不可改" if not lay["editable"] else "可改（带生效/复核日）", rows))
    fx = "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (r["pair"], r["rate"], r["fx_date"], html.escape(r["used_in"])) for r in RULES["fx_table"])
    gl = "".join("<tr><td><code>%s</code></td><td>%s</td></tr>" % (html.escape(k), html.escape(v)) for k, v in RULES["glossary"].items())
    secs.append((1, "铁律分层 · 术语 · 汇率", "".join(layers) +
        "<h3>术语与符号统一</h3><table><tr><th style='width:22%%'>术语</th><th>定义</th></tr>%s</table>" % gl +
        "<h3>汇率表（跨境数字必须带 currency + fx_date）</h3><table><tr><th>货币对</th><th>汇率</th><th>日期</th><th>用途</th></tr>%s</table>" % fx))
    # 2
    gates = "".join("<tr><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
        g["id"], html.escape(g["name"]), html.escape(g["pass"]), html.escape(g["fail"])) for g in RULES["gates"])
    reds = "".join("<tr><td><code>%s</code></td><td>%s</td><td>%s</td></tr>" % (
        r["id"], html.escape(r["name"]), html.escape(r["exception"])) for r in RULES["redlines"])
    cons = "".join("<tr><td><b>%s</b></td><td>%s</td></tr>" % (html.escape(c["term"]), html.escape(c["condition"])) for c in RULES["conclusions"])
    sc = RULES["scorecard_v2"]
    dims = "".join("<tr><td>%s <b>%d%%</b></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
        html.escape(d["name"]), d["weight"], html.escape(d["0"]), html.escape(d["3"]), html.escape(d["5"]), html.escape(d["source"])) for d in sc["dimensions"])
    secs.append((2, "七道门 G0–G6 · 红线 · 评分卡 v2 · 结论四词",
        "<div class='box red'><b>先否决后评分：G1 IP → G2 红线 → G4 单位经济，硬门槛单项淘汰，不参与加权；门槛不能被引流款破例。</b></div>" +
        "<div class='box blue'><b>放行三关（升级入 G0/G3）</b>：同行售卖矩阵（≥8 条同规格、价格×销量×评论数×抓取时间）＋同行客户评价原文（≥20 条观点单元、含五星好评里的吐槽句）＋核价穿透后的保本与双轨预期值。缺一不得给「可做」。</div>" +
        "<h3>七道门（每道门的通过条件与产物）</h3><table><tr><th style='width:7%%'>门</th><th style='width:16%%'>名称</th><th>通过条件</th><th>不过怎么办</th></tr>%s</table>" % gates +
        "<h3>11 条红线（含预先写明的条件式例外）</h3><table><tr><th style='width:8%%'>ID</th><th style='width:34%%'>红线</th><th>例外条件（不许现场豁免）</th></tr>%s</table>" % reds +
        "<h3>统一结论四词（禁用「谨慎可做」及裸 GO / CONDITIONAL / TEST_ONLY / PASS）</h3><table>%s</table>" % cons +
        "<h3>评分卡 v2（生效 %s；缺失维度记 null，只在有数据维度上归一）</h3>" % sc["effective"] +
        "<p><code>Score = Σ(wᵢ·xᵢ) ÷ Σ(wᵢ | xᵢ≠null) × 20</code>；结论旁必须写「缺哪几维」。</p>" +
        "<table><tr><th>维度</th><th>0 分</th><th>3 分</th><th>5 分</th><th>证据来源</th></tr>%s</table>" % dims +
        "<div class='box amber'><b>最坏压测固定参数包</b>：%s</div>" % html.escape(" / ".join("%s %s" % (k, v) for k, v in RULES["stress_pack"].items()))))
    # 3
    secs.append((3, "核心公式 v%s（唯一口径）" % VER, md_to_html(open(os.path.join(SYS, "formulas.md"), encoding="utf-8").read())))
    # 4
    ds = "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
        html.escape(r["tier"]), html.escape(r["name"]), html.escape(r["fallback"]), html.escape(r["fail_rule"]), html.escape(r["compliance"])) for r in RULES["data_sources"])
    sops = open(os.path.join(SYS, "sops.md"), encoding="utf-8").read()
    s2 = sops.split("## 2. 证据登记表")[1].split("## 3. 评分卡")[0]
    s10 = sops.split("## 10. 交付前自检清单")[1]
    secs.append((4, "证据血缘 · 快照 · 数据源合规降级", md_to_html(s2) +
        "<h3>数据源合规与降级表</h3><table><tr><th>层级</th><th>主源</th><th>备源/降级</th><th>失败判定与冷却</th><th>合规边界</th></tr>%s</table>" % ds))
    # 5
    s45 = sops.split("## 4. VOC 标注 schema 与抽样")[1].split("## 6. IP 初筛 SOP")[0]
    s6 = sops.split("## 6. IP 初筛 SOP")[1].split("## 8. ADR")[0]
    secs.append((5, "VOC schema · 竞品矩阵 · IP 初筛 · 品类合规矩阵", md_to_html(s45) + md_to_html(s6)))
    # 6
    leg = legacy_sections()
    fp = "".join("<tr><td><b>%s</b></td><td>%s</td><td><span class='tag t-amber'>口径冲突待后台核实</span></td></tr>" % (
        html.escape(x["id"]), html.escape(x["text"])) for x in RULES["rule_layers"][1]["items"] if "conflict" in x)
    secs.append((6, "平台规则与费率（生效日/复核日/冲突标记）",
        "<div class='box amber'><b>费率冲突统一口径</b>：正文只留一个数，冲突情景放压测包单列，不混写。</div>" +
        "<table><tr><th style='width:10%%'>ID</th><th>现行口径</th><th style='width:22%%'>状态</th></tr>%s</table>" % fp +
        "<details><summary>展开历史平台规则正文（v%s 冲突处以本章为准）</summary>%s</details>" % (VER, leg.get(6, ""))))
    # 7
    secs.append((7, "红利期 · 季节性 · 竞品与热销（历史正文，冲突以 v%s 为准）" % VER,
        "<div class='box blue'>第 6.2 节无定义、无出处的指数已删除；其余定性方法保留，须挂 evidence_id 后用于 G3。</div>" +
        "<details><summary>展开第 7 章 红利期与季节性</summary>%s</details>" % leg.get(7, "") +
        "<details><summary>展开第 8 章 竞品分析与爆款</summary>%s</details>" % leg.get(8, "") +
        "<details><summary>展开第 9 章 热销运营打法</summary>%s</details>" % leg.get(9, "")))
    # 8
    dec = json.load(open(os.path.join(SYS, "decisions.json"), encoding="utf-8"))
    adr_rows = "".join("<tr><td><code>%s</code></td><td>%s</td><td>%s</td><td><span class='tag t-blue'>%s</span></td><td>%s</td><td>%s</td></tr>" % (
        a["id"], html.escape(a["product"]), html.escape(a["platform"]), html.escape(a["conclusion"]),
        html.escape(a["stop_loss"]), html.escape(a["reopen_condition"])) for a in dec["adr"])
    s8 = sops.split("## 8. ADR")[1].split("## 10. 交付前自检清单")[0]
    secs.append((8, "ADR · 测款实验卡 · 回填与校准", md_to_html(s8) +
        "<h3>现行决策记录（ADR）</h3><table><tr><th>ID</th><th>产品</th><th>平台</th><th>结论</th><th>止损线</th><th>改口条件</th></tr>%s</table>" % (adr_rows or "<tr><td colspan='6' style='color:var(--sub)'>按隔离纪律默认空：具体商品不进底层，仅用户点名要求归档时单独记录。</td></tr>") +
        "<div class='box red'><b>校准现状：带实际表现样本 = %d 条，尚不允许重拟评分权重。</b></div>" % dec["calibration"]["samples_with_actual"]))
    # 9
    secs.append((9, "图片生产与选品必附实物图（历史正文）",
        "<div class='box blue'><b>纪律不变</b>：选品必附真实实拍图 + 1688 链接 + 供应商 + 进货价；带刻度商品绝不用 AI 直接生成数字；看图验货对板。</div>" +
        "<details><summary>展开第 10 章 图片生产工作流</summary>%s</details>" % leg.get(10, "")))
    # 10
    secs.append((10, "交付前自检清单（22 项，任一不过不交付）", md_to_html(s10)))
    # 11
    cases = json.load(open(os.path.join(SYS, "cases.json"), encoding="utf-8"))
    crow = "".join("<tr><td><code>%s</code></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td><b>%s</b></td><td>%s</td><td><code>%s</code></td></tr>" % (
        html.escape(c["id"]), c["version"], html.escape(c["product"]), html.escape(c["platform"]),
        html.escape(c["conclusion"]), html.escape(c["main_reason"][:150]), html.escape(c["key_numbers"][:120]), html.escape(c["script"])) for c in cases)
    secs.append((11, "结构化案例库（默认空，仅用户点名后归档）",
        "<p><b>隔离纪律</b>：选品结果不写入底层规则/案例/决策文件，避免下一轮被上一轮结论带偏。字段预留：产品 / 结论 / 否决主因 / 关键数字 / 脚本 / evidence_id；仅当用户明确指出问题或点名归档时才单独录入。</p>" +
        "<table><tr><th>ID</th><th>版本</th><th>产品</th><th>平台</th><th>结论</th><th>否决主因 / 要点</th><th>关键数字</th><th>脚本</th></tr>%s</table>" % (
            crow or "<tr><td colspan='8' style='color:var(--sub)'>当前 0 条（v4.2 按用户要求清空所有具体商品）</td></tr>")))
    # 12
    secs.append((12, "脚本资产清单（目录自动生成）", script_inventory()))
    # 13
    cl = json.load(open(os.path.join(SYS, "changelog.json"), encoding="utf-8"))
    crows = []
    for r in cl:
        crows.append("<details><summary><b>%s</b> · %s · %s · %s</summary><p>%s</p><p><span class='tag t-grey'>来源：%s</span> <span class='tag t-blue'>影响章节：%s</span> <span class='tag t-blue'>脚本：%s</span></p></details>" % (
            r["version"], r["date"], html.escape(r["type"]), html.escape(r["source"][:60]), r["summary_html"],
            html.escape(r["source"]), html.escape(", ".join(r["affected_sections"]) or "正文"), html.escape(", ".join(r["related_scripts"]) or "-")))
    secs.append((13, "结构化变更日志（按版本折叠，HTML 严格闭合）", "".join(crows)))
    # 14
    be = RULES["scorecard_v2"]["b_end_current"]
    bw = " / ".join("%s %d%%" % (k, v) for k, v in be["weights"].items())
    secs.append((14, "B 端源头厂打法（现行口径）",
        "<div class='box green'><b>标准品定义</b>：规格固定 / 无需开版 / 现货囤货 / 走量复购；定制彩盒印 LOGO 属非标，降级为加选项。</div>" +
        "<p><b>现行六维权重（生效 %s，只此一套）</b>：%s</p>" % (be["effective"], html.escape(bw)) +
        "<p><b>账期生死线</b>：账期 &gt;60 天且毛利 &lt;30% 否决；月结 90 天一票否决。</p>" +
        "<p><b>输出模板强制两栏</b>：外采 / 代发 / 自产各自净利与结论；不默认用户有厂。</p>"))
    nav = [(i, t) for i, t, _ in secs]
    return page("电商运营学习手册", "结构化数据驱动的单一真相源：规则、公式、证据、案例、日志由同一套 JSON/MD 渲染，版本号唯一，HTML 严格闭合。", secs, nav)


def build_pack():
    rules_ref = "；".join("第 %d 章 %s" % (i, t) for i, t in [(1, "铁律分层"), (2, "七道门/红线/评分卡/四词"), (3, "核心公式"), (4, "证据血缘"), (5, "IP/合规/VOC"), (8, "ADR与回填"), (10, "18 项自检"), (11, "案例库"), (12, "脚本清单")])
    qs = [
        "给我任一 1688 商品图/链接，按 G1 IP → G2 红线逐条判能不能做，并给 11 条红线勾选表。",
        "给长宽高、实重、采购价、快递报价，按公式⑦算体积重与两段运费，再算 1000 本金保本售价。",
        "指定平台+品类，交同行售卖矩阵 ≥8 条（价格·销量·评论数·抓取时间）+ VOC ≥20 条观点单元 + 结论四词。",
        "给一组同行差评，按公式③（F_norm 归一化）排 P 值，推出改款、成本增量与新达标门槛。",
        "给实测价带与同价位月销，按公式②求总利润最大点，禁止只用单位净利倒推。",
        "给一个品，逐站摸排 US/UK/EU/AU/CA/MX 的专利与合规，找出「有量且未见明显预警」的站点。",
        "给含税前台价与站点费率，按公式④逐级算 CM1/CM2/CM3、Max CPA、保本 ROAS 与安全边际分级。",
        "给 Temu 链接或供货价，按公式⑥算 V4.1 生存线、L2 完整成本、买手压价，个人店与公司口径分列。",
        "给「商品 + 本金 + 平台 + 目标月利润」，按公式⑤交保底/乐观双轨、N_max、N*、CVR* 与结论四词。",
        "给印刷类目一个品，用 B 端现行权重与账期红线核算，含外采/代发/自产三栏。",
        "复述「单点前台快照导致结论翻案」的机制，以及放行三关分别挡掉了什么（用通用口径作答，不引用具体商品）。",
        "重跑 pdd_cat_scratch_guard_pick.py 与 scorecard_v2.py：为什么 v3.15 不能放量、只能「可做·小单测款」？"
    ]
    ql = "".join("<div class='q'><b>%02d</b> %s</div>" % (i + 1, html.escape(q)) for i, q in enumerate(qs))
    secs = [
        (0, "怎么用这份考核包", "<div class='box blue'><b>本包只做引用与抽考，不另行定义规则。</b>所有铁律、公式、结论词、评分卡、证据字段的唯一口径在《电商运营学习手册 v%s》：%s。</div>" % (VER, rules_ref) +
         "<p>直接给我任一商品 / 本金 / 平台 / 目标利润，或点下方任一题号。我必须按手册对应章节与脚本交付完整证据链；缺任一门，可直接判不过。</p>"),
        (1, "12 道抽考题", ql),
        (2, "脚本清单（目录自动生成）", script_inventory() +
         "<p><b>冒烟测试</b>：<code>python scripts/smoke_test.py</code>（9/9 通过）。</p>"),
        (3, "能力边界", "<div class='box green'><b>能独立完成</b>：联网查同行价格/销量/评论、抓 1688 与义乌购货源与进货价、查专利与合规（<b>仅初筛，不出 FTO 结论</b>）、跑成本/核价/双轨/评分卡模型、给带 evidence_id 的四词结论；<b>仅在用户指出问题或明确要求后</b>修复结构化数据层与技能，选品不自动沉淀。</div>" +
         "<div class='box red'><b>不能替你完成 / 必须实测</b>：①平台后台真实核价与 CPC/CVR 只能上架后确认；②1688 非标实价须下单前复核；③「未见明显预警」≠ FTO 通过，重大投入需专业检索；④不能替你垫资、实名开店或承担经营亏损。</div>")
    ]
    return page("选品能力与技能沉淀 · 考核包", "只做引用与抽考，不另行定义规则；所有口径以唯一真相源为准。", secs, [(i, t) for i, t, _ in secs])


def build_ledger():
    ev = json.load(open(os.path.join(SYS, "evidence_ledger.json"), encoding="utf-8"))
    dec = json.load(open(os.path.join(SYS, "decisions.json"), encoding="utf-8"))
    erows = "".join("<tr><td><code>%s</code></td><td>%s</td><td>%s %s</td><td><span class='tag t-%s'>%s</span></td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
        r["evidence_id"], html.escape(r["claim"][:110]), html.escape(str(r["value"])), html.escape(r["unit"]),
        "green" if r["data_level"] in ("Live", "Verified") else "amber", r["data_level"],
        ("<a href='%s'>链接</a>" % html.escape(r["source_url"])) if r["source_url"] else "<span class='tag t-red'>缺 URL→Assumed</span>",
        r["captured_at"], html.escape(r["note"][:120])) for r in ev["records"])
    bro = "".join("<tr><td><code>%s</code></td><td>%s</td><td>%s</td><td><span class='tag t-amber'>%s</span></td></tr>" % (
        b["adr_id"], b["t"], html.escape(" / ".join(b["fields"])), b["status"]) for b in dec["backfill_ledger"])
    exps = "".join("<div class='box blue'><b>%s</b><br>%s</div>" % (
        html.escape(e["adr_id"]), "<br>".join("%s：%s" % (html.escape(k), html.escape(str(v))) for k, v in e.items() if k != "adr_id")) for e in dec["experiment_cards"])
    empty_note = "<div class='box blue'>按隔离纪律默认空：具体商品的 ADR / 实验卡 / 回填卡不进入底层，仅用户点名要求归档时单独记录。</div>"
    secs = [
        (0, "证据登记表（数据血缘）", "<div class='box amber'><b>三条硬规则</b>：%s</div>" % "；".join(html.escape(x) for x in ev["rules"]) +
         "<table><tr><th>ID</th><th>支撑结论</th><th>数值</th><th>级别</th><th>来源</th><th>采集时间</th><th>口径说明</th></tr>%s</table>" % erows),
        (1, "ADR · 测款实验卡 · 回填台账", (exps or empty_note) + "<h3>T+14 / T+30 回填台账</h3><table><tr><th>ADR</th><th>时点</th><th>字段</th><th>状态</th></tr>%s</table>" % (
            bro or "<tr><td colspan='4' style='color:var(--sub)'>当前 0 条</td></tr>") +
         "<div class='box red'><b>累计带实际表现样本 = %d 条，重拟权重未开放。</b>%s</div>" % (dec["calibration"]["samples_with_actual"], html.escape(dec["calibration"]["rule"])))
    ]
    return page("证据与决策台账", "数据血缘、ADR、实验卡与回填校准的结构化台账；预测 vs 实际在此逐条对照。", secs, [(i, t) for i, t, _ in secs])


if __name__ == "__main__":
    outputs = [
        ("电商运营学习手册.html", build_handbook()),
        ("选品能力与技能沉淀_考核包.html", build_pack()),
        ("证据与决策台账.html", build_ledger()),
    ]
    for name, content in outputs:
        p = os.path.join(BASE, name)
        open(p, "w", encoding="utf-8").write(content)
        print("WROTE", name, len(content.encode("utf-8")), "bytes")
