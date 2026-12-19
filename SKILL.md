---
slug: chain-revenue-workbench
displayName: 连锁餐饮营收全链路工作台
summary: 从虚拟或真实报表出发，完成数据清洗、计费恒等式体检、口径隔离、账面对照，并生成带全局联动与多级下钻的单文件 HTML 驾驶舱成品。
version: 1.0.0
author: WorkBuddy 用户
license: MIT

name: chain-revenue-workbench
description: 连锁餐饮营收数据治理与驾驶舱的全链路工作台。从原始报表或虚拟数据出发，完成数据清洗、计费恒等式体检、口径隔离、账面对照，并生成带全局联动与多级下钻的单文件 HTML 驾驶舱成品。自带一套虚构的示例数据与成品界面用于展示。适用于需要端到端产出营收看板、验证计费规则、或演示连锁餐饮数据治理能力的场景。所有品牌、门店、金额均为虚构，不含真实信息。
agent_created: true
---

# 连锁餐饮营收全链路工作台

## 用途

把连锁餐饮营收数据从原始状态一路处理成可交付的驾驶舱成品，覆盖数据生成、清洗、恒等式体检、口径隔离、账面对照与界面构建全链路。自带虚构示例数据和成品界面，可直接演示。

与 `chain-revenue-playbook` 的关系：本 Skill 是全链路执行层，playbook 是方法论前置层。动手前须先加载 playbook 的方法论文档，按其中的规则判断口径、推导公式、标注证据。本 Skill 的 `references/methodology/` 是 playbook 知识库的随包副本，两者内容一致。

## 前置条件

1. 先加载方法论知识库 `chain-revenue-playbook`（或其随包副本 `references/methodology/`），确认规则后再处理数据。
2. 按 `references/methodology/data-source-acquisition.md` 判断数据入口档位：有开放 API 可全自动，无 API 只能静态上传后做清洗整理合规。
3. 明确口径：运营口径、结算口径、POS 口径分存，禁止混加。

## 资源结构

```
scripts/
  gen_virtual_data.py      生成一套自洽的虚构示例数据
  verify_identities.py     对任意订单数据验证三条计费恒等式与总账守恒
  build_dashboard.py       从数据 JSON 生成单文件 HTML 驾驶舱
assets/
  virtual_data.json        虚构示例数据（12 门店 / 6000 单 / 15 天）
  营收驾驶舱_示例成品.html  虚构数据驱动的成品界面
references/
  methodology/             方法论知识库前置层（9 份文档）
```

## 使用方式

### 场景一：演示或交付示例成品

直接打开 `assets/营收驾驶舱_示例成品.html`。界面含 KPI、渠道趋势与结构、门店/菜品/品类 TOP 榜、下单时段分布、多级下钻、平台账面对照、恒等式自检。全部数据虚构，可直接展示或交付。

### 场景二：接入新数据

1. 用 `verify_identities.py` 对新数据做恒等式体检，确认字段口径。字段键名不同时用 `--orders` 指定数组，或在脚本内调整字段映射。
2. 按 `references/methodology/data-cleaning.md` 完成清洗、隔离、合规。
3. 把数据整理成与 `virtual_data.json` 相同的结构（meta / stores / daily / orders / reconcile / verify）。
4. 用 `build_dashboard.py` 生成新 HTML。品牌、门店名由数据层提供，脚本本身不含品牌信息。

### 场景三：调整或扩展界面

`build_dashboard.py` 的 `TPL` 是完整 HTML 模板，数据以 JSON 注入 `__DATA__`。修改样式、版块或渲染函数后重新运行即可。新增版块时确认渲染函数读取过滤后数据池 `pool()`，避免联动失效。

## 高复用边界

只沉淀与品牌无关的能力：数据生成规则、恒等式验证、口径隔离、账面对照、驾驶舱构建。品牌配置、门店代码、logo、真实数据一律留在数据层，不进入脚本与方法论正文。

## 脱敏要求

介绍文档、脚本、数据、成品界面均不得出现任何真实品牌、门店、人员、账号信息。新增示例时一律使用测试品牌与示意值。交付前执行全文扫描确认。

## 组合与发布

本 Skill 已内置方法论前置层，可独立分发。升级方法论时同步更新 `references/methodology/`。按用户发布规则，本地构建与打包可进行，向外发布须等明确指令。
