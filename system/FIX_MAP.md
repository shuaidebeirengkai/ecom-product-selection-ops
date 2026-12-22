# 44 条审计问题修复对照表（v4.0，2026-12-22）

| ID | 修法 | 落点 / 验收 |
|---|---|---|
| A1 | 版本号唯一来源 `rules.json → version`；页头/侧栏/页脚/考核包全部脚本生成 | `build_system.py`，verify PASS |
| A2 | 章节按 0–14 严格顺序 | `verify_assets.py` PASS `[0..14]` |
| A3 | 日志改 JSON 结构化渲染、标签清洗闭合、字面 `\n` 清除 | `changelog.json` + `verify_assets.py` 自检 |
| A4 | 4 个核心脚本补进技能包 + smoke test + 清单目录自动生成 | 技能包 25 个 .py，smoke 7/7 |
| A5 | v3.x 铁律全部迁回手册第 1–3 章并编号 | 第 1 章铁律分层、第 2 章七道门/四词、第 3 章公式 |
| A6 | 案例库结构化字段与隔离纪律（默认空，仅用户点名后归档，不带入规则层） | `cases.json` + 手册第 11 章 |
| A7 | 正文 0–14 章全面更新到 v4.0；历史正文折叠保留并标注冲突以 v4.0 为准 | 手册第 6/7/9 章 `<details>` |
| A8 | 增加 `verify_assets.py`：路径、MD5、mtime、闭合、版本唯一、证据纪律 | 24/24 PASS |
| A9 | 考核包不再重复台账，只引用与抽考 | 考核包 v2.0 |
| B1 | R10 改为「最坏压测贡献 ≤0 且无止损上限/无验证路径 → 否决」，预先写明「可做·小单测款」例外 | `rules.json redlines` + 第 2 章 |
| B2 | 四词表统一，禁用「谨慎可做」及裸 GO/CONDITIONAL/TEST_ONLY/PASS | `rules.json conclusions` + 第 2 章 |
| B3 | R04 改为条件式：售价<20 仅当自产成本≤35% 且不投广告且贡献≥¥3 | `rules.json redlines/T-01` |
| B4 | T-02 按价位带分档绝对下限与百分比下限取严 | `rules.json T-02` |
| B5 | 铁律分四层：不可变约束 / 平台事实（生效+复核日）/ 经验阈值（复核日）/ 待检验假设 | `rules.json rule_layers` + 第 1 章 |
| B6 | ADR 与输出模板强制外采/代发/自产三栏 | `decisions.json` + 第 14 章 |
| C1 | 公式② 实测价带 × 同行真实月销 → 总利润最大点 | `formulas.md` ② |
| C2 | 公式③ F_norm 归一化、G∈{0,1}，P 严格 0–100 | `formulas.md` ③ + `scorecard_v2` |
| C3 | 公式① 退款分解期望贡献，废止 0.35 系数 | `formulas.md` ① |
| C4 | 公式⑤ 双约束 `N_max=min(备货×周转, 广告×CVR÷CPC)`；负值分支单独定义 | `formulas.md` ⑤ |
| C5 | 公式④ 补 CM1 定义、同不含税口径保本 ROAS、安全边际三档、重复归因警示 | `formulas.md` ④ |
| C6 | 评分卡 v2 启用（硬门槛+6 维锚点+null 归一+脚本空跑）；B 端只留一套现行权重 | `scorecard_v2.py` + 第 2/14 章 |
| C7 | G0 硬规则：Assumed 不得作主口径，须给 ±区间；不达门槛按四词表降档 | `rules.json gates/G0` + `conclusions` |
| C8 | 达标月销 N* 与所需 CVR* 公式化 | `formulas.md` ⑤ |
| C9 | 费率冲突统一口径：正文留官方数、压测单列保守包；快递统一 3–8 元新店按 8 元保守 | `rules.json F-01/F-02` + 第 6 章 |
| C10 | 删除无定义、无出处的指数（第 6.2 节） | 手册第 7 章提示框 |
| D1 | 证据登记表 14 字段；无 URL → Assumed；仅保留用户指出的问题与开源方法论证据 | `evidence_ledger.json` + 台账 HTML |
| D2 | 快照目录 + manifest.json（URL/时间/SHA256，外部待补明确标注） | `system/snapshots/2026-12-22/` |
| D3 | 采集侧 record schema 与 `price_type/sku_group/fx_date` 字段化 | `sops.md` 第 2 节 |
| D4 | 数据源合规与降级表（主源/备源/失败判定/冷却/合规边界） | `rules.json data_sources` + 第 4 章 |
| E1 | 七道门 G0–G6 总图，每道门输入/通过条件/产物/不过怎么办 | `sops.md` 第 1 节 + 第 2 章 |
| E2 | T+14/T+30 回填台账 + ≥5 样本重拟规则；当前 0 样本，重拟锁死 | `decisions.json backfill_ledger/calibration` |
| E3 | ADR 结构化模板（含状态/改口条件/复验日），默认空 | `decisions.json adr` |
| E4 | 测款实验卡（最小样本/通过线/止损线/放量条件） | `decisions.json experiment_cards` |
| E5 | 预测 vs 实际 + WAPE 字段，月度校准 | `decisions.json predicted_t30/actual_t30/wape` |
| E6 | 候选池状态机与本金分配并入 G5 现金流约束 | `formulas.md` ⑤ + `sops.md` 第 1 节 |
| E7 | 竞品属性矩阵五步法（Top100 打标→交叉→找缺口→挂 evidence） | `sops.md` 第 5 节 + 第 5 章 |
| F1 | IP 初筛 SOP 六步（检索式/分类号/法律状态/权利要求/逐法域/三态留证） | `sops.md` 第 6 节 + 第 5 章 |
| F2 | 品类合规矩阵（GB4806/GB15979/CE/FCC/CPC/UKCA/PSE/REACH/EPR） | `sops.md` 第 7 节 + 第 5 章 |
| F3 | 风险登记册与止损线并入 ADR 字段 | `decisions.json adr` |
| F4 | 考核包能力边界改写为「仅做初筛，不出 FTO 结论」 | 考核包 v2.0 第 3 章 |
| G1 | 页内搜索/筛选 + 日志按版本折叠 + 结构化字段 | 三份 HTML 均带搜索框；第 13 章 details 折叠 |
| G2 | 统一术语/符号/单位定义表 | 手册第 1 章 |
| G3 | 汇率表带 currency + fx_date | 手册第 1 章 `fx_table` |
| G4 | 变更日志字段化：版本/日期/类型/影响章节/关联脚本/证据 id/结论变化 | `changelog.json` |

> 另修正审计自身 2 处：实际条目 44 条（P0 12 / P1 21 / P2 11，非标称 40 条）；A7「覆盖删除 vs 留痕」实为正文覆盖、日志留痕的分层，已按分层实现。

> v4.2 补记：按用户要求清空所有具体商品数据，仅保留上述用户指出的体系问题与规则；并修复证据 ID 重复、空态渲染与自检口径。
