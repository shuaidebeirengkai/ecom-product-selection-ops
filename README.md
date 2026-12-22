# 电商选品运营搭档 · WorkBuddy Skill（v4.2）

> 从选品、核价、IP 风控到运营复盘的完整工程化技能。
> 真实仓库：`https://github.com/shuaidebeirengkai/ecom-product-selection-ops`
> 核心宗旨：**严谨 · 不亏本 · 细水长流 · 具体商品与规则层隔离**

## 一句话定位

给 AI 装上一套可复用、可自检、不会被上一轮结论带偏的电商选品决策系统。
输入「商品 / 1688 链接 / 本金 + 平台 + 目标月利润」，输出同行售卖矩阵、VOC 原文、核价穿透、保底/乐观双轨与四词结论。

## 安装到 WorkBuddy

```bash
# 方式 A：整仓复制为技能包
cp -r ecom-product-selection-ops ~/.workbuddy/skills/ecom-product-selection-ops

# 方式 B：只更新已有技能包
cp SKILL.md ~/.workbuddy/skills/ecom-product-selection-ops/
cp -r references/* ~/.workbuddy/skills/ecom-product-selection-ops/references/
cp -r scripts/* ~/.workbuddy/skills/ecom-product-selection-ops/scripts/
cp -r assets/* ~/.workbuddy/skills/ecom-product-selection-ops/assets/
```

安装后运行自检：

```bash
python system/verify_assets.py          # 32 项资产与回潮断言
python scripts/smoke_test.py            # 7 项核心脚本冒烟测试
python system/scorecard_v2.py           # 评分卡 v2 空跑校验
```

## 核心纪律（v4.2 最高优先级）

1. **选品与原档隔离**：选品/核价/判品只在对话与独立临时脚本给结论，不写 `system/*.json|*.md`、不重跑生成器、不覆盖原档、不同步仓库；仅用户指出问题或明确要求修复/沉淀时才覆盖。
2. **具体商品不进底层**：商品名、价格、销量、VOC、成本、结论、ADR、回填卡一律不写入规则层，防止下一轮自绕。底层只放可复用的规则、公式、SOP。
3. **单一真相源 = `assets/system/*.json + *.md`**；HTML 是 `build_system.py` 的渲染层，禁止手改；版本号唯一来源 `rules.json → version`。
4. **结论四词**：`可做·放量 / 可做·小单测款 / 不可做 / 待补证据`；禁用「谨慎可做」及裸 GO/PASS/TEST_ONLY。每次交付必须给保底预期值、乐观预期值，并单列「我的看法：能做/不能做」。
5. **先否决后评分**：IP 关（逐法域）优先级最高，其次红线与单位经济；「未见预警」≠ FTO 通过。
6. **放行三关**：同行售卖矩阵（≥8 条同规格/同价位）＋同行 VOC 原文（≥20 条观点单元、按维度归类）＋核价穿透后的保本与双轨。缺一不得给「能做」。
7. **成本口径**：两段运费分开、抛货按体积重取大、退款期望贡献分解（废止 0.35 系数）、跨境 CM1/CM2/CM3 同不含税口径、月度备货与广告双约束。
8. **资源纪律**：不催充值、不提余额；数据源耗尽即自主换免费源。

## 七道门（G0–G6）

| 门 | 名称 | 直接产物 |
|---|---|---|
| G0 | 数据准入 | 14 字段证据登记；无 `source_url` 一律 Assumed，不得作主口径 |
| G1 | IP / 合规 | 逐法域商标/专利/版权初筛 + 品类合规清单 |
| G2 | 红线硬筛 | 11 条红线含预设例外，单项淘汰 |
| G3 | 需求与竞争证据 | 同行矩阵 + VOC 七字段维度归类 + CR5/价格带 + 功能三源验证 + 需求海市蜃楼校验 |
| G4 | 单位经济 | 期望贡献、保本价、核价穿透、压力包 |
| G5 | 现金流 × 双轨 | 本金分配、保底/乐观、广告保本 CVR、达标缺口 |
| G6 | 测款 × 回填 | 实验卡、T+14/T+30 真实回填；样本 <5 锁死权重重拟 |

