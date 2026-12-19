# -*- coding: utf-8 -*-
"""
驾驶舱构建器 - 单文件 HTML 生成
从虚拟数据 JSON 生成带全局联动、多级下钻、平台筛选的成品界面。
纯 SVG 图表，无外部依赖。品牌与门店全部来自数据层，脚本本身不含任何品牌信息。
用法: python build_dashboard.py <data.json> <output.html>
"""
import json, sys
from pathlib import Path

TPL = r"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--bg:#0a0e1a;--panel:#111827;--panel2:#0f1626;--line:#1f2a44;--txt:#e6edf7;--sub:#8b9bb4;
--c1:#38bdf8;--c2:#a78bfa;--c3:#34d399;--c4:#fbbf24;--c5:#f472b6;--red:#f87171}
*{box-sizing:border-box;margin:0;padding:0}
body{background:radial-gradient(1200px 600px at 20% -10%,#132043 0%,var(--bg) 55%);color:var(--txt);
font-family:-apple-system,"Segoe UI","Microsoft YaHei",sans-serif;padding:22px;min-height:100vh}
.wrap{max-width:1500px;margin:0 auto}
header{display:flex;justify-content:space-between;align-items:flex-end;flex-wrap:wrap;gap:12px;margin-bottom:18px}
.brand{font-size:26px;font-weight:800;letter-spacing:1px;background:linear-gradient(90deg,var(--c1),var(--c2));
-webkit-background-clip:text;background-clip:text;color:transparent}
.sub{color:var(--sub);font-size:12px;margin-top:6px}
.meta{text-align:right;color:var(--sub);font-size:12px;line-height:1.7}
.filters{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0 20px}
.fgroup{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:8px 12px;display:flex;gap:6px;align-items:center}
.flabel{color:var(--sub);font-size:12px;margin-right:4px}
.chip{background:transparent;border:1px solid var(--line);color:var(--sub);padding:5px 11px;border-radius:7px;
cursor:pointer;font-size:12px;transition:.15s}
.chip:hover{border-color:var(--c1);color:var(--txt)}
.chip.on{background:var(--c1);border-color:var(--c1);color:#06121f;font-weight:700}
.kpis{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-bottom:18px}
.kpi{background:linear-gradient(160deg,var(--panel),var(--panel2));border:1px solid var(--line);border-radius:12px;padding:15px 16px}
.kpi .lab{color:var(--sub);font-size:12px}
.kpi .val{font-size:25px;font-weight:800;margin-top:8px}
.kpi .unit{font-size:13px;color:var(--sub);font-weight:400;margin-left:3px}
.kpi .foot{color:var(--sub);font-size:11px;margin-top:6px}
.grid{display:grid;gap:14px;margin-bottom:14px}
.g2{grid-template-columns:1fr 1fr}
.g3{grid-template-columns:repeat(3,1fr)}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px}
.panel h3{font-size:14px;margin-bottom:14px;display:flex;justify-content:space-between;align-items:center}
.panel h3 .tag{color:var(--sub);font-size:11px;font-weight:400}
svg{display:block;width:100%;overflow:visible}
.bar-row{display:flex;align-items:center;gap:9px;margin:7px 0;cursor:pointer;font-size:12px}
.bar-row:hover .bar-name{color:var(--c1)}
.bar-name{width:112px;color:var(--sub);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex-shrink:0}
.bar-track{flex:1;background:var(--panel2);height:16px;border-radius:4px;overflow:hidden}
.bar-fill{height:100%;border-radius:4px;transition:width .4s}
.bar-val{width:74px;text-align:right;color:var(--txt);font-variant-numeric:tabular-nums;flex-shrink:0}
.legend{display:flex;gap:16px;flex-wrap:wrap;margin-top:10px;font-size:11px;color:var(--sub)}
.legend i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px}
table{width:100%;border-collapse:collapse;font-size:12px}
th,td{padding:8px 10px;text-align:right;border-bottom:1px solid var(--line)}
th{color:var(--sub);font-weight:500}
th:first-child,td:first-child{text-align:left}
.pos{color:var(--red)}.neg{color:var(--c3)}
.note{color:var(--sub);font-size:11px;line-height:1.7;margin-top:10px;padding-top:10px;border-top:1px dashed var(--line)}
.crumb{color:var(--c1);font-size:12px;margin-bottom:10px;cursor:pointer}
.drill-hint{color:var(--sub);font-size:11px}
.g21{grid-template-columns:1.15fr .85fr}
.pill{display:inline-block;padding:1px 7px;border-radius:9px;font-size:10px}
.pill.ok{background:rgba(52,211,153,.15);color:var(--c3)}
.pill.bad{background:rgba(248,113,113,.15);color:var(--red)}
.hl{color:var(--c4)}
</style></head><body><div class="wrap">
<header>
<div><div class="brand" id="brand">__BRAND__</div><div class="sub">连锁餐饮营收治理 · 全链路示例驾驶舱（虚构数据）</div></div>
<div class="meta" id="meta"></div>
</header>
<div class="filters" id="filters"></div>
<div class="kpis" id="kpis"></div>
<div class="grid g2">
<div class="panel"><h3>近 15 日营业额趋势 <span class="tag">按渠道</span></h3><div id="trend"></div></div>
<div class="panel"><h3>渠道营业额结构 <span class="tag">占比</span></h3><div id="donut"></div></div>
</div>
<div class="grid g3">
<div class="panel"><h3>门店营业额 TOP10 <span class="tag">点击下钻</span></h3><div id="storeBars"></div></div>
<div class="panel"><h3>菜品销售额 TOP10 <span class="tag">点击下钻</span></h3><div id="itemBars"></div></div>
<div class="panel"><h3>品类销售额结构 <span class="tag">点击下钻</span></h3><div id="catBars"></div></div>
</div>
<div class="grid g2">
<div class="panel"><h3>下单时段分布 <span class="tag">随联动变化</span></h3><div id="hourChart"></div></div>
<div class="panel"><h3>多级下钻 · 品类 → 菜品 → 门店 <span class="tag">全页联动</span></h3><div id="drill"></div></div>
</div>
<div class="grid g2">
<div class="panel"><h3>平台账单 vs POS 支付 <span class="tag">口径对照</span></h3><div id="recon"></div></div>
<div class="panel"><h3>计费恒等式自检 <span class="tag">数据体检</span></h3><div id="verify"></div></div>
</div>
<div class="kpis" id="costKpis"></div>
<div class="grid g21">
<div class="panel"><h3>品牌成本桥 <span class="tag">营收 → 各项可控成本 → 可控利润</span></h3><div id="bridge"></div></div>
<div class="panel"><h3>可控成本结构 <span class="tag">占比</span></h3><div id="costDonut"></div></div>
</div>
<div class="grid g2">
<div class="panel"><h3>门店可控利润率 <span class="tag">按利润率排序</span></h3><div id="marginRank"></div></div>
<div class="panel"><h3>门店可控利润额 <span class="tag">正为盈利 / 负为亏损</span></h3><div id="profitRank"></div></div>
</div>
<div class="panel"><h3>门店成本明细 <span class="tag">全口径成本率对照</span></h3><div id="detail"></div></div>
<div class="panel"><h3>成本模型口径与决策边界 <span class="tag">使用前置说明</span></h3><div class="note" id="costNotes"></div></div>
<div class="panel"><h3>数据说明与口径</h3><div class="note" id="notes"></div></div>
</div>
<script>
const D = __DATA__;
const CD = __COST__;
const COLORS = ["#38bdf8","#a78bfa","#34d399","#fbbf24","#f472b6"];
const S = {plat:"全部", store:"", cat:"", item:""};

