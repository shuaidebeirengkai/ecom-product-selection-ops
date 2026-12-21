# 电商选品运营搭档 · WorkBuddy Skill

> 小本金（1000~5000 元）从选品到运营的完整实战工作流。把"严谨、不亏本、先否决后评分"的经验固化成可复用的 AI 技能。

一个 [WorkBuddy](https://www.workbuddy.cn/) 技能（Skill），让 AI 助手具备电商选品、竞品分析、成本核算、侵权排查、上新图制作和冷启动运营的能力。源于 2026-12-21 一整天的实战学习与纠错沉淀。

## 它能做什么

| 能力 | 说明 |
|------|------|
| 选品全流程 | 需求澄清 → 红线排查 → 市场扫描 → 同行拆解 → 成本核算 → 决策输出 |
| 一票否决 | 11 条红线（易碎/高退货/抛货/低价/侵权等），先否决后评分 |
| 侵权排查 | 商标/专利/著作权/不正当竞争 + 跨境 TRO + 三重筛查 |
| 成本核算 | 两段运费分开算、抛货体积重、退款后净成交、达人佣金、保本 ROAS |
| 多平台对比 | 淘宝/拼多多/Temu/亚马逊/抖音/京东 + 9 个跨境平台规则 |
| 红利期与季节 | 供需比、CR5、生命周期四阶段、峰谷比、淡旺季策略 |
| 竞品与热销 | 6 维度拆解、VOC 切入、冷启动、试跑停扩、诊断漏斗 |
| 上新图 | 真实图 + PS 合成（带刻度商品绝不用 AI 直接生成数字） |
| 决策报表 | 结论先行 + 一页总结 + 每数字标平台来源 |

## 核心宗旨

1. **严谨**：每个数字标出处，区分【已查证】/【推断】，不编造。
2. **不亏本**：净利≤0 直接否；薄利可接受，细水长流。
3. **先否决后评分**：知识产权关优先级最高，碰红线直接"不做"。
4. **售价锚定真实市场**：净利率异常高先怀疑售价拍高。
5. **自主决策**：少问用户，只要结果；数据源没积分就换源，不催充值。

## 目录结构

```
ecom-product-selection-ops/
├── SKILL.md                      # 主入口：铁律、决策树、六步流程、资源索引
├── references/                   # 8 个专题知识库（按需加载）
│   ├── 01-redlines-and-ip.md     # 一票否决红线 + 知识产权排查 + 踩雷案例库
│   ├── 02-cost-model.md          # 成本核算模型 + 两段运费 + 专家口径
│   ├── 03-platform-rules.md      # 13 平台规则 + 退货率矩阵
│   ├── 04-market-analysis.md     # 价位带 + 供需比 + 红利期 + 季节性
│   ├── 05-operations.md          # 竞品分析 + 热销打法 + 试跑停扩
│   ├── 06-image-production.md    # 上新图生产 + 图片合规
│   ├── 07-report-standards.md    # 报表交付标准
│   └── 08-data-sources.md        # 取数渠道 + 工具经验 + 风控规避
├── scripts/                      # 可执行的成本模型与分析脚本
│   ├── core_cost_model.py        # ⭐ 通用成本模型（默认工具）
│   ├── taobao_cost_model_v2.py   # 淘宝两段运费+抛货（权威版）
│   ├── temu_cost_model.py / pdd_cost_model.py / pdd5k_cost_model.py
│   ├── bundle_cost.py / pet_toy_cost.py / roumingdian_cost_model.py
│   └── analyze_*.py / select_10.py / cost_model_10.py
└── assets/                       # 产出模板
    ├── 电商运营学习手册.html      # 单一真相源（13 章 + 变更日志）
    └── 选品决策报告模板.html      # 报表骨架
```

## 安装

### 方式一：直接复制到技能目录（推荐）

```bash
# Windows
copy /E /I ecom-product-selection-ops "%USERPROFILE%\.workbuddy\skills\ecom-product-selection-ops"

# macOS / Linux
cp -r ecom-product-selection-ops ~/.workbuddy/skills/
```

### 方式二：下载 zip 解压

下载 `dist/ecom-product-selection-ops.zip`，解压到 `~/.workbuddy/skills/` 即可。

## 使用

安装后在 WorkBuddy 对话中直接用自然语言触发：

- "帮我选 10 个商品"
- "这个品能不能做"（附商品图片）
- "算一下这个品的利润，运费算全了吗"
- "帮我分析同行，怎么让商品热销"
- "这个品会侵权吗"
- "出一份选品决策报表"

技能会自动加载对应的 references 专题和脚本。

## 快速验证成本模型

```bash
cd scripts
python core_cost_model.py
```

输出各商品的两段运费、退货损耗、净利、净利率、保本 ROAS 和红线标记。

## 数据来源与声明

- 运费规则：1688 官方物流 wiki.1688.com（2026-12-21 查证）。
- 平台规则：各平台规则中心、公开行业报告（2026-12 联网查证）。
- 侵权案例：USPTO/Google Patents/中国商标网/公开 TRO 案件。
- 所有实战结论均标注【已查证】/【推断】，推断值需下单前二次核实。

**免责声明**：本技能仅用于选品决策辅助，不构成投资建议。市场数据随时间变化，规则和费率以后台当期为准。侵权判断为初步筛查，正式上架前请做专业检索。

## License

MIT License - 详见 [LICENSE](LICENSE)。
