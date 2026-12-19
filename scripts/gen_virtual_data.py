# -*- coding: utf-8 -*-
"""
虚拟数据生成器 - 连锁餐饮营收驾驶舱
生成一整套自洽的示例数据，遵循已验证的计费恒等式与口径隔离规则。
所有品牌、门店、城市均为虚构，金额为示意值。
用法: python gen_virtual_data.py [输出路径]
"""
import json, random, sys
from datetime import date, timedelta
from pathlib import Path

random.seed(20261219)

# ---- 虚构主数据 ----
BRAND = "示例餐饮连锁"          # 虚构品牌
CITIES = ["甲城", "乙城", "丙城", "丁城"]   # 虚构城市
STORE_NAMES = [
    "测试总店", "测试一店", "测试二店", "测试三店", "测试四店",
    "测试五店", "测试六店", "测试七店", "测试八店", "测试九店",
    "测试十店", "测试十一店",
]
CATEGORIES = ["主食粉面", "特色小吃", "饮品甜点", "套餐组合", "单点加料"]
ITEMS = {
    "主食粉面": ["招牌示例粉", "浓汤示例面", "清爽拌粉", "香辣示例粉"],
    "特色小吃": ["示例小酥肉", "黄金示例饼", "爽口示例菜"],
    "饮品甜点": ["示例酸梅汤", "手作示例茶", "示例甜品"],
    "套餐组合": ["双人示例套餐", "单人示例套餐", "家庭示例套餐"],
    "单点加料": ["加示例肉", "加示例蛋", "加示例菜"],
}
PLATFORMS = ["堂食", "淘宝闪购", "美团外卖", "京东外卖"]
PLAT_KEY = {"堂食": "dine", "淘宝闪购": "tb", "美团外卖": "mt", "京东外卖": "jd"}

DAYS = 15
START = date(2026, 12, 1)


def money(x):
    return round(x, 2)


def build_stores():
    stores = []
    for i, name in enumerate(STORE_NAMES):
        city = CITIES[i % len(CITIES)]
        base = random.uniform(18000, 52000)   # 示意营业额基数
        take_ratio = random.uniform(0.25, 0.55)
        take = base * take_ratio
        dine = base - take
        tb = take * random.uniform(0.35, 0.5)
        mt = take * random.uniform(0.25, 0.38)
        jd = take * random.uniform(0.08, 0.15)
        ot = take - tb - mt - jd
        stores.append({
            "n": name,
            "code": str(1001 + i),
            "c": city,
            "rev": money(base),
            "dine": money(dine),
            "take": money(take),
            "tb": money(tb), "mt": money(mt), "jd": money(jd), "ot": money(ot),
            "take_ratio": round(take_ratio * 100, 1),
            "bills": random.randint(300, 1200),
            "flow": random.randint(180, 900),
        })
    return stores


def build_daily(stores):
    """按日×渠道的趋势数据，总量与门店汇总对齐。"""
    out = []
    d0 = START
    for d in range(DAYS):
        day = d0 + timedelta(days=d)
        row = {"d": day.strftime("%Y%m%d"), "label": day.strftime("%m/%d")}
        for pk in ["all", "dine", "tb", "mt", "jd"]:
            if pk == "all":
                v = sum(s["rev"] for s in stores) / DAYS
            else:
                v = sum(s[pk] for s in stores) / DAYS
            row[pk] = money(v * random.uniform(0.85, 1.15))
        out.append(row)
    return out


def build_orders(stores, n_orders=6000):
    """
    订单级明细，用于计费拆解与下钻。
    字段遵循: 纯收 = 原价 - 商家优惠 - 平台服务费
             原价 = 商品 + 打包
             顾客支付 = 原价 - 商家优惠 - 平台补贴
    """
    orders = []
    cat_list = list(CATEGORIES)
    for k in range(n_orders):
        s = random.choice(stores)
        plat = random.choices(PLATFORMS, weights=[45, 22, 20, 13])[0]
        d = START + timedelta(days=random.randrange(DAYS))
        cat = random.choice(cat_list)
        item = random.choice(ITEMS[cat])
        goods = round(random.uniform(12, 68), 2)
        box = 0.0 if plat == "堂食" else round(random.uniform(1, 6), 2)
        original = money(goods + box)
        merch_discount = money(original * random.uniform(0, 0.35)) if plat != "堂食" else 0.0
        platform_sub = money(original * random.uniform(0, 0.12)) if plat != "堂食" else 0.0
        platform_fee = money(original * random.uniform(0.04, 0.12)) if plat != "堂食" else 0.0
        customer_pay = money(original - merch_discount - platform_sub)
        pure = money(original - merch_discount - platform_fee)
        hour = random.randint(10, 21)
        orders.append({
            "oid": f"V{k:06d}",
            "store": s["n"], "city": s["c"],
            "date": d.strftime("%Y%m%d"), "hour": hour,
            "plat": plat, "cat": cat, "item": item,
            "goods": goods, "box": box, "original": original,
            "merch_discount": merch_discount, "platform_sub": platform_sub,
            "platform_fee": platform_fee,
            "customer_pay": max(customer_pay, 0.01), "pure": pure,
        })
    return orders


def build_reconcile(stores):
    """平台账单 vs POS 支付的口径对照（示意差异）。"""
    rows = []
    for plat in ["淘宝闪购", "美团外卖", "京东外卖"]:
        pk = PLAT_KEY[plat]
        pos_pay = sum(s[pk] for s in stores)
        settle = pos_pay * random.uniform(0.88, 0.98)
        rows.append({
            "plat": plat,
            "pos_pay": money(pos_pay),
            "settle": money(settle),
            "gap": money(pos_pay - settle),
        })
    return rows


def verify(orders):
    """验证核心恒等式，返回命中率。"""
    n = len(orders)
    ok_orig = sum(1 for o in orders if abs(o["original"] - (o["goods"] + o["box"])) <= 0.02)
    ok_pure = sum(1 for o in orders if abs(o["pure"] - (o["original"] - o["merch_discount"] - o["platform_fee"])) <= 0.02)
    ok_pay = sum(1 for o in orders if abs(o["customer_pay"] - (o["original"] - o["merch_discount"] - o["platform_sub"])) <= 0.02)
    return {
        "订单数": n,
        "原价=商品+打包": f"{ok_orig}/{n} ({ok_orig/n*100:.1f}%)",
        "纯收=原价-优惠-服务费": f"{ok_pure}/{n} ({ok_pure/n*100:.1f}%)",
        "顾客支付=原价-优惠-补贴": f"{ok_pay}/{n} ({ok_pay/n*100:.1f}%)",
    }


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / "assets" / "virtual_data.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    stores = build_stores()
    data = {
        "meta": {
            "brand": BRAND,
            "period": f"示例 {START.strftime('%m/%d')}-{(START+timedelta(days=DAYS-1)).strftime('%m/%d')}",
            "days": DAYS,
            "note": "全部为虚构测试数据，金额与门店均为示意值",
        },
        "stores": stores,
        "cities": CITIES,
        "categories": CATEGORIES,
        "items": ITEMS,
        "platforms": PLATFORMS,
        "daily": build_daily(stores),
        "orders": build_orders(stores),
        "reconcile": build_reconcile(stores),
    }
    data["verify"] = verify(data["orders"])
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"已生成: {out}")
    print("恒等式验证:", json.dumps(data["verify"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
