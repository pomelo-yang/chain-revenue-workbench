# -*- coding: utf-8 -*-
"""生成门店级成本与可控利润示例数据（全部虚构）。
方法：先设定门店可控利润率，按成本结构拆分，保证自洽与决策分化。
用法：python gen_cost_data.py [virtual_data.json] [输出 cost_data.json]
省略参数时按脚本相对位置读取 ../assets/virtual_data.json 并输出 ../assets/cost_data.json。
"""
import json, hashlib, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
BASE = Path(sys.argv[1]) if len(sys.argv) > 1 else ASSETS / "virtual_data.json"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ASSETS / "cost_data.json"
d = json.loads(BASE.read_text(encoding="utf-8"))
DAYS = 15

def jitter(code, salt):
    h = hashlib.md5((code + salt).encode()).hexdigest()
    return int(h[:4], 16) / 65535.0

# 成本项占可控成本比例（虚构行业经验值）
STRUCT = {'supply': 0.45, 'labor': 0.29, 'rent': 0.13,
          'decor': 0.06, 'utility': 0.05, 'net': 0.02}

rows = []
for s in d['stores']:
    rev = round(s['rev'], 2)
    code = s['code']
    # 目标可控利润率 6%~22%，两家店设为亏损
    margin = 6 + jitter(code, 'margin') * 16
    rows.append({'code': code, 'n': s['n'], 'c': s['c'], 'rev': rev, 'margin': margin})

# 营收最小与次小的两家设为亏损，制造决策看点
rows_sorted = sorted(rows, key=lambda x: x['rev'])
rows_sorted[0]['margin'] = -6.8
rows_sorted[1]['margin'] = -2.4

for r in rows:
    cost = round(r['rev'] * (1 - r['margin'] / 100), 2)
    parts = {}
    acc = 0
    keys = list(STRUCT.keys())
    for i, k in enumerate(keys):
        if i == len(keys) - 1:
            v = round(cost - acc, 2)
        else:
            v = round(cost * STRUCT[k], 2)
            acc += v
        parts[k] = v
    profit = round(r['rev'] - cost, 2)
    r.update(parts)
    r.update({
        'cost': cost, 'profit': profit,
        'margin': round(r['margin'], 1),
        'supply_rate': round(parts['supply'] / rev * 100, 1),
        'labor_rate': round(parts['labor'] / rev * 100, 1),
        'rent_rate': round(parts['rent'] / rev * 100, 1),
        'decor_rate': round(parts['decor'] / rev * 100, 1),
        'utility_rate': round(parts['utility'] / rev * 100, 1),
        'net_rate': round(parts['net'] / rev * 100, 1),
    })

tot = {k: round(sum(r[k] for r in rows), 2) for k in
       ['rev', 'supply', 'labor', 'rent', 'decor', 'utility', 'net', 'cost', 'profit']}
tot['margin'] = round(tot['profit'] / tot['rev'] * 100, 1)
be = sum(1 for r in rows if r['profit'] > 0)

out = {'meta': {'brand': '示例餐饮连锁', 'period': '示例 12/01-12/15',
                'days': DAYS, 'note': '全部虚构，仅用于模型演示'},
       'struct': STRUCT, 'stores': rows, 'total': tot, 'profitable_stores': be}
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print('输出:', OUT)
print('total rev', tot['rev'], 'cost', tot['cost'], 'profit', tot['profit'], 'margin', tot['margin'])
print('profitable', be, '/', len(rows))
for r in sorted(rows, key=lambda x: -x['margin']):
    print(r['n'], r['margin'], '%', 'rev', r['rev'], 'profit', r['profit'])
