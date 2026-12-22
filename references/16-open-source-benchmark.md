# 开源选品项目对标与增量吸收（v4.1，2026-12-22）

> 核验方式：WebFetch 抓取 GitHub raw README / SKILL.md / methodology-cards 原文；每条进 `evidence_ledger.json` 带 `source_url` 与 `captured_at`。本文件只记录**可落地增量**，不是项目清单堆砌。
> 规则唯一真相源仍是 `system/*.json + system/*.md`，本文件为知识库说明层。

## 一、本轮深读的 4 个核心项目

| 项目 | 核验 URL | 提炼出的增量 | 证据 ID | v4.1 落点 |
|---|---|---|---|---|
| `zach22-1999/amazon-skills` | https://github.com/zach22-1999/amazon-skills | ①微创新功能三源验证（Review 抱怨 / 关键词主动搜索 / 社区讨论，缺维标未验证，无 MCP 时降级本地评论包+WebSearch）②CVR 观察线/危险线/广告确认线 + 命中率/召回率/Lift | EV-20261222-007 / 013 | G3、SOP §4/§9、`feature_demand_validator.py` |
| `liangdabiao/amazon-sorftime-research-MCP-skill`（主表 10 个核心技能，v2.9 阶段为 9 个） | https://github.com/liangdabiao/amazon-sorftime-research-MCP-skill | ①7 阶段 product-research + 11 条硬规则（Top100 完整、属性标注、交叉分析、Tier1 规格具体、`top3_product_concentration` 与 `top3_brand_concentration` 明确区分）②VOC 按维度归类而非按 ASIN，七字段 ③服务风险阈值（二手/瑕疵 >2%/>5% 等） | EV-20261222-008 / 010 / 011 | G3、SOP §4/§5、rules.json `service_risk_thresholds` |
| `DannylydST/sorftime-seller-agent` | https://github.com/DannylydST/sorftime-seller-agent | ①HPI 5D 等权信号打分（自然词占比 / 销量评论比含置信度惩罚 / 价格纪律含毛利<20%封顶 / 销量增长 / BSR 动量）+ 安全前置 + 风险旗标 ②全排序反硬阈值悬崖 ③1688 标题价诱饵修正 ×1.3 ④需求海市蜃楼（搜索升 Top5 销量平） | EV-20261222-009 | 公式⑧⑨、SOP §5、`hpi_signal_scoring.py` |
| `monagisa/shop-prism` v1.29.2 | https://github.com/monagisa/shop-prism | ①SKU 级差评率、问大家 Q&A、价格带分布、CR5、全市场标题高频卖点词、搜索页快照对比 ②「无法获取显示 —，不做推测」与 G0 null 纪律同向 ③拼多多评价接口不返回星级，好评率不可计算（限制须显式标注） | EV-20261222-012 | G3、SOP §5 |

补充工具地图：`MeRay-dev/awesome-ecommerce-retail-tools`（https://github.com/MeRay-dev/awesome-ecommerce-retail-tools），含 `NanmiCoder/MediaCrawler`（社交电商评论语料）、`superjack2050/1688-cli`、`itsukiken1/sourcecalc`、`PLAhui/pdd-caiji`、`dgtlmoon/changedetection.io`、`BERTopic` 等。仅作数据源工具地图，不写入决策规则。

## 二、关键纪律对照（哪些吸收、哪些拒绝）

1. **吸收「全排序」但拒绝「破红线」**：Sorftime 指出硬阈值会让 $19.99 之类边界品凭空消失。v4.1 的处理是分层——R04（售价<20）等硬红线仍单项淘汰，不许放行；但通过 G1/G2/R 的候选在池内用 HPI 5D 连续排序，不因任意经验阈值被抹掉可见性。
2. **吸收「1688 ×1.3 诱饵修正」但拒绝以估算作主口径**：与用户长期纪律「不能默认有厂、不能按源头价估算」完全一致。×1.3~×1.5 只作初筛，必须询盘实价复核后替换，否则 G0 判「待补证据」。
3. **吸收「VOC 七字段」但保留 F_norm 归一化 P 值**：开源项目给频次/占比/涉及品牌/机会/方案的字段结构，v4.1 的 `P=100×(0.4F_norm+0.3S/5+0.2G+0.1E/5)` 仍是唯一排序公式，两者互补不互相替代。
4. **拒绝「谨慎进入 / 建议进入」等模糊结论词**：liangdabiao 的五维评分映射含「谨慎进入」，与 v4.0 统一结论四词冲突，仅吸收锚点分档方法，结论词仍只用 `可做·放量 / 可做·小单测款 / 不可做 / 待补证据`。
5. **拒绝「HPI 当 FTO 或利润证明」**：HPI 中 1688/COGS 为估计值，且 Sorftime 明确 HPI 为其专有指标、第三方不可直接等价比较；本体系只取 5D 信号结构作排序，不引入付费数据源依赖，也不以高 HPI 替代 G1 IP 初筛与 G4 单位经济。

## 三、仍存在的外部数据缺口（不粉饰）

- 本轮 4 个项目中的 MCP 数据源（Sorftime / 卖家精灵 / 西柚 / Sif）均需付费账号与授权，未接入；所有「新手路径 HPI 验证 71 款」等第三方战绩**未复现、不采信为自身能力**。
- v4.1 新增的 CVR 三线、功能三源验证、HPI 5D 均为**方法/脚本空跑通过**，真实上架样本仍为 0 条；按 `decisions.json.calibration`，重拟权重继续锁死。
