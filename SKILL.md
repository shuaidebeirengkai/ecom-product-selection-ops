---
name: ecom-product-selection-ops
description: 小本金电商选品到运营的完整工作流技能。当需要为小本钱卖家（几百到几千元）选新品、判断一个商品能不能做、分析同行竞品、制定让商品热销的运营方案、核算两段运费与净利、排查侵权红线、评估红利期与季节性、多平台对比、制作商品上新图、生成选品决策报表时使用。覆盖淘宝/拼多多/Temu/亚马逊/抖音/京东/跨境多平台。触发场景：用户说"帮我选品/选10个商品/这个品能不能做/分析同行/怎么让商品热销/算利润/会不会侵权/什么时候会亏/做上新图/出报表"，或用户发来商品图片要求判断。核心宗旨是严谨、不亏本、先否决后评分、每个数字标出处。
agent_created: true
---

# 电商选品运营搭档（小本金实战版）

## Overview

把"小本金选品 → 红线排查 → 成本核算 → 同行拆解 → 决策评分 → 上新图 → 冷启动运营 → 复盘迭代"固化成可复用工作流。面向本金 1000~5000 元的个人卖家，目标是**不亏本、细水长流**。所有结论必须可追溯、可被用户考核。

## v4.2 工程化门禁（2026-12-22 生效，优先级高于下方历史表述）

- **唯一真相源 = `assets/system/*.json + *.md`**；HTML 是 `build_system.py` 的渲染层，禁止手改。版本号唯一来源 `rules.json → version`（当前 v4.2）。
- **G0–G6 七道门**：数据准入 → IP/合规 → 红线硬筛 → 需求与竞争证据 → 单位经济 → 现金流×双轨 → 测款×回填。每道门有通过条件与产物，详见 [15-system-blueprint.md](references/15-system-blueprint.md)。
- **统一结论四词**：`可做·放量` / `可做·小单测款` / `不可做` / `待补证据`。禁用「谨慎可做」及裸 GO/CONDITIONAL/TEST_ONLY/PASS。
- **数据血缘硬规则**：无 source_url 的数字只能是 Assumed 且给 ±区间，不得作「可做·放量」主口径；Assumed 参数须配敏感性区间。
- **放行三关**（并入 G0/G3）：同行售卖矩阵 ≥8 条＋同行评价原文 ≥20 条观点单元（按维度归类七字段）＋核价穿透后的保本与双轨；拟改款功能须过 Review/关键词/社区三源验证，缺维写「未验证」。
- **公式唯一口径**：期望贡献退款分解（废止 0.35 系数）、F_norm 归一化 P 值、价×量总利润最大点、跨境 CM1/CM2/CM3 与保本 ROAS、月度双约束、Temu 全托管以核定供货价为唯一收入（废止前台×45%反推）、HPI 5D 连续排序（不替代 G0-G6）与 1688 诱饵价 ×1.3~×1.5 修正。见 `assets/system/formulas.md`。
- **自检**：`python scripts/smoke_test.py` 与 `python scripts/verify_assets.py`。
- **真实仓库调用（跨会话免授权）**：`https://github.com/shuaidebeirengkai/ecom-product-selection-ops` 为公开仓库，匿名可 pull；同步用 `python ~/.workbuddy/tools/ecom_repo.py {status|pull|push} [目录] ["提交说明"]`，push 自动读本机令牌——**不索要 PAT、不重走连接器授权、不把凭据写入本仓库/资料库/回复**。用户说「拉仓库 / 推仓库 / 调用我真实仓库」即直接执行，随后回跑 `verify_assets.py` 确认 35/35 与基线 0 差异。

## 用户铁律（最高优先级，任何步骤都不得违反）

