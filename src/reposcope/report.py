"""Standalone interactive HTML report; no CDN, requests or code execution."""
import json


def render(report):
    data = json.dumps(report, ensure_ascii=True).replace("<", "\\u003c")
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>RepoScope · Codebase map</title>
<style>
:root{color-scheme:dark;--bg:#101722;--card:#172233;--text:#e7eef9;--muted:#9cacc1;--line:#33485d;--accent:#69aefc}
*{box-sizing:border-box}body{margin:0;font:15px system-ui;background:var(--bg);color:var(--text)}
main{max-width:1250px;margin:auto;padding:34px} h1,h2{letter-spacing:-.035em;margin-top:0}small,p{color:var(--muted)}
header{margin-bottom:24px}.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:18px 0}
.stat,section{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px}
.stat b{display:block;font-size:26px} .stat span{color:var(--muted);font-size:13px}
.layout{display:grid;grid-template-columns:2fr 1fr;gap:14px;align-items:start}
svg{width:100%;min-height:420px;border-radius:8px;background:#111a28}.node{cursor:pointer;stroke:#192739;stroke-width:2}
.edge{stroke:#456178;stroke-width:1.4;opacity:.5}.edge.active{stroke:var(--accent);stroke-width:2.5;opacity:1}
.node.active{fill:#f1a945}.muted{opacity:.19}input,button{font:inherit;color:var(--text);background:#101722;border:1px solid var(--line);border-radius:7px;padding:9px}
input{width:100%;margin:9px 0}table{width:100%;border-collapse:collapse}th,td{padding:10px 6px;text-align:left;border-bottom:1px solid var(--line);overflow-wrap:anywhere}
tbody tr{cursor:pointer}tbody tr:hover{background:#23354c}code{font-size:13px;overflow-wrap:anywhere}
@media(max-width:800px){main{padding:18px}.layout{grid-template-columns:1fr}.stats{grid-template-columns:repeat(2,1fr)}}
</style></head><body><main><header><h1>RepoScope</h1><p>Static Python import graph · inspect modules, dependency edges and upstream impact.</p></header>
<div id="stats" class="stats"></div><div class="layout"><section><h2>Dependency map</h2>
<p>Click a node to inspect its direct dependencies and upstream impact.</p>
<svg id="map" viewBox="0 0 760 470" aria-label="Dependency graph"></svg><p id="graphnote"></p></section>
<section><h2>Module inspector</h2><p id="detail">Select a module.</p><div id="deps"></div></section></div>
<section style="margin-top:14px"><h2>Module inventory</h2><input id="filter" placeholder="Filter module name or path" aria-label="Filter modules">
<table><thead><tr><th>Module</th><th>LOC</th><th>Fan-in</th><th>Fan-out</th></tr></thead><tbody id="rows"></tbody></table></section>
<section style="margin-top:14px"><h2>Cycle and parse diagnostics</h2><div id="diagnostics"></div></section><section style="margin-top:14px"><h2>Architecture policy and change set</h2><div id="policy"></div></section></main>
<script id="report" type="application/json">""" + data + """</script><script>
const d=JSON.parse(document.getElementById('report').textContent), ns='http://www.w3.org/2000/svg';
const E=(tag,text,parent)=>{const x=document.createElement(tag);if(text!==undefined)x.textContent=text;if(parent)parent.append(x);return x};
const S=(tag,attrs)=>{const x=document.createElementNS(ns,tag);for(const[k,v]of Object.entries(attrs))x.setAttribute(k,v);return x};
const stats=document.getElementById('stats');for(const[k,v]of [['Modules',d.summary.modules],['Dependencies',d.summary.edges],['Cycles',d.summary.cyclic_components],['Warnings',d.summary.warnings]]){const x=E('div',undefined,stats);x.className='stat';E('b',v,x);E('span',k,x)}
const svg=document.getElementById('map'),rows=document.getElementById('rows'),detail=document.getElementById('detail'),deps=document.getElementById('deps');
const byName=new Map(d.modules.map(m=>[m.module,m]));let selected=null;
const connected=d.modules.filter(m=>m.fan_in+m.fan_out>0);const candidates=connected.length?connected:d.modules;const displayed=candidates.slice().sort((a,b)=>(b.fan_in+b.fan_out)-(a.fan_in+a.fan_out)||a.module.localeCompare(b.module)).slice(0,100);
const xy=new Map();displayed.forEach((m,i)=>{const a=2*Math.PI*i/Math.max(1,displayed.length);const r=displayed.length===1?0:Math.min(175,105+displayed.length*4);xy.set(m.module,[380+1.57*r*Math.cos(a),235+r*Math.sin(a)])});
const defs=S('defs',{}),marker=S('marker',{id:'arrow',viewBox:'0 0 10 10',refX:9,refY:5,markerWidth:6,markerHeight:6,orient:'auto-start-reverse'});marker.append(S('path',{d:'M 0 0 L 10 5 L 0 10 z',fill:'#69aefc'}));defs.append(marker);svg.append(defs);
const edges=[];for(const e of d.edges){if(!xy.has(e.source)||!xy.has(e.target))continue;const [x1,y1]=xy.get(e.source),[x2,y2]=xy.get(e.target);
const dist=Math.hypot(x2-x1,y2-y1)||1, pad=15;const line=S('line',{x1,y1,x2:x2-(x2-x1)*pad/dist,y2:y2-(y2-y1)*pad/dist,class:'edge','marker-end':'url(#arrow)'});svg.append(line);edges.push([e,line])}
const nodes=[];for(const m of displayed){const [cx,cy]=xy.get(m.module);const circle=S('circle',{cx,cy,r:Math.min(13,6+Math.sqrt(m.fan_in+m.fan_out)),fill:'#69aefc',class:'node',tabindex:0,role:'button','aria-label':m.module});const title=S('title',{});title.textContent=m.module;circle.append(title);svg.append(circle);
circle.addEventListener('click',()=>select(m.module));circle.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();select(m.module)}});nodes.push([m,circle]);
if(displayed.length<=20){const txt=S('text',{x:cx+10,y:cy-8,fill:'#e7eef9','font-size':10});txt.textContent=m.module.split('.').pop();svg.append(txt)}}
document.getElementById('graphnote').textContent=displayed.length<candidates.length?'Map shows 100 most connected modules; inventory contains all modules.':connected.length&&connected.length<d.modules.length?'Map shows connected modules; isolated modules remain in the inventory. Arrows point from importer to imported module.':'Graph edge direction: importing module → imported module. The inspector shows exact names.';
function list(title,items){E('h3',title,deps);if(!items.length){E('p','None',deps);return}const ul=E('ul',undefined,deps);for(const item of items)E('li',item,ul)}
function select(name){selected=name;const m=byName.get(name);detail.textContent=m.module+' · '+m.path+' · '+m.lines+' lines';deps.replaceChildren();
const direct=d.edges.filter(e=>e.source===name).map(e=>e.target),incoming=d.edges.filter(e=>e.target===name).map(e=>e.source);
const affected=new Set([name]),queue=[name];for(let i=0;i<queue.length;i++){for(const e of d.edges)if(e.target===queue[i]&&!affected.has(e.source)){affected.add(e.source);queue.push(e.source)}}
affected.delete(name);list('Imports',direct);list('Imported by',incoming);list('Transitive upstream impact',[...affected].sort());list('Unresolved/external roots',m.external_imports);
for(const[e,l]of edges)l.setAttribute('class',e.source===name||e.target===name?'edge active':'edge muted');
for(const[n,c]of nodes)c.setAttribute('class',n.module===name?'node active':direct.includes(n.module)||affected.has(n.module)?'node':'node muted')}
function refresh(){const q=document.getElementById('filter').value.toLowerCase();rows.replaceChildren();
for(const m of d.modules.filter(x=>(x.module+' '+x.path).toLowerCase().includes(q))){const tr=E('tr',undefined,rows);tr.tabIndex=0;tr.addEventListener('click',()=>select(m.module));tr.addEventListener('keydown',e=>{if(e.key==='Enter')select(m.module)});E('td',m.module,tr);E('td',m.lines,tr);E('td',m.fan_in,tr);E('td',m.fan_out,tr)}}
document.getElementById('filter').addEventListener('input',refresh);refresh();
const diagnostic=document.getElementById('diagnostics');if(!d.cycles.length&&!d.warnings.length)E('p','No cycles or parse warnings found.',diagnostic);
for(const cycle of d.cycles)E('p','Cyclic component: '+cycle.join(' ↔ '),diagnostic);
for(const warning of d.warnings)E('p',warning.path+': '+warning.warning,diagnostic);
const policy=document.getElementById('policy');if(d.policy){E('h3',d.policy.passed?'Policy passed':'Policy failed',policy);for(const violation of d.policy.violations)E('p',JSON.stringify(violation),policy)}else E('p','No architecture policy was supplied.',policy);
if(d.comparison){E('h3','Compared with baseline',policy);for(const [key,items] of Object.entries(d.comparison))E('p',key.replaceAll('_',' ')+': '+items.length,policy)}
if(d.impact)select(d.impact.changed);
</script></body></html>"""
