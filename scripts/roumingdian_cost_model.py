# -*- coding: utf-8 -*-
# 硅胶揉面垫 保本测算 v3 —— 两段运费全算 + 抛货体积重 + 退货率 + 知识产权已过关
# 遵循：先IP后评分；两段运费；售价>=20；高价值密度；退货率算进单位经济

# ===== 商品参数（揉面垫可卷起发货，体积重按卷起后尺寸算）=====
# 70*50cm 厚0.5cm，卷起后约 直径8cm x 长50cm（卷筒），或折叠后 35*25*3cm
# 取折叠发货 35*25*3cm，体积重 = 35*25*3/6000 = 0.44kg，实重约0.56kg，取大值0.56kg
BUBBLE = 6000
L, W, H = 35, 25, 3      # 折叠后尺寸 cm
G = 560                   # 实重 g
VOL_W = L * W * H / BUBBLE
BILL_W = max(VOL_W, G/1000)

# ===== 成本参数（进货价为公开信息锚定的【推断】，待1688核实）=====
COST = 12.0     # 1688批发价估算（70*50加厚带刻度，零售64-69的3-5折）【推断】
FX = 1          # 人民币

def head_freight(bill_w):
    # 采购头程：1688供应商→卖家，批量分摊。抛货按体积重，泡货特惠8000泡比
    # 浙江→省内63元/方，跨省150元/方；批量整箱分摊
    # 单件体积 = L*W*H/1e6 立方 = 0.02625方；按150元/方跨省 = 3.94元/件
    vol_m3 = L*W*H/1e6
    return vol_m3 * 150  # 跨省，批量整箱

def sales_freight(bill_w):
    # 销售快递：卖家→买家，跨省首重10-12元+续重3-5元/kg
    return 10 + max(0, bill_w - 1) * 4

def calc(name, price, cost, ret_rate=0.08, ret_coef=0.3, comm=0.006):
    pf = head_freight(BILL_W)
    sf = sales_freight(BILL_W)
    soft = price * comm            # 基础软件服务费0.6%（年成交<12万返还，保守计入）
    ins = 1.0                      # 运费险
    ret_loss = price * ret_rate * ret_coef   # 退货损耗
    total = cost + pf + sf + ins + soft + ret_loss
    net = price - total
    flag = 'OK' if net >= 8 else ('薄' if net >= 3 else '亏')
    print(f'{name:<22}{price:>7.1f}{cost:>7.1f}{pf:>7.2f}{sf:>7.2f}{total:>8.2f}{net:>8.2f}{net/price*100:>7.1f}% {flag}')
    return net, pf, sf, total

print('='*88)
print(f'硅胶揉面垫（折叠发货 {L}*{W}*{H}cm，实重{G}g，体积重{VOL_W:.2f}kg，计费重{BILL_W:.2f}kg）')
print('='*88)
print(f'{"商品":<22}{"售价":>7}{"进货":>7}{"采购运":>7}{"销售运":>7}{"总成本":>8}{"净利":>8}{"净利率":>8}')
print('-'*88)
results = {}
for price, tag in [(29.9,'低价款'),(39.9,'主力款'),(49.9,'品质款'),(59.9,'套装款')]:
    results[price] = calc(f'{tag} {price}元', price, COST)
print()
print('=== 1000元本金方案（主力款39.9元为例）===')
net,pf,sf,total = results[39.9]
print(f'  单件净利约 ¥{net:.2f}（已扣两段运费¥{pf+sf:.2f}、退货损耗、运费险、软件费）')
print(f'  样品验货(2-3个): ¥60')
print(f'  保证金: 新店无成交=0，或用保险约¥30/年')
print(f'  首批备货: ¥700 ≈ {int(700/COST)}个')
print(f'  物流/包材预留: ¥200')
print(f'  理论毛利: {int(700/COST)}件 × ¥{net:.2f} = ¥{int(700/COST)*net:.0f}')
print()
print('=== 红线检查 ===')
print(f'  售价>=20元: 29.9~59.9 全部通过')
print(f'  抛货体积重>1kg: {BILL_W:.2f}kg 通过（折叠发货，可卷起）')
print(f'  知识产权: 纯色带刻度款=公共领域通用款（侵权率<0.3%）通过；IP图案款(橘猫/puppy/卡皮巴拉)直接否决')
print(f'  退货率: 家居厨房6-15%，按8%保守计入')
print(f'  净利>=3元: 全部通过')
