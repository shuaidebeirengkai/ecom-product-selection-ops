# 变更日志

遵循语义化版本：小补充 v1.x，结构重构升 v2.0。仅记录体系问题、规则与能力升级，不记录具体商品结论（按用户「商品删掉只保留我指出的问题」执行）。

## v4.2 (2026-12-22)

- **用户「商品删掉只保留我指出的问题 并将缺陷修复」**：清空 `cases.json`、`decisions.json`（ADR/实验卡/回填卡）、`evidence_ledger.json` 中绑定具体商品的证据、`rules.json` 商品假设与汇率案例绑定、`changelog.json` 历史选品日志；历史正文脱敏为 `legacy_rules.html`，16 份 `references/` 与核心脚本内置演示参数全部改为通用口径；移除具体商品实战脚本与旧商品成品报告模板。
- **修复缺陷**：`EV-20261222-007` 重复 ID 去重；`scorecard_v2.py` 在技能包目录找不到 `rules.json` 的路径回退；生成器 ADR/案例/台账空态渲染；自检标题「22 项」与冒烟「7/7」口径对齐；抽考题与能力边界口径统一。
- **固化隔离纪律**：`rules.json C-07` + `SKILL.md` 铁律 8 + `verify_assets.py` 8 项商品回潮断言（32/32 PASS）。
- 交付：手册 v4.2、考核包 v2.0、证据与决策台账 v1.0，四处 MD5 一致。

## v4.1 (2026-12-22)

- 重读 4 个开源项目原文（zach22-1999/amazon-skills、liangdabiao/amazon-sorftime-research-MCP-skill、DannylydST/sorftime-seller-agent、monagisa/shop-prism）并只吸收可落地增量。
- G3 扩容：同行矩阵 + VOC 七字段维度归类 + CR5/价格带/薄供给原因 + 改款功能三源验证 + 需求海市蜃楼校验。
- 新增公式⑧ HPI 5D 连续排序（安全前置、不替代硬门槛）与公式⑨ 1688 诱饵价修正；补服务风险预警阈值表与 CVR 三线回填模板；新增 `feature_demand_validator.py`、`hpi_signal_scoring.py`。
- 证据台账新增 7 条带 `source_url` 的开源方法论证据（EV-20261222-007~013）。

## v4.0 (2026-12-22)

- 按用户桌面审计《选品体系审计与补全_开源对标v1.0》44 条（P0 12 / P1 21 / P2 11）逐条修复。
- 根因改造：不再把文档当数据库，建立 `system/` 结构化真相源 + `build_system.py` 渲染层，HTML 禁止手改、版本号唯一来源于 `rules.json`。
- 铁律分四层、11 条红线含预设例外、统一结论四词（可做·放量 / 可做·小单测款 / 不可做 / 待补证据）、G0–G6 七道门、评分卡 v2、公式①–⑦、证据 14 字段与快照 manifest、ADR/实验卡/T+14/T+30 回填台账（0 样本锁死重拟权重）、18 项交付自检与 24 项资产自检。
- 详见 `system/FIX_MAP.md`。

## v1.0–v3.15

- 早期 13 章手册与实战迭代历史已按用户要求移除具体商品内容，通用规则与纠错结论保留在 `system/rules.json`、`system/formulas.md`、`system/sops.md` 与 `system/legacy_rules.html` 中。
