# 取数渠道、工具经验与风控规避

## 数据源纪律（资源纪律）

- 用户原话："插件积分没了就换一个""没做出成绩不准提充值"。**禁止向用户提充值/余额不足**。
- 某数据源积分耗尽 → 自主换源，不停工、不询问：WebSearch/WebFetch 免费渠道、连接器免费档工具（如 ae_jd_search_products_by_cursor）、公开页面；出图换内置 ImageGen（独立额度）。
- 绝不因一个工具没积分就把任务卡住或甩给用户。

## 工具优先级

连接器（agent-earth）→ 免费档工具 → WebFetch/WebSearch → 1688 tw 镜像脚本。

## 1688 采集（已装技能 1688-data-harvest）

- 命令：`cd "C:\Users\Mayn\.workbuddy\skills\1688-data-harvest\scripts" && python 1688_tw_mirror_scrape.py "关键词" out.json`
- 常用路径：搜索页优先、详情页补缺。
- 坑：GBK 编码、6-8 秒/条限流、三级拦截判据、mtop 免登录接口、tw 镜像、店铺链接取法。
- **风控**：mtop 接口命中 RGV587 punish（当前出口 IP 被限，≥1小时不恢复）→ 立即停手不重试，改走 tw 镜像/可见 Chrome/公开页。符合技能纪律，不硬撞。
- **进货价核价最有效路径**：WebFetch 直接抓 1688 商品详情页可拿到真实阶梯价和规格重量。ae_ali1688_similar_product 按产品名搜能返回真实商品ID但 price=0；ae_ali1688_product_request 返回"暂无相关数据"不可靠。
- 核价纪律：WebFetch 直接抓 1688 详情页拿真实阶梯价与规格重量；不得用推断价替代实抓价，推断值须标【推断】并在下单前复核。

## 连接器工具经验（agent-earth）

- `ae_amazon_product_search`：用 keyword 参数有效（attribute_name 返回 No data）。
- `ae_taobao_search_products_by_sales` 上游常波动；`ae_taobao_search_products_with_filters` 可用但结果超长会落盘，需 Python 解析。
- `ae_jd_search_products_by_cursor`：免费档，京东实拉可用。
- `ae_chanmama_product_library_search`：退货率/达人数/视频数/流量结构全字段。
- `ae_douyin_index_fetch_multi_keyword_hot_trend`：抖音/头条逐日热度（385天，6.2积分）。
- 专利工具：ae_google_patent_search、ae_patent_search_by_keyword、ae_patent_search_by_image（图片查外观，309积分较贵）、ae_qcc_get_trademark_info/patent_info。
- 客单价估算：蝉妈妈"销售额指数÷销量指数"，但"蝉选佣金比例"部分解析异常（出现222%）需剔除。

## 1688-cli（GitHub 开源项目 2026-12 新发现，补取数短板）

- 项目：superjack2050/1688-cli（175★，npm 包 `1688-cli`，Node/TypeScript），源码已下载到工作区 `github-learning/1688-cli-main/`。
- 核心命令：`1688 search "关键词"`、`1688 research 词1 词2 --csv`（多关键词带评分数据集）、`1688 image-search ./图.jpg`（**以图搜货**，解决用户搜不到商品图痛点）、`1688 supplier search/inspect`（供应商信任信号：工厂身份/经营年限/复购率/响应率）。
- 价值：补 mtop 接口被 RGV587 风控的短板；补"选品必附真实商品图 + 供应商核实"交付。涉及登录态/cookie 需用户本人授权，只读采集优先。详见 [09-github-learned-methods.md](09-github-learned-methods.md)。

## 网页数据抓取（已装技能 web-data-extraction）

- 通用方法层：被拦6层判定 + 换路阶梯 Wayback/archive.today/Jina/API/Scrapling/可见Chrome+CDP，13条硬坑。
- 本机 Chrome 未在标准路径（CDP 路线需用户确认）。

## 多平台调研（已装技能 ecommerce-platform-research）

- 交付顺序、必算指标、拼多多/Temu/Amazon/Shopee/Lazada 取数边界、合规红线。

## 本机环境（Windows）

- Shell：bash（Git Bash），工作区 `C:/Users/Mayn/WorkBuddy/2026-12-21-10-09-24`。
- 已装技能目录：`C:\Users\Mayn\.workbuddy\skills\`。
- 7-Zip 在 `_tools/7z.exe`，用于解压 RAR5。
- 手册单一真相源：`电商运营学习手册.html`。

## 已装技能清单（本技能依赖/协同）

- `web-data-extraction`：通用网页抓取。
- `1688-data-harvest`：1688 采集 SOP。
- `ecommerce-platform-research`：多平台调研。
- `ecom-listing-generator`：电商文案 + 主图。
- `aitool-ec-title`：淘宝标题优化。
- `amazon-product-selection` / `amazon-precision-product-selection`：亚马逊选品。

## 开源项目调研结论

生态整体不成熟：相关项目多为 2025–2026 新建，star 个位数，套路是"爬虫取数 + 评分模型 + 报告生成"。已核实：shen169/amazon-product-research-skill (12★)、bettermen/product-selection-assistant (4★)、YENTERTAINR01/product_selection_analysis (4★)、zhuhongyin/global-ecom-skills (3★)、Saber-doudou/ecommerce-product-investigator (3★)、zsf2025/crosspick (0★)。生产用途优先用连接器 + 技能/专家；开源项目主要吸收方法论。爬虫类注意 robots 协议与风控，不要高频抓取。

## 用户沟通风格

- 自主决策、少问、只要结果；严谨但不啰嗦。
- 不催充值、不请示 token。
- 手册后台自更新，不单独报告。