1. **严谨第一**：每个数字标出处，区分【已查证】/【推断】，不编造、不用未经证实的假设倒推平台定价或费用。不知道就说"需核实/需你补充"。
2. **不亏本是底线**：G4 最坏压测期望单套贡献 ≤0 否决；但薄利（净利 3~10 元）可接受——用户明确"利润低不怕，细水长流"。唯一预先写明的例外是「可做·小单测款」（亏损上限 ≤本金 15% + 14 天止损线 + 仅自然流量可验证路径，不得放量）。
3. **先否决后评分**：先过知识产权关（最高优先级），再验其他红线，全部通过才进入评分卡 v2（硬门槛单项淘汰，不参与加权；缺失维度记 null）。绝不反过来，绝不用"谨慎可做"和稀泥。
4. **自主决策、少问用户**：用户明确"不要问我，按你思路来，只要结果"。能自己查的自己查，能自己定的自己定，只在客观无法获取（需用户本人身份/登录）时才说明。
5. **不催充值**：数据源积分耗尽就自主换源（WebSearch/WebFetch 免费渠道、连接器免费档工具、内置出图），不停工、不甩给用户、绝不提充值。
6. **售价必须锚定真实市场**：净利率算到异常高（>50%）时先怀疑售价拍高，把售价锚回平台真实成交价再算。不信模型拍脑袋价。
7. **报表按需生成**：HTML 决策报表只在用户明确说"生成报表/出报告"时产出；平时用对话 + inline 图表展示。选品产出的独立脚本/报表不覆盖既有原档，仅用户指出问题或明确要求覆盖时才覆盖。
8. **选品与原档隔离（2026-12-22 用户明确下达，优先级高于旧「手册后台自更新」）**：用户让选品/核价/判品时，只在对话与独立临时脚本中给结论，**不得**写入 `assets/system/*.json|*.md`、不得重跑 `build_system.py`、不得覆盖任何 HTML 原档、不得追加 changelog、不得同步技能包与仓库、不得把选出的具体商品（名称/价格/销量/VOC/成本/结论/ADR/回填卡）带入底层文件，以防下一轮选品被上一轮结论带偏形成「自绕」。**只有用户明确指出问题或明确要求修复/沉淀时**，才允许改底层原档并覆盖旧档。

## 工作流决策树

根据用户当前意图选择入口：