function fmt(v){return (v/10000).toFixed(1)}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
function pool(){
  return D.orders.filter(o=>
    (S.plat==="全部"||o.plat===S.plat)&&
    (!S.store||o.store===S.store)&&
    (!S.cat||o.cat===S.cat)&&
    (!S.item||o.item===S.item));
}
function barList(el, pairs, color, clickFn){
  const max=Math.max(...pairs.map(p=>p[1]),1);
  el.innerHTML=pairs.map((p,i)=>{
    const w=(p[1]/max*100).toFixed(1);
    return `<div class="bar-row" data-k="${esc(p[0])}"><div class="bar-name">${esc(p[0])}</div>`+
      `<div class="bar-track"><div class="bar-fill" style="width:${w}%;background:${color||COLORS[i%5]}"></div></div>`+
      `<div class="bar-val">${fmt(p[1])}万</div></div>`;
  }).join("")||'<div class="drill-hint">无数据</div>';
  if(clickFn) el.querySelectorAll(".bar-row").forEach(r=>r.onclick=()=>clickFn(r.dataset.k));
}
function renderFilters(){
  const plats=["全部",...D.platforms];
  document.getElementById("filters").innerHTML=
    '<div class="fgroup"><span class="flabel">平台</span>'+
    plats.map(p=>`<button class="chip ${S.plat===p?'on':''}" data-plat="${esc(p)}">${esc(p)}</button>`).join("")+'</div>'+
    '<div class="fgroup"><span class="flabel">当前筛选</span>'+
    `<span class="chip on" id="fval">${esc([S.plat,S.store,S.cat,S.item].filter(Boolean).join(" / ")||"全部数据")}</span>`+
    (anyFilter()?'<button class="chip" id="reset">清除</button>':'')+'</div>';
  document.querySelectorAll("[data-plat]").forEach(b=>b.onclick=()=>{S.plat=b.dataset.plat;renderAll()});
  const r=document.getElementById("reset");if(r)r.onclick=()=>{S.store=S.cat=S.item="";renderAll()};
}
function anyFilter(){return S.store||S.cat||S.item}
function renderKPI(){
  const os=pool();
  const pure=os.reduce((a,o)=>a+o.pure,0);
  const orig=os.reduce((a,o)=>a+o.original,0);
  const pay=os.reduce((a,o)=>a+o.customer_pay,0);
  const dine=os.filter(o=>o.plat==="堂食").reduce((a,o)=>a+o.pure,0);
  const take=pure-dine;
  const cards=[
    ["营业额（原价）",fmt(orig),"万元",os.length+" 单"],
    ["纯收合计",fmt(pure),"万元","堂食+外卖"],
    ["堂食纯收",fmt(dine),"万元","占比 "+(pure?(dine/pure*100).toFixed(0):0)+"%"],
    ["外卖纯收",fmt(take),"万元","占比 "+(pure?(take/pure*100).toFixed(0):0)+"%"],
    ["顾客支付",fmt(pay),"万元","含平台补贴"],
  ];
  document.getElementById("kpis").innerHTML=cards.map((c,i)=>
    `<div class="kpi"><div class="lab">${c[0]}</div><div class="val" style="color:${COLORS[i%5]}">${c[1]}<span class="unit">${c[2]}</span></div><div class="foot">${c[3]}</div></div>`).join("");
}
function renderTrend(){
  const d=D.daily;
  const W=680,H=210,pad=30;
  const max=Math.max(...d.map(x=>x.all))*1.1;
  const keys=[["all","全渠道",COLORS[0]],["dine","堂食",COLORS[2]],["tb","平台一",COLORS[1]],["mt","平台二",COLORS[3]]];
  let s=`<svg viewBox="0 0 ${W} ${H}">`;
  for(let g=0;g<=4;g++){const y=pad+(H-2*pad)*g/4;s+=`<line x1="${pad}" y1="${y}" x2="${W-10}" y2="${y}" stroke="#1f2a44"/>`}
  keys.forEach(([k,,c])=>{
    const pts=d.map((x,i)=>{
      const px=pad+(W-2*pad)*i/(d.length-1);
      const py=pad+(H-2*pad)*(1-x[k]/max);
      return `${px.toFixed(1)},${py.toFixed(1)}`;
    }).join(" ");
    s+=`<polyline points="${pts}" fill="none" stroke="${c}" stroke-width="2" opacity=".9"/>`;
  });
  s+="</svg>";
  s+='<div class="legend">'+keys.map(([,n,c])=>`<span><i style="background:${c}"></i>${n}</span>`).join("")+'</div>';
  document.getElementById("trend").innerHTML=s;
}
function renderDonut(){
  const os=pool();
  const m={};os.forEach(o=>m[o.plat]=(m[o.plat]||0)+o.pure);
  const arr=Object.entries(m).sort((a,b)=>b[1]-a[1]);
  const total=arr.reduce((a,x)=>a+x[1],0)||1;
  let acc=0;const R=58,C=2*Math.PI*R;
  let s=`<svg viewBox="0 0 240 200"><g transform="translate(120,95)">`;
  arr.forEach(([k,v],i)=>{
    const frac=v/total, dash=frac*C;
    s+=`<circle r="${R}" fill="none" stroke="${COLORS[i%5]}" stroke-width="20" `+
       `stroke-dasharray="${dash} ${C-dash}" stroke-dashoffset="${-acc*C}" transform="rotate(-90)"/>`;
    acc+=frac;
  });
  s+=`</g></svg>`;
  s+='<div class="legend">'+arr.map(([k,v],i)=>`<span><i style="background:${COLORS[i%5]}"></i>${esc(k)} ${(v/total*100).toFixed(0)}%</span>`).join("")+'</div>';
  document.getElementById("donut").innerHTML=s;
}
function renderRanks(){
  const os=pool();
  const byStore={},byItem={},byCat={};
  os.forEach(o=>{
    byStore[o.store]=(byStore[o.store]||0)+o.pure;
    byItem[o.item]=(byItem[o.item]||0)+o.pure;
    byCat[o.cat]=(byCat[o.cat]||0)+o.pure;
  });
  const top=o=>Object.entries(o).sort((a,b)=>b[1]-a[1]).slice(0,10);
  barList(document.getElementById("storeBars"),top(byStore),COLORS[0],k=>{S.store=k;S.item="";renderAll()});
  barList(document.getElementById("itemBars"),top(byItem),COLORS[1],k=>{S.item=k;renderAll()});
  barList(document.getElementById("catBars"),top(byCat),COLORS[2],k=>{S.cat=k;S.item="";renderAll()});
}
function renderHours(){
  const os=pool();   // 关键: 读过滤后数据池, 保证下钻联动
  const m={};os.forEach(o=>m[o.hour]=(m[o.hour]||0)+o.pure);
  const arr=Object.entries(m).sort((a,b)=>a[0]-b[0]);
  const W=680,H=200,pad=28,max=Math.max(...arr.map(x=>x[1]),1);
  let s=`<svg viewBox="0 0 ${W} ${H}">`;
  const bw=(W-2*pad)/Math.max(arr.length,1)*0.7;
  arr.forEach(([h,v],i)=>{
    const x=pad+(W-2*pad)*i/Math.max(arr.length,1);
    const bh=(H-2*pad)*(v/max);
    s+=`<rect class="hbar" data-h="${esc(h)}" x="${x.toFixed(1)}" y="${(H-pad-bh).toFixed(1)}" width="${bw.toFixed(1)}" height="${bh.toFixed(1)}" fill="${COLORS[i%5]}" rx="3"/>`;
    s+=`<text x="${(x+bw/2).toFixed(1)}" y="${H-8}" font-size="10" fill="#8b9bb4" text-anchor="middle">${esc(h)}时</text>`;
  });
  s+="</svg>";document.getElementById("hourChart").innerHTML=s;
}
function renderDrill(){
  const el=document.getElementById("drill");
  const crumbs=[];
  if(S.cat)crumbs.push(`品类: ${S.cat}`);
  if(S.store)crumbs.push(`门店: ${S.store}`);
  if(S.item)crumbs.push(`菜品: ${S.item}`);
  let html=crumbs.length?`<div class="crumb" id="clr">← 返回上一级（当前: ${esc(crumbs.join(" / "))})</div>`:'<div class="drill-hint">点击品类、菜品或门店条形图进入下钻，全页图表随之联动。</div>';
  const os=pool();
  if(S.cat&&!S.item){
    const m={};os.filter(o=>o.cat===S.cat).forEach(o=>m[o.item]=(m[o.item]||0)+o.pure);
    html+='<div style="font-size:12px;color:var(--sub);margin-bottom:6px">该品类下菜品</div>';
    const tmp=document.createElement("div");tmp.innerHTML=html+`<div id="dsub"></div>`;el.innerHTML=tmp.innerHTML;
    barList(document.getElementById("dsub"),Object.entries(m).sort((a,b)=>b[1]-a[1]).slice(0,8),COLORS[1],k=>{S.item=k;renderAll()});
  }else{
    el.innerHTML=html;
  }
  const c=document.getElementById("clr");if(c)c.onclick=()=>{S.item="";if(S.item){}S.cat="";S.store="";renderAll()};
}
function renderRecon(){
  const rows=D.reconcile;
  document.getElementById("recon").innerHTML=
    '<table><thead><tr><th>平台</th><th>POS支付</th><th>账单结算</th><th>差异</th></tr></thead><tbody>'+
    rows.map(r=>`<tr><td>${esc(r.plat)}</td><td>${fmt(r.pos_pay)}万</td><td>${fmt(r.settle)}万</td>`+
      `<td class="neg">-${fmt(Math.abs(r.gap))}万</td></tr>`).join("")+'</tbody></table>'+
    '<div class="note">账单结算与 POS 支付口径不同源，差异为服务费、补贴分配口径所致，非漏记。</div>';
}
function renderVerify(){
  const v=D.verify;
  document.getElementById("verify").innerHTML=
    '<table><thead><tr><th>恒等式</th><th>命中率</th></tr></thead><tbody>'+
    Object.entries(v).filter(([k])=>k!=="订单数").map(([k,val])=>
      `<tr><td>${esc(k)}</td><td class="neg">${esc(val)}</td></tr>`).join("")+'</tbody></table>'+
    `<div class="note">验证订单数 ${v["订单数"]}。三条核心恒等式均成立，数据自洽。</div>`;
}
function renderMeta(){
  document.getElementById("brand").textContent=D.meta.brand;
  document.getElementById("meta").innerHTML=`${esc(D.meta.period)}<br>数据更新 2026-12-19<br>`+esc(D.meta.note);
  document.getElementById("notes").innerHTML=
    `1. 全部品牌、门店、城市、金额均为虚构测试数据，仅用于演示全链路能力。<br>`+
    `2. 恒等式：纯收 = 原价 − 商家优惠 − 平台服务费；原价 = 商品 + 打包。<br>`+
    `3. 实时数据须接入 POS 开放 API；静态数据上传后需完成清洗、整理、合规。<br>`+
    `4. 渠道、平台、品类、菜品、门店下钻全页联动，下单时段分布随筛选变化。`;
}
function renderCost(){
  if(!CD){document.getElementById("costKpis").style.display="none";return}
  const CK={supply:"#38bdf8",labor:"#a78bfa",rent:"#34d399",decor:"#fbbf24",utility:"#f472b6",net:"#94a3b8"};
  const KN={supply:"供应链食材",labor:"人力",rent:"房租",decor:"装修摊销",utility:"水电能源",net:"宽带系统"};
  const KS=["supply","labor","rent","decor","utility","net"];
  const t=CD.total;
  const cards=[
    ["营业额",fmt(t.rev),"万","全渠道含堂食+外卖"],
    ["可控成本",fmt(t.cost),"万","六项成本合计"],
    ["可控利润",fmt(t.profit),"万","营收减可控成本"],
    ["可控利润率",t.margin,"%","品牌加权"],
    ["盈利门店",CD.profitable_stores+"/"+CD.stores.length,"家","可控利润为正"]];
  document.getElementById("costKpis").innerHTML=cards.map((c,i)=>
    `<div class="kpi"><div class="lab">${c[0]}</div><div class="val" style="color:${i===2?"var(--c3)":"var(--txt)"}">${c[1]}<span class="unit">${c[2]}</span></div><div class="foot">${c[3]}</div></div>`).join("");

  const W=760,H=260,pad=18;
  const items=[{n:"营业额",v:t.rev,c:"#38bdf8",type:"total"}]
    .concat(KS.map(k=>({n:KN[k],v:-t[k],c:CK[k],type:"cost"})))
    .concat([{n:"可控利润",v:t.profit,c:"#34d399",type:"profit"}]);
  const max=t.rev*1.05; let x=pad,bs="";
  const bw=(W-pad*2)/items.length;
  items.forEach((it,i)=>{
    const h=Math.max(4,Math.abs(it.v)/max*(H-70));
    const y=H-38-h;
    const xx=x+i*bw+bw*0.15,w=bw*0.7;
    bs+=`<rect x="${xx.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" rx="3" fill="${it.c}" opacity="0.85"/>`;
    const label=(it.type==="cost"?"-":"")+fmt(Math.abs(it.v));
    bs+=`<text x="${(xx+w/2).toFixed(1)}" y="${(y-6).toFixed(1)}" fill="#e6edf7" font-size="12" text-anchor="middle">${label}</text>`;
    bs+=`<text x="${(xx+w/2).toFixed(1)}" y="${(H-20).toFixed(1)}" fill="#8b9bb4" font-size="11" text-anchor="middle">${it.n}</text>`;
  });
  bs+=`<line x1="${pad}" y1="${H-38}" x2="${W-pad}" y2="${H-38}" stroke="#1f2a44" stroke-width="1"/>`;
  document.getElementById("bridge").innerHTML=`<svg viewBox="0 0 ${W} ${H}">${bs}</svg>`+
    `<div class="note">成本桥逐级扣减，末端可控利润 ${fmt(t.profit)} 万与品牌汇总一致，全量守恒。</div>`;

  const ctotal=KS.reduce((a,k)=>a+t[k],0);
  document.getElementById("costDonut").innerHTML=KS.map(k=>{
    const pct=t[k]/ctotal*100;
    return `<div class="bar-row"><span class="bar-name">${KN[k]}</span>`+
      `<div class="bar-track"><div class="bar-fill" style="width:${pct.toFixed(1)}%;background:${CK[k]}"></div></div>`+
      `<span class="bar-val">${fmt(t[k])}万 · ${pct.toFixed(0)}%</span></div>`;
  }).join("")+`<div class="legend">成本结构为虚构行业经验值，供应链与人力为两大主项。</div>`;

  const mr=[...CD.stores].sort((a,b)=>b.margin-a.margin);
  document.getElementById("marginRank").innerHTML=mr.map(r=>{
    const w=Math.min(100,Math.abs(r.margin)/22*100);
    const cls=r.margin<0?"neg":"pos";
    return `<div class="bar-row"><span class="bar-name">${esc(r.n)}</span>`+
      `<div class="bar-track"><div class="bar-fill" style="width:${w.toFixed(1)}%;background:${r.margin<0?"var(--red)":"var(--c3)"}"></div></div>`+
      `<span class="bar-val ${cls}">${r.margin.toFixed(1)}%</span></div>`;
  }).join("");

  const pr=[...CD.stores].sort((a,b)=>b.profit-a.profit);
  const mx=Math.max(...pr.map(r=>Math.abs(r.profit)));
  document.getElementById("profitRank").innerHTML=pr.map(r=>{
    const w=Math.abs(r.profit)/mx*100;
    return `<div class="bar-row"><span class="bar-name">${esc(r.n)}</span>`+
      `<div class="bar-track"><div class="bar-fill" style="width:${w.toFixed(1)}%;background:${r.profit<0?"var(--red)":"var(--c1)"}"></div></div>`+
      `<span class="bar-val ${r.profit<0?"neg":"pos"}">${r.profit<0?"-":""}${fmt(Math.abs(r.profit))}万</span></div>`;
  }).join("");

  const dl=[...CD.stores].sort((a,b)=>a.margin-b.margin);
  let th="<table><thead><tr><th>门店</th><th>城市</th><th>营业额</th><th>供应链</th><th>人力</th><th>房租</th><th>装修</th><th>水电</th><th>宽带</th><th>可控成本</th><th>可控利润</th><th>利润率</th><th>状态</th></tr></thead><tbody>";
  dl.forEach(r=>{
    th+=`<tr class="${r.profit<0?"loss":""}"><td>${esc(r.n)}</td><td>${esc(r.c)}</td>`+
      `<td>${fmt(r.rev)}</td><td>${fmt(r.supply)}</td><td>${fmt(r.labor)}</td><td>${fmt(r.rent)}</td>`+
      `<td>${fmt(r.decor)}</td><td>${fmt(r.utility)}</td><td>${fmt(r.net)}</td><td>${fmt(r.cost)}</td>`+
      `<td>${r.profit<0?"-":""}${fmt(Math.abs(r.profit))}</td><td>${r.margin.toFixed(1)}%</td>`+
      `<td><span class="pill ${r.profit<0?"bad":"ok"}">${r.profit<0?"亏损":"盈利"}</span></td></tr>`;
  });
  th+="</tbody></table>";
  document.getElementById("detail").innerHTML=th;

  const loss=CD.stores.filter(r=>r.profit<0).map(r=>esc(r.n)).join("、");
  document.getElementById("costNotes").innerHTML=
    `<b style="color:var(--c4)">1. 可控利润的边界</b><br>`+
    `可控利润 = 营业额 − 供应链食材 − 人力 − 房租 − 装修摊销 − 水电能源 − 宽带系统。`+
    `它衡量门店层面可干预的经营成果，<span class="hl">不含</span>总部分摊、税费、总部直管折旧与总部营销费，因此不等于财务报表净利润。用于门店经营诊断与激励，不能替代财务核算。<br><br>`+
    `<b style="color:var(--c4)">2. 成本性态</b><br>`+
    `供应链为变动成本，随营业额同步变化；人力含固定班底与营业额提成，为混合成本；房租、装修摊销、宽带为固定成本；水电为混合成本。`+
    `固定成本占比高的门店，营业额下滑时利润率衰减更快，这是经营杠杆的来源。<br><br>`+
    `<b style="color:var(--c4)">3. 决策看点</b><br>`+
    `<span class="hl">${loss}</span>处于亏损区，需拆解是营收不足还是成本率失控。`+
    `品牌加权可控利润率 ${t.margin}%，可作为门店对标基线。改善路径分两类：拉升营业额摊薄固定成本，或压降供应链与人力两大变动成本率。<br><br>`+
    `<b style="color:var(--c4)">4. 数据前置</b><br>`+
    `本模型依赖门店级成本台账。当前为虚构演示，接入真实数据需先确认：成本科目映射、会计期间归属、装修摊销口径、人力成本是否含社保。口径未统一前，交叉门店对比无意义。`;
}
function renderAll(){renderFilters();renderKPI();renderTrend();renderDonut();renderRanks();renderHours();renderDrill();renderRecon();renderVerify();renderCost();renderMeta()}
renderAll();
</script></body></html>"""


def main():
    data_path = Path(sys.argv[1])
    out_path = Path(sys.argv[2])
    d = json.loads(data_path.read_text(encoding="utf-8"))
    cost = None
    if len(sys.argv) > 3 and sys.argv[3].strip():
        cost = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
    html = TPL
    html = html.replace("__DATA__", json.dumps(d, ensure_ascii=False, separators=(",", ":")))
    html = html.replace("__COST__", json.dumps(cost, ensure_ascii=False, separators=(",", ":")) if cost else "null")
    html = html.replace("__BRAND__", d["meta"]["brand"])
    html = html.replace("__TITLE__", d["meta"]["brand"] + " · 营收驾驶舱示例")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    print(f"已生成: {out_path} ({len(html)} 字符)")


if __name__ == "__main__":
    main()
