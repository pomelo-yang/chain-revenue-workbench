# -*- coding: utf-8 -*-
"""
计费恒等式验证器 - 通用可复用
对任意订单级数据验证三条核心恒等式，输出命中率与字段构成系数。
用于接入新数据源时的口径体检。
用法: python verify_identities.py <data.json> [--orders 订单数组键名]
"""
import json, sys
from pathlib import Path

DEFAULTS = {
    "original": "original", "goods": "goods", "box": "box",
    "pure": "pure", "merch_discount": "merch_discount",
    "platform_fee": "platform_fee", "platform_sub": "platform_sub",
    "customer_pay": "customer_pay",
}


def rate(rows, fn, tol=0.02):
    if not rows:
        return "0/0"
    ok = sum(1 for r in rows if abs(fn(r)) <= tol)
    return f"{ok}/{len(rows)} ({ok/len(rows)*100:.2f}%)"


def verify(rows, m=DEFAULTS):
    return {
        "订单数": len(rows),
        "原价=商品+打包": rate(rows, lambda r: r[m["original"]] - (r[m["goods"]] + r[m["box"]])),
        "纯收=原价-商家优惠-平台服务费": rate(rows, lambda r: r[m["pure"]] - (r[m["original"]] - r[m["merch_discount"]] - r[m["platform_fee"]])),
        "顾客支付=原价-商家优惠-平台补贴": rate(rows, lambda r: r[m["customer_pay"]] - (r[m["original"]] - r[m["merch_discount"]] - r[m["platform_sub"]])),
    }


def totals(rows, m=DEFAULTS):
    keys = ["original", "merch_discount", "platform_fee", "platform_sub", "customer_pay", "pure"]
    t = {k: round(sum(r[m[k]] for r in rows), 2) for k in keys}
    t["校验_原价减优惠减费"] = round(t["original"] - t["merch_discount"] - t["platform_fee"], 2)
    t["校验_与纯收差"] = round(t["校验_原价减优惠减费"] - t["pure"], 2)
    return t


def main():
    p = Path(sys.argv[1])
    key = "orders"
    if "--orders" in sys.argv:
        key = sys.argv[sys.argv.index("--orders") + 1]
    d = json.loads(p.read_text(encoding="utf-8"))
    rows = d[key] if isinstance(d, dict) else d
    print("=== 恒等式命中率 ===")
    print(json.dumps(verify(rows), ensure_ascii=False, indent=1))
    print("=== 总账守恒 ===")
    print(json.dumps(totals(rows), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