- **用户发来商品图片问"能不能做"** → 走 [图片分析工作流](references/01-redlines-and-ip.md#用户发商品图片时的-5-步分析工作流)：识图 → 过否决清单 → 联网取数 → 给结论。**先分清是不是同一个品，别顺着默认。**
- **用户说"B端 / 源头厂 / 我有工厂 / 批发 / 印刷包装类目 / 能核算成本价"** → 走 [B端源头厂打法](references/10-b2b-source-factory.md)，**不要套 C 端六维**。B端拼复购/定制壁垒/账期/源头成本，用印刷报价公式和账期红线。
- **用户说"帮我选品 / 选N个商品 / 换平台选"** → 走 [完整选品流程](#完整选品流程六步)。
- **用户问"这个品会不会侵权"** → 走 [IP 排查三重筛查](references/01-redlines-and-ip.md)。
- **用户问"算利润 / 会不会亏 / 运费算了吗"** → 走 [成本核算](references/02-cost-model.md)，务必两段运费分开算 + 抛货体积重。
- **用户问"怎么让商品热销 / 分析同行 / 冷启动"** → 走 [竞品分析与热销打法](references/05-operations.md)。
- **用户问"红利期多久 / 什么季节会亏"** → 走 [红利期与季节性](references/04-market-analysis.md)。
- **用户要"上新图 / 主图"** → 走 [图片生产](references/06-image-production.md)，带刻度商品绝不用 AI 直接生成数字。
- **用户要"出报表"** → 走 [交付标准](references/07-report-standards.md)，结论先行 + 末尾总结 + 每数字标平台角标。

## 完整选品流程（六步）

按顺序执行，任何一步踩红线即终止该候选，进入下一个。

1. **需求澄清**：品类、目标平台、客单价带、预算、供应链条件、合规认证门槛。用户已明确本钱阶段性约束时按当前额度执行。
2. **过红线关**（参考 [01-redlines-and-ip.md](references/01-redlines-and-ip.md)）：
   - 先过知识产权关（商标/专利/著作权/不正当竞争，跨境查 TRO）。
   - 再验 10 条一票否决红线：易碎、高退货、抛货体积重>1kg、售价<20元、红利期短、多平台价差>2倍、平台垄断、合规门槛、退货率超类目线、净利≤0。
3. **市场扫描**：需求趋势、市场容量、价位带分布、季节性。用 [04-market-analysis.md](references/04-market-analysis.md) 的供需比/CR5/评价门槛量化。
4. **同行拆解**：找"同价位、同人群、近1-2年刚冷启动"的新品牌做核心竞品，拆 6 维度 + VOC 差评切入点，见 [05-operations.md](references/05-operations.md)。
5. **成本核算**：用 [02-cost-model.md](references/02-cost-model.md) 的脚本。两段运费（采购头程 + 销售快递）分开算，抛货按体积重（长×宽×高÷6000）与实重取大值。退款后净成交口径，扣除平台费、运费险、退货损耗、佣金（达人佣金是隐性成本必须计入）。
6. **决策输出**：六维评分（需求25%/竞争20%/利润20%/增长15%/季节10%/入场10%，80+强烈推荐/65-79建议/50-64谨慎/<50放弃）+ 做/不做结论 + 证据链 + 真实商品图 + 1688链接 + 供应商 + 进货价 + 一页总结。

**选品必附证据**：每次推荐必附真实实拍图（1688 货源 img 字段下载或联网找现成图）+ 1688 链接 + 供应商 + 进货价，存 `product-images/`，图必须自己验货对板（看图避商标雷、避货不对板、避类目错配）。用户原话"选完品给商品图片，直接搜找不到"。

## 平台选择速查

- **国内首测**：淘宝（搜索型、评价沉淀、白牌长尾词可切）、拼多多（0元入驻、同款比价、需差异化防比价）。
- **跨境试水**：Temu 全托管（买手核价，卖家无定价权，净利率<8%不做）、Shopee（首店免佣窗口）、eBay（门槛低练手）。
- **谨慎/不做**：亚马逊 FBA（本钱扛不住）、速卖通（保证金1万+）、Etsy（只卖手工）、Walmart（邀请制）、Ozon/Lazada/Mercado Libre（企业执照门槛）。
- 完整 13 平台规则见 [03-platform-rules.md](references/03-platform-rules.md)。

## 数据源与取数纪律

- 工具优先级：连接器（agent-earth）→ 免费档工具 → WebFetch/WebSearch → 1688 tw 镜像脚本。
- 积分耗尽自主换源，不中断。
- 踩 RGV587 等风控立即停手，不硬撞，改走镜像/公开页。
- 1688 进货价：WebFetch 直抓商品详情页最有效（mtop 接口数据质量差、price 返回 0）。
- 详细取数经验坑见 [08-data-sources.md](references/08-data-sources.md)。

## 持续学习机制（单一真相源）

- 结构化真相源：`assets/system/rules.json`（铁律分层/红线/四词/七道门/评分卡/术语/汇率/数据源）、`evidence_ledger.json`（数据血缘）、`cases.json`、`decisions.json`（ADR/实验卡/回填）、`changelog.json`、`formulas.md`、`sops.md`。
- 渲染层：`assets/电商运营学习手册.html`、`assets/选品能力与技能沉淀_考核包.html`、`assets/证据与决策台账.html`，由 `scripts/build_system.py` 生成，**禁止手改**。
- 仅当用户明确指出问题/要求修复或明确要求沉淀时：改对应 JSON/MD（正文覆盖旧口径、changelog.json 追加一行留痕）→ 重跑 `build_system.py` → 重跑 `verify_assets.py` 全绿后同步四处 MD5。**选品任务本身不触发此流程，也不把具体商品写入底层文件。**
- 结论冲突时以 `assets/system/` 最新数据为准。

## Resources

### references/（按需加载， informs 决策过程）

| 文件 | 何时读 |
|------|--------|
| [01-redlines-and-ip.md](references/01-redlines-and-ip.md) | 判断能不能做、图片分析、侵权排查、一票否决红线 |
| [02-cost-model.md](references/02-cost-model.md) | 任何利润/亏损/运费测算，专家口径算账 |
| [03-platform-rules.md](references/03-platform-rules.md) | 选平台、查平台规则/费率/保证金/退货物流 |
| [04-market-analysis.md](references/04-market-analysis.md) | 价位带、供需比、红利期、季节性、生命周期 |
| [05-operations.md](references/05-operations.md) | 竞品分析、热销打法、冷启动、试跑停扩、诊断漏斗 |
| [06-image-production.md](references/06-image-production.md) | 上新图、主图、图片合规、刻度避坑 |
| [07-report-standards.md](references/07-report-standards.md) | 生成 HTML 决策报表、一页总结、来源标注 |
| [08-data-sources.md](references/08-data-sources.md) | 取数渠道、1688 采集、风控规避、已装技能 |
| [09-github-learned-methods.md](references/09-github-learned-methods.md) | GitHub 开源项目吸收的量化方法：关键词树/蓝海量化、需求四分法、评论痛点5分类、趋势权重、数据血缘、市场空白、1688-cli 以图搜货 |
| [10-b2b-source-factory.md](references/10-b2b-source-factory.md) | **B端源头厂打法**：C/B端逻辑对照、B端六维评分、印刷报价成本公式、账期生死线、B端专属红线、落地五步。用户有工厂/做批发时用 |
| [11-voc-pain-point-mining.md](references/11-voc-pain-point-mining.md) | **VOC同行差评痛点挖掘**：观点单元、P值优先级公式、五星好评里的吐槽句、预期不符先改描述、痛点→改款→成本→达标门槛闭环。用户问"同行差评/痛点/差异化/怎么改款"时用 |
| [12-crossborder-unit-economics.md](references/12-crossborder-unit-economics.md) | **跨境多平台成本利润核算**：剥离GST/VAT→CM1/CM2/CM3瀑布→Max CPA与保本ROAS→含税保本价反推、订单口径vs结算口径、各站点费率与物流首重。用户问跨境利润/美金反推/平台抽成/定价是否站得住时用 |
| [13-temu-pricing.md](references/13-temu-pricing.md) | **Temu核价与利润核算**：全托管以核定供货价为唯一收入（禁止前台×45%倒推）、六项报价法与全网比价锚点、六大费用组完整成本、保本供货价二分法、半托管规则、可直接运行的 `scripts/temu_pricing_calculator.py`。用户给商品问"Temu能不能做/核价多少/利润多少"时用 |
| [14-monthly-profit-target.md](references/14-monthly-profit-target.md) | **本金→月利润→目标缺口标准交付**：单套贡献→本金分配→备货/广告双约束→三档转化→达标率/缺口%/需增长倍数→加本金与锁死本金两条反推路径，配套 `scripts/monthly_profit_target.py`。用户给"商品+本金+平台+目标月利润"时必用 |
| [15-system-blueprint.md](references/15-system-blueprint.md) | **v4.1 工程化作业体系**：G0–G6 七道门、结论四词、修正公式、评分卡 v2、证据血缘与快照、VOC schema、竞品属性矩阵、IP SOP、ADR/实验卡/回填校准、22 项自检。每次选品交付前必读 |
| [16-open-source-benchmark.md](references/16-open-source-benchmark.md) | **开源选品项目对标与增量吸收**：4 个核心项目原文核验、三源功能验证、VOC 七字段与服务风险阈值、HPI 5D 全排序与 1688 诱饵价修正、需求海市蜃楼校验、工具地图与拒绝项。需要补方法论或复核外部做法时用 |

### scripts/（可执行，无需加载进上下文）

通用成本模型、核价、月度目标、跨境法域与单位经济、评分卡、需求校验与 HPI 排序工具，全部不含具体商品数据；清单由目录自动生成，手写数量已废止；运行 `python scripts/smoke_test.py` 校验。

### assets/（产出时使用的模板）

- `system/`：结构化真相源（rules / evidence_ledger / cases / decisions / changelog JSON + formulas.md + sops.md + snapshots/）。
- `电商运营学习手册.html`（v4.2，0–14 章，渲染层）、`选品能力与技能沉淀_考核包.html`（v2.0，只引用与抽考）、`证据与决策台账.html`（数据血缘与回填）。
- `选品决策报告模板.html`：报表骨架模板。