## 目录结构

```
ecom-product-selection-ops/
├── SKILL.md                      # 技能主入口（铁律、决策树、资源索引）
├── README.md                     # 本文件
├── CHANGELOG.md                  # 版本记录
├── assets/
│   ├── 电商运营学习手册.html      # 渲染层：唯一真相源手册 v4.2（0–14 章）
│   ├── 选品能力与技能沉淀_考核包.html  # 渲染层：抽考与能力边界
│   ├── 证据与决策台账.html        # 渲染层：数据血缘与 ADR/回填空态
│   └── system/                   # 与 system/ 同构的真相源副本
├── system/                       # ★ 结构化真相源（JSON/MD，禁止手改 HTML）
│   ├── rules.json                # 版本号、铁律分层、红线、七道门、评分卡、结论四词
│   ├── formulas.md               # 唯一公式口径 ①–⑨
│   ├── sops.md                   # 七道门/VOC/竞品矩阵/IP/合规/回填/自检 SOP
│   ├── evidence_ledger.json      # 证据登记表（仅用户指出的问题与开源方法论）
│   ├── cases.json                # 案例库（默认空，与规则层隔离）
│   ├── decisions.json            # ADR/实验卡/回填台账（默认空）
│   ├── changelog.json            # 体系变更日志（4.0/4.1/4.2）
│   ├── legacy_rules.html         # 历史规则正文（已脱敏）
│   ├── FIX_MAP.md                # 44 条审计问题修复对照表
│   ├── build_system.py           # 唯一生成器
│   ├── verify_assets.py          # 32 项资产自检（含 8 项商品回潮断言）
│   ├── scorecard_v2.py           # 评分卡 v2
│   └── snapshots/                # 证据快照与 SHA256 清单
├── references/                   # 16 份专题知识库（按需加载，已全部脱敏）
│   ├── 01–10                     # 红线/IP、成本、平台规则、市场、运营、图片、报表、数据源、开源方法、B端
│   └── 11–16                     # VOC、跨境单位经济、Temu核价、月度目标、体系蓝图、开源对标
└── scripts/                      # 25 个可执行脚本（通用模型 + 生成器 + 自检 + 冒烟测试）
```

## 验证与重新生成

```bash
python system/build_system.py      # 由 system/*.json|*.md 重新渲染三份 HTML
python system/verify_assets.py     # 32/32 PASS 才算可交付
```

## 版本

- **v4.2（2026-12-22）**：清空底层全部具体商品，仅保留用户指出的 44 条审计问题与规则；修复重复证据 ID、空态渲染、路径回退与自检口径；固化选品与原档隔离纪律。
- v4.1：吸收 4 个开源选品项目的方法论增量（功能三源验证、VOC 七字段、HPI 5D 排序、1688 诱饵价修正）。
- v4.0：按 44 条审计问题重构为结构化真相源 + 渲染层，落地七道门、评分卡 v2、证据血缘与回填台账。

## 数据来源与声明

- 运费规则：1688 官方物流 wiki.1688.com（2026-12-21 查证）。
- 印刷报价公式：GitHub 开源项目 QHI-automation（数码印刷计价引擎）。
- 平台规则：各平台规则中心、公开行业报告（2026-12 联网查证）。
- 侵权案例：USPTO/Google Patents/中国商标网/公开 TRO 案件。
- 所有方法论均标注【已查证】/【推断】，推断值需下单前二次核实；侵权判断为初步筛查，正式上架前请做专业检索。

**免责声明**：本技能仅用于选品决策辅助，不构成投资建议。市场数据随时间变化，规则和费率以后台当期为准。

## License

MIT License - 详见 [LICENSE](LICENSE)。
