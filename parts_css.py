# -*- coding: utf-8 -*-
"""
CSS styles for EnergoLab with 3D Workbench, 3D Anatomy Mode, and Grounding.
"""

CSS_CONTENT = r"""
:root{
  --bg:#0b1220;
  --panel:#111a2c;
  --panel2:#16213a;
  --border:#1e2a44;
  --text:#e2e8f0;
  --muted:#8b96ad;
  --accent:#22d3ee;
  --accent2:#818cf8;
  --green:#34d399;
  --amber:#fbbf24;
  --red:#f87171;
  --radius:14px;
}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Inter',-apple-system,'Segoe UI',sans-serif;background:var(--bg);color:var(--text);line-height:1.6;min-height:100vh}
button{cursor:pointer;font-family:inherit;border:none;background:none;color:inherit}
input,select{font-family:inherit}
::-webkit-scrollbar{width:9px;height:9px}
::-webkit-scrollbar-thumb{background:#24314f;border-radius:5px}
::-webkit-scrollbar-track{background:transparent}

.header{position:sticky;top:0;z-index:100;background:rgba(11,18,32,.92);backdrop-filter:blur(14px);border-bottom:1px solid var(--border)}
.hwrap{max-width:1600px;margin:0 auto;padding:12px 20px;display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.logo{display:flex;align-items:center;gap:11px}
.logo-badge{width:42px;height:42px;border-radius:12px;background:linear-gradient(135deg,#0ea5e9,#6366f1);display:flex;align-items:center;justify-content:center;font-size:22px;box-shadow:0 0 22px rgba(34,211,238,.45)}
.logo b{font-size:20px;font-weight:800;background:linear-gradient(90deg,#67e8f9,#a5b4fc);-webkit-background-clip:text;background-clip:text;color:transparent}
.logo small{display:block;font-size:11px;color:var(--muted);font-weight:500}
.hbtns{display:flex;align-items:center}
.hbtns [hidden],.logo small[hidden]{display:none}
.logo .net-chip{color:#fcd34d;font-weight:700}
.install-btn{padding:7px 12px;border-radius:10px;font-size:13px;font-weight:700;color:#a7f3d0;background:rgba(52,211,153,.12);border:1px solid rgba(52,211,153,.45);white-space:nowrap;transition:.2s}
.install-btn:hover{background:rgba(52,211,153,.24);color:#fff}
@media(max-width:1480px){.install-btn{padding:7px 10px}.install-btn span{display:none}}
.tabs{margin-left:auto;display:flex;gap:6px;flex-wrap:wrap}
.tab-main{padding:9px 17px;border-radius:10px;font-weight:600;font-size:14px;color:var(--muted);transition:.2s;border:1px solid transparent}
.tab-main:hover{color:var(--text);background:var(--panel)}
.tab-main.active{background:linear-gradient(135deg,#0ea5e9,#6366f1);color:#fff;box-shadow:0 4px 14px rgba(99,102,241,.4)}
.tab-main.special{background:rgba(34,211,238,.12);border:1px solid rgba(34,211,238,.35);color:var(--accent)}
.tab-main.special:hover{background:rgba(34,211,238,.22);color:#fff}
.tab-main.special.active{background:linear-gradient(135deg,#06b6d4,#3b82f6);color:#fff;box-shadow:0 4px 16px rgba(6,182,212,.45)}

.container{max-width:1600px;margin:0 auto;padding:20px}
.page{display:none;animation:fadeIn .35s}.page.active{display:block}
@keyframes fadeIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}

.builder{display:grid;grid-template-columns:250px 1fr 300px;gap:14px;align-items:start}
@media(max-width:1200px){.builder{grid-template-columns:215px 1fr;}.inspector{grid-column:1/-1}}
@media(max-width:820px){
  .builder{grid-template-columns:1fr}
  .lib{display:flex;flex-direction:row;gap:8px;overflow-x:auto;max-height:none;padding:10px;-webkit-overflow-scrolling:touch}
  .lib-cat{display:none}
  .lib-grid{display:flex;flex-direction:row;gap:8px}
  .lib-item{min-width:98px;flex-shrink:0}
  .container{padding:12px}
  .toolbar{gap:5px}.tb{padding:8px 10px;font-size:12px}
  .inspector{min-height:0}
  .th-grid,.lab-grid{grid-template-columns:1fr}
  .quiz-card{padding:20px}
  .sec-title{font-size:20px}
  .export-dropdown{left:auto;right:0}
}
.lib{background:var(--panel);border:1px solid var(--border);border-radius:var(--radius);padding:14px;max-height:calc(100vh - 120px);overflow-y:auto}
.lib-cat{font-size:11px;text-transform:uppercase;letter-spacing:1.2px;color:var(--muted);margin:14px 0 8px;font-weight:700}
.lib-cat:first-child{margin-top:2px}
.lib-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.lib-item{background:var(--panel2);border:1px solid var(--border);border-radius:11px;padding:8px 4px 6px;display:flex;flex-direction:column;align-items:center;gap:4px;transition:.18s;position:relative}
.lib-item:hover{border-color:var(--accent);transform:translateY(-2px);box-shadow:0 4px 14px rgba(34,211,238,.15)}
.lib-item.active{border-color:var(--accent);background:rgba(34,211,238,.12);box-shadow:0 0 0 1px var(--accent)}
.lib-item svg{width:74px;height:44px}
.lib-item span{font-size:10.5px;color:var(--muted);text-align:center;font-weight:600;line-height:1.25}
.lib-item:hover span{color:var(--text)}

.canvas-col{min-width:0}
.toolbar{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:10px;align-items:center}
.tb{padding:9px 14px;background:var(--panel);border:1px solid var(--border);border-radius:10px;font-weight:600;font-size:13px;color:var(--muted);transition:.18s;white-space:nowrap}
.tb:hover{color:var(--text);border-color:#33415e}
.tb.active{background:rgba(34,211,238,.15);border-color:var(--accent);color:var(--accent)}
.tb.power{background:linear-gradient(135deg,#059669,#10b981);color:#fff;border:none;box-shadow:0 4px 14px rgba(16,185,129,.35)}
.tb.power:hover{transform:translateY(-1px)}
.tb.stop{background:linear-gradient(135deg,#dc2626,#ef4444);color:#fff;border:none}
.tb.export{background:linear-gradient(135deg,#0ea5e9,#6366f1);color:#fff;border:none;box-shadow:0 4px 14px rgba(99,102,241,.3)}
.tb-sep{width:1px;height:26px;background:var(--border);margin:0 3px}

/* View switcher 2D / 3D */
.view-switch{display:inline-flex;background:var(--panel2);border:1px solid var(--border);border-radius:10px;padding:3px;gap:3px}
.view-btn{padding:6px 14px;border-radius:7px;font-size:12.5px;font-weight:700;color:var(--muted);transition:.2s}
.view-btn:hover{color:var(--text)}
.view-btn.active{background:linear-gradient(135deg,#0ea5e9,#6366f1);color:#fff;box-shadow:0 2px 10px rgba(14,165,233,.3)}

.export-wrap{position:relative;display:inline-block}
.export-dropdown{position:absolute;top:calc(100% + 6px);left:0;background:var(--panel);border:1px solid var(--border);border-radius:12px;min-width:250px;z-index:200;box-shadow:0 12px 32px rgba(0,0,0,.5);padding:6px;display:none;animation:fadeIn .2s}
.export-dropdown.open{display:block}
.export-dropdown button{display:flex;align-items:center;gap:10px;width:100%;text-align:left;padding:11px 14px;border-radius:9px;font-size:13.5px;font-weight:600;color:var(--text);transition:.15s}
.export-dropdown button:hover{background:var(--panel2);color:var(--accent)}
.export-dropdown button small{margin-left:auto;color:var(--muted);font-size:10.5px;font-weight:500}
.export-dropdown .sep{height:1px;background:var(--border);margin:5px 8px}

.canvas-wrap{background:var(--panel);border:1px solid var(--border);border-radius:var(--radius);overflow:hidden;position:relative;user-select:none;-webkit-user-select:none;min-height:540px}
#canvas{display:block;width:100%;height:auto;touch-action:none}
body.wire-mode #canvas{cursor:crosshair}body.place-mode #canvas{cursor:copy}body.del-mode #canvas{cursor:not-allowed}

/* 3D Workbench Container */
#container3D{position:relative;width:100%;height:680px;background:#060a12;overflow:hidden}
#canvas3d{width:100%!important;height:100%!important;display:block;outline:none}

.overlay-3d-bar{position:absolute;top:14px;left:14px;right:14px;display:flex;justify-content:space-between;gap:8px;pointer-events:none;z-index:10;flex-wrap:wrap}
.ov-group{display:flex;gap:6px;background:rgba(17,26,44,.85);backdrop-filter:blur(10px);padding:5px;border-radius:10px;border:1px solid rgba(30,42,68,.8);pointer-events:auto;box-shadow:0 8px 24px rgba(0,0,0,.4)}
.ov-btn{padding:7px 12px;border-radius:7px;font-size:12px;font-weight:700;color:var(--muted);transition:.18s;white-space:nowrap}
.ov-btn:hover{color:var(--text);background:var(--panel2)}
.ov-btn.active{background:rgba(34,211,238,.16);color:var(--accent);border:1px solid rgba(34,211,238,.4)}

.overlay-3d-legend{position:absolute;bottom:14px;left:14px;background:rgba(17,26,44,.85);backdrop-filter:blur(10px);padding:10px 14px;border-radius:12px;border:1px solid var(--border);font-size:12px;z-index:10;pointer-events:auto;max-width:320px;box-shadow:0 8px 24px rgba(0,0,0,.4)}
.leg-title{font-weight:800;font-size:12.5px;color:#a5f3fc;margin-bottom:6px;display:flex;align-items:center;gap:6px}
.leg-item{display:flex;align-items:center;gap:8px;margin-bottom:4px;color:var(--muted);line-height:1.35}
.leg-dot{width:10px;height:10px;border-radius:50%;flex-shrink:0}
.leg-dot.red{background:#ef4444;box-shadow:0 0 8px #ef4444}
.leg-dot.blue{background:#38bdf8;box-shadow:0 0 8px #38bdf8}
.leg-dot.green{background:#22c55e;box-shadow:0 0 8px #22c55e}
.leg-dot.gold{background:#fbbf24;box-shadow:0 0 8px #fbbf24}

.statusbar{margin-top:10px;display:flex;flex-direction:column;gap:6px;min-height:20px}
.msg{padding:11px 16px;border-radius:11px;font-size:14px;font-weight:600;border:1px solid;animation:fadeIn .3s}
.msg.error{background:rgba(248,113,113,.1);border-color:rgba(248,113,113,.45);color:#fca5a5}
.msg.warn{background:rgba(251,191,36,.09);border-color:rgba(251,191,36,.4);color:#fcd34d}
.msg.success{background:rgba(52,211,153,.1);border-color:rgba(52,211,153,.45);color:#6ee7b7}
.msg.info{background:rgba(34,211,238,.08);border-color:rgba(34,211,238,.3);color:#a5f3fc;font-weight:500}

.formula-card{margin-top:10px;background:var(--panel);border:1px solid rgba(52,211,153,.45);border-radius:var(--radius);padding:18px 22px;animation:fadeIn .35s}
.formula-card h4{color:#6ee7b7;margin-bottom:12px;font-size:15.5px}
.formula-card ol{margin-left:22px}
.formula-card li{margin-bottom:7px;font-size:14px}
.formula-card .fm{font-family:'Consolas','Menlo',monospace;background:var(--panel2);padding:2px 9px;border-radius:6px;color:#a5f3fc;font-size:13px;display:inline-block;margin:1px 0}

.inspector{background:var(--panel);border:1px solid var(--border);border-radius:var(--radius);padding:16px;min-height:300px}
.insp h3{font-size:16px;margin-bottom:8px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.badge{font-size:11px;background:rgba(34,211,238,.15);color:var(--accent);padding:2px 9px;border-radius:20px;font-weight:800}
.badge.pe{background:rgba(52,211,153,.15);color:var(--green)}
.badge.anode{background:rgba(248,113,113,.15);color:var(--red)}
.insp-info{font-size:12.5px;color:var(--muted);background:var(--panel2);border-radius:9px;padding:10px 12px;margin-bottom:12px;border-left:3px solid var(--accent2)}
.insp-math{font-size:12.5px;background:rgba(52,211,153,.08);border-left:3px solid var(--green);color:var(--text);border-radius:9px;padding:10px 12px;margin-bottom:12px}
.insp-math b{color:#6ee7b7}
.insp-empty ol,.insp-empty ul{margin:8px 0 16px 20px;font-size:13px;color:var(--muted)}
.insp-empty li{margin-bottom:5px}
.insp-empty h3{color:var(--accent);font-size:14.5px;margin:14px 0 4px}
.insp label{display:block;font-size:12px;color:var(--muted);margin:10px 0 4px;font-weight:600}
.insp input[type=number],.insp select{width:100%;padding:9px 12px;background:var(--panel2);border:1px solid var(--border);border-radius:9px;color:var(--text);font-size:14px}
.insp input:focus,.insp select:focus{outline:none;border-color:var(--accent)}
.insp-btns{display:flex;flex-direction:column;gap:7px;margin-top:14px}
.ib{padding:10px;border-radius:9px;font-weight:700;font-size:13px;background:var(--panel2);border:1px solid var(--border);transition:.18s}
.ib:hover{border-color:var(--accent);color:var(--accent)}
.ib.green{background:rgba(52,211,153,.14);border-color:rgba(52,211,153,.5);color:var(--green)}
.ib.red{background:rgba(248,113,113,.12);border-color:rgba(248,113,113,.45);color:var(--red)}
.ib.accent{background:linear-gradient(135deg,#0ea5e9,#6366f1);color:#fff;border:none;box-shadow:0 4px 14px rgba(14,165,233,.3)}

.scope-canvas{width:100%;height:160px;border-radius:10px;border:1px solid var(--border);display:block;margin-bottom:10px}
.scope-stats{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:12px}
.scope-stat{background:var(--panel2);border-radius:8px;padding:7px 10px;font-size:12px;color:var(--muted)}
.scope-stat b{display:block;color:#34d399;font-size:14px}

/* SVG styles */
.lead{stroke:#94a3b8;stroke-width:2.5;stroke-linecap:round}
.stroke-main{stroke:#e2e8f0;stroke-width:2.5;fill:none;stroke-linecap:round;stroke-linejoin:round}
.stroke-accent{stroke:#22d3ee;stroke-width:3;fill:none;stroke-linecap:round}
.fill-main{fill:#e2e8f0}
.prop-text{fill:#7dd3fc;font-size:11px;font-weight:600}
.big-sym{fill:#e2e8f0;font-size:18px;font-weight:800}
.reading{fill:#34d399;font-size:12.5px;font-weight:800}
.comp-label{fill:#64748b;font-size:11px;font-weight:700}
.term{fill:#0b1220;stroke:#22d3ee;stroke-width:2;opacity:0;cursor:crosshair;transition:opacity .15s}
.comp:hover .term{opacity:.95}body.wire-mode .term{opacity:.5}
.term-hl{opacity:1!important;fill:#22d3ee}
.selbox{fill:none;stroke:#22d3ee;stroke-width:1.5;stroke-dasharray:6 4;opacity:.8}
.comp{cursor:grab}.comp:active{cursor:grabbing}
.wire{stroke:#5b6b8c;stroke-width:3;fill:none;stroke-linecap:round;stroke-linejoin:round;cursor:pointer}
.wire:hover{stroke:#f87171}
.wire.live{stroke:#22d3ee}
.wire.flow{stroke:#22d3ee;stroke-dasharray:10 7;animation:dashflow .8s linear infinite}
.wire.pe{stroke:#22c55e;stroke-dasharray:6 4}
/* mains wiring keeps the real insulation colours: L1 brown, L2 black (light outline), L3 grey, N blue */
.wire.ph-L1{stroke:#c98446}.wire.ph-L2{stroke:#0b0f17}.wire.ph-L3{stroke:#a3adbd}.wire.ph-N{stroke:#3b82f6}
.wire-case{stroke:#94a3b8;stroke-width:5;fill:none;stroke-linecap:round;stroke-linejoin:round;pointer-events:none}
.wire[class*="ph-"]:hover{stroke:#f87171}
@keyframes dashflow{to{stroke-dashoffset:-17}}
.rotor{transform-box:fill-box;transform-origin:center;animation:spin .8s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.ghostwire{stroke:#22d3ee;stroke-width:2.5;stroke-dasharray:7 5;fill:none;opacity:.8}

/* ================= 3D ANATOMY MODE ================= */
.an-page{position:relative;background:radial-gradient(ellipse at center,#0d182e 0%,#070c17 100%);border-radius:var(--radius);border:1px solid var(--border);overflow:hidden;min-height:780px}
.an-header{padding:18px 24px 12px;display:flex;align-items:flex-start;justify-content:space-between;gap:16px;flex-wrap:wrap;border-bottom:1px solid rgba(30,42,68,.7);background:rgba(11,18,32,.75);backdrop-filter:blur(10px)}
.an-title-wrap{display:flex;flex-direction:column;gap:3px}
.an-step{font-size:12px;font-weight:700;color:var(--accent);letter-spacing:1.4px;text-transform:uppercase}
.an-title{font-size:24px;font-weight:800;color:#f8fafc;letter-spacing:-.3px}
.an-right-stats{display:flex;flex-direction:column;align-items:flex-end;gap:8px}
.an-metric-badge{background:rgba(15,23,42,.8);border:1px solid rgba(56,189,248,.3);border-radius:10px;padding:6px 14px;font-size:13px;font-weight:700;color:#e2e8f0}
.an-metric-badge b{color:#38bdf8}

.an-layers{display:flex;gap:6px;flex-wrap:wrap}
.an-layer-pill{padding:5px 12px;border-radius:20px;font-size:12px;font-weight:700;cursor:pointer;transition:.18s;border:1px solid var(--border);background:var(--panel2);color:var(--muted)}
.an-layer-pill:hover{color:var(--text);border-color:var(--accent)}
.an-layer-pill.active{background:rgba(34,211,238,.18);border-color:var(--accent);color:#67e8f9;box-shadow:0 0 12px rgba(34,211,238,.25)}
.an-layer-pill.hidden{opacity:.45;text-decoration:line-through}

.an-viewport{position:relative;width:100%;height:600px;overflow:hidden}
#anatomyCanvas3d{width:100%!important;height:100%!important;display:block;outline:none}

/* Callout Overlay Layer */
.an-callout-overlay{position:absolute;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:20}
.an-cards-layer{position:absolute;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:25}
.an-card{position:absolute;background:rgba(14,23,42,.92);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border:1px solid rgba(56,189,248,.38);border-radius:12px;padding:12px 16px;max-width:280px;box-shadow:0 14px 34px rgba(0,0,0,.65);color:#e2e8f0;font-size:13px;line-height:1.45;pointer-events:auto;transition:transform .12s,opacity .2s;transform:translate(-50%,-50%)}
.an-card:hover{border-color:var(--accent);box-shadow:0 16px 40px rgba(14,165,233,.35);transform:translate(-50%,-53%)}
.an-card strong{color:#67e8f9;font-weight:700}
.an-card .card-pin{display:inline-block;width:8px;height:8px;border-radius:50%;background:#38bdf8;margin-right:6px;box-shadow:0 0 8px #38bdf8}

/* Hand Drag Hint */
.drag-hint{position:absolute;bottom:22px;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:11px;background:rgba(15,23,42,.88);backdrop-filter:blur(10px);padding:9px 20px;border-radius:30px;border:1px solid rgba(56,189,248,.3);color:#f1f5f9;font-size:13.5px;font-weight:700;pointer-events:none;transition:opacity .4s;z-index:30;box-shadow:0 10px 25px rgba(0,0,0,.5)}
.drag-hint.fade{opacity:0}

/* Bottom Controls */
.an-bottom-bar{padding:14px 22px;background:rgba(11,18,32,.85);border-top:1px solid var(--border);display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
.an-stepper{display:flex;align-items:center;gap:10px}
.an-step-btn{padding:9px 16px;border-radius:9px;font-size:13px;font-weight:700;background:var(--panel2);border:1px solid var(--border);color:var(--text);transition:.18s}
.an-step-btn:hover:not(:disabled){border-color:var(--accent);color:var(--accent)}
.an-step-btn:disabled{opacity:.4;cursor:not-allowed}
.an-step-dots{display:flex;gap:6px}
.an-dot{width:9px;height:9px;border-radius:50%;background:#24314f;transition:.2s;cursor:pointer}
.an-dot.active{background:var(--accent);transform:scale(1.25);box-shadow:0 0 10px var(--accent)}

.an-flow-toggles{display:flex;gap:8px}
.an-btn{padding:9px 15px;border-radius:9px;font-size:13px;font-weight:700;background:var(--panel2);border:1px solid var(--border);color:var(--text);transition:.18s;display:flex;align-items:center;gap:7px}
.an-btn:hover{border-color:var(--accent);color:var(--accent)}
.an-btn.active{background:rgba(34,211,238,.16);border-color:var(--accent);color:var(--accent);box-shadow:0 0 14px rgba(34,211,238,.2)}
.an-btn.primary{background:linear-gradient(135deg,#0ea5e9,#6366f1);color:#fff;border:none;box-shadow:0 4px 14px rgba(14,165,233,.3)}

/* Apparatus Quick Bar */
.an-picker-bar{display:flex;gap:7px;overflow-x:auto;padding:10px 22px;background:#090f1d;border-top:1px solid rgba(30,42,68,.6);-webkit-overflow-scrolling:touch}
.an-pick-item{padding:7px 13px;border-radius:8px;background:var(--panel2);border:1px solid var(--border);font-size:12px;font-weight:700;color:var(--muted);white-space:nowrap;transition:.18s}
.an-pick-item:hover{color:var(--text);border-color:var(--accent)}
.an-pick-item.active{background:linear-gradient(135deg,#0ea5e9,#6366f1);color:#fff;border-color:transparent;box-shadow:0 2px 10px rgba(14,165,233,.35)}

/* Theory, Labs, Quiz existing styles preserved */
.theory-sec{margin-bottom:34px}
.sec-title{font-size:23px;font-weight:800;margin-bottom:6px;display:flex;align-items:center;gap:11px}
.sec-title .ico{width:40px;height:40px;border-radius:11px;background:linear-gradient(135deg,#0ea5e9,#6366f1);display:flex;align-items:center;justify-content:center;font-size:20px;box-shadow:0 4px 14px rgba(99,102,241,.35)}
.sec-sub{color:var(--muted);font-size:14px;margin-bottom:18px}
.th-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:16px}
.th-card{background:var(--panel);border:1px solid var(--border);border-radius:var(--radius);padding:22px;transition:.25s;position:relative;overflow:hidden}
.th-card::before{content:"";position:absolute;top:0;left:0;right:0;height:3px;background:linear-gradient(90deg,var(--accent),var(--accent2))}
.th-card:hover{transform:translateY(-4px);box-shadow:0 10px 30px rgba(0,0,0,.35);border-color:#2c3c63}
.th-card h3{font-size:16.5px;margin-bottom:12px;color:#a5f3fc}
.th-formula{background:var(--panel2);border:1px solid var(--border);border-radius:10px;padding:13px 16px;margin:10px 0;font-size:16px;overflow-x:auto;text-align:center}
.th-card p{font-size:13.5px;color:var(--muted)}
.th-card b{color:var(--text)}

.lab-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:16px}
.lab-card{background:var(--panel);border:1px solid var(--border);border-radius:var(--radius);padding:22px;transition:.25s;position:relative}
.lab-card:hover{border-color:#2c3c63;transform:translateY(-3px)}
.lab-card.done{border-color:rgba(52,211,153,.55);box-shadow:0 0 0 1px rgba(52,211,153,.25)}
.lab-num{position:absolute;top:16px;right:18px;font-size:34px;font-weight:800;color:var(--panel2)}
.lab-card .ico{font-size:30px;margin-bottom:10px;display:block}
.lab-card h3{font-size:17px;margin-bottom:8px}
.lab-card p{font-size:13.5px;color:var(--muted);margin-bottom:14px}
.lab-status{font-size:13px;font-weight:700;margin-bottom:12px;min-height:20px}
.lab-status.ok{color:var(--green)}.lab-status.fail{color:var(--red)}
.lab-btns{display:flex;gap:8px;flex-wrap:wrap}
.lb{padding:9px 16px;border-radius:9px;font-weight:700;font-size:13px;background:var(--panel2);border:1px solid var(--border);transition:.18s}
.lb:hover{border-color:var(--accent);color:var(--accent)}
.lb.primary{background:linear-gradient(135deg,#0ea5e9,#6366f1);color:#fff;border:none}

.quiz-card{background:var(--panel);border:1px solid var(--border);border-radius:var(--radius);padding:30px;max-width:820px;margin:0 auto}
.quiz-q{font-size:20px;font-weight:700;margin-bottom:20px}
.q-answers{display:grid;gap:10px;margin-bottom:22px}
.q-ans{padding:14px 18px;background:var(--panel2);border:2px solid var(--border);border-radius:11px;cursor:pointer;transition:.18s;text-align:left;font-size:15px;color:var(--text)}
.q-ans:hover{border-color:var(--accent)}
.q-ans.sel{border-color:var(--accent);background:rgba(34,211,238,.12)}
.q-ans.correct{border-color:var(--green);background:rgba(52,211,153,.13)}
.q-ans.wrong{border-color:var(--red);background:rgba(248,113,113,.13)}
.q-opts{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:12px 0 20px}
.q-opt{padding:12px;background:var(--panel2);border:2px solid var(--border);border-radius:11px;font-weight:700;font-size:14px;transition:.18s;text-align:center;color:var(--text)}
.q-opt:hover{border-color:var(--accent)}
.q-opt.sel{border-color:var(--accent);background:rgba(34,211,238,.13)}
.quiz-score{font-size:60px;font-weight:800;background:linear-gradient(135deg,#22d3ee,#818cf8);-webkit-background-clip:text;background-clip:text;color:transparent;margin:14px 0}
.prog-bar{height:7px;background:var(--panel2);border-radius:4px;overflow:hidden;margin-bottom:20px}
.prog-fill{height:100%;background:linear-gradient(90deg,var(--accent),var(--accent2));transition:width .35s}
.q-nav{display:flex;justify-content:space-between;gap:10px}
.toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%) translateY(20px);background:var(--panel2);border:1px solid var(--accent);color:var(--text);padding:13px 24px;border-radius:12px;box-shadow:0 10px 30px rgba(0,0,0,.5);z-index:999;opacity:0;transition:.3s;pointer-events:none;font-weight:600;font-size:14px}
.toast.show{opacity:1;transform:translateX(-50%) translateY(0)}
.page-head{margin-bottom:22px}
.page-head h1{font-size:28px;font-weight:800;background:linear-gradient(90deg,#67e8f9,#a5b4fc);-webkit-background-clip:text;background-clip:text;color:transparent;display:inline-block}
.page-head p{color:var(--muted);font-size:14.5px;margin-top:4px}

/* ================= SEQUENTIAL DETAIL INSPECTOR & SAFETY MODE ================= */
.an-detail-card{position:absolute;top:20px;right:20px;width:370px;max-width:calc(100% - 40px);max-height:calc(100% - 40px);overflow-y:auto;background:rgba(10,17,32,.93);backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);border:1px solid rgba(56,189,248,.35);border-radius:16px;padding:18px 20px;box-shadow:0 20px 50px rgba(0,0,0,.75),0 0 25px rgba(14,165,233,.15);color:#f1f5f9;z-index:30;pointer-events:auto;animation:anCardSlideIn .35s cubic-bezier(.16,1,.3,1);transition:border-color .25s,box-shadow .25s}
.an-detail-card.changing{opacity:0;transform:translateY(8px) scale(.98);transition:opacity .16s ease-in,transform .16s ease-in}
@keyframes anCardSlideIn{from{opacity:0;transform:translateY(16px) scale(.96)}to{opacity:1;transform:translateY(0) scale(1)}}
.an-card-header{display:flex;align-items:center;justify-content:space-between;margin-bottom:12px;padding-bottom:10px;border-bottom:1px solid rgba(56,189,248,.18)}
.an-card-badge{font-size:11px;font-weight:800;letter-spacing:1.2px;text-transform:uppercase;color:#38bdf8;background:rgba(56,189,248,.14);padding:3px 10px;border-radius:20px;border:1px solid rgba(56,189,248,.3)}
.an-card-counter{font-size:12px;font-weight:700;color:#94a3b8}
.an-detail-title{font-size:18px;font-weight:800;color:#fff;margin:0 0 12px;line-height:1.3}
.an-sec-item{margin-bottom:10px;padding:10px 12px;border-radius:10px;font-size:12.5px;line-height:1.45;border-left:3px solid transparent}
.an-sec-item strong{display:flex;align-items:center;gap:6px;font-size:12px;font-weight:800;text-transform:uppercase;letter-spacing:.5px;margin-bottom:4px}
.an-sec-what{background:rgba(30,41,59,.55);border-left-color:#38bdf8;color:#e2e8f0}
.an-sec-what strong{color:#38bdf8}
.an-sec-danger{background:rgba(239,68,68,.12);border-left-color:#ef4444;color:#fecaca;border:1px solid rgba(239,68,68,.25);border-left-width:4px}
.an-sec-danger strong{color:#f87171}
.an-sec-burns{background:rgba(249,115,22,.12);border-left-color:#f97316;color:#fed7aa;border:1px solid rgba(249,115,22,.25);border-left-width:4px}
.an-sec-burns strong{color:#fb923c}
.an-sec-rule{background:rgba(16,185,129,.12);border-left-color:#10b981;color:#a7f3d0;border:1px solid rgba(16,185,129,.25);border-left-width:4px}
.an-sec-rule strong{color:#34d399}
.an-card-actions{display:flex;gap:8px;margin-top:14px;padding-top:10px;border-top:1px solid rgba(56,189,248,.18);flex-wrap:wrap}
.an-card-btn{flex:1;min-width:90px;display:flex;align-items:center;justify-content:center;gap:6px;padding:8px 10px;border-radius:8px;font-size:12px;font-weight:700;cursor:pointer;border:1px solid rgba(56,189,248,.35);background:rgba(15,23,42,.8);color:#e2e8f0;transition:all .2s}
.an-card-btn:hover{background:rgba(56,189,248,.2);border-color:#38bdf8;color:#fff;transform:translateY(-1px)}
.an-card-btn:disabled{opacity:.35;cursor:not-allowed;transform:none}
.an-card-btn.primary{background:linear-gradient(135deg,#0284c7,#0369a1);border-color:#38bdf8;color:#fff}
.an-card-btn.hazard{background:rgba(239,68,68,.18);border-color:rgba(239,68,68,.45);color:#fca5a5}
.an-card-btn.hazard:hover{background:rgba(239,68,68,.32);border-color:#ef4444;color:#fff}

.an-detail-strip{display:flex;align-items:center;gap:8px;padding:10px 18px;background:rgba(11,18,32,.85);border-top:1px solid rgba(30,42,68,.7);overflow-x:auto;scrollbar-width:thin}
.an-detail-chip{flex-shrink:0;display:flex;align-items:center;gap:8px;padding:6px 14px;border-radius:20px;background:rgba(15,23,42,.8);border:1px solid rgba(56,189,248,.22);color:#94a3b8;font-size:12px;font-weight:700;cursor:pointer;transition:all .2s}
.an-detail-chip:hover{border-color:#38bdf8;color:#f8fafc;background:rgba(56,189,248,.12)}
.an-detail-chip.active{background:rgba(56,189,248,.22);border-color:#38bdf8;color:#38bdf8;box-shadow:0 0 14px rgba(56,189,248,.3)}
.an-chip-num{width:18px;height:18px;border-radius:50%;background:rgba(56,189,248,.2);color:#38bdf8;font-size:10.5px;display:flex;align-items:center;justify-content:center}
.an-detail-chip.active .an-chip-num{background:#38bdf8;color:#0b1220;font-weight:900}

.an-hazard-modal{position:fixed;top:0;left:0;width:100vw;height:100vh;background:rgba(5,8,16,.85);backdrop-filter:blur(12px);display:flex;align-items:center;justify-content:center;z-index:9999;opacity:0;pointer-events:none;transition:opacity .25s ease}
.an-hazard-modal.show{opacity:1;pointer-events:auto}
.an-hazard-box{width:540px;max-width:92vw;background:#0b1220;border:2px solid #ef4444;border-radius:18px;padding:24px 28px;box-shadow:0 0 60px rgba(239,68,68,.35);animation:anHazardPop .3s cubic-bezier(.16,1,.3,1);color:#f8fafc}
@keyframes anHazardPop{from{transform:scale(.9) translateY(20px);opacity:0}to{transform:scale(1) translateY(0);opacity:1}}
.an-hazard-head{display:flex;align-items:center;gap:12px;font-size:18px;font-weight:800;color:#f87171;margin-bottom:14px}
.an-hazard-body{font-size:13.5px;line-height:1.6;color:#cbd5e1;margin-bottom:20px}
.an-hazard-body b{color:#fca5a5}
.an-hz-box{border-radius:10px;padding:12px;margin-top:10px}
.an-hz-box div{margin-top:4px}
.an-hz-box.red{background:rgba(239,68,68,.15);border:1px solid #ef4444;color:#fecaca}
.an-hz-box.red b{color:#f87171}
.an-hz-box.green{background:rgba(16,185,129,.15);border:1px solid #10b981;color:#a7f3d0}
.an-hz-box.green b{color:#34d399}

/* ================= 3D ANATOMY v2: layers, tooltips, practice bench ================= */
.an-viewport{height:min(66vh,680px);min-height:460px}
.an-metric-badge small{display:block;font-size:11px;font-weight:600;color:var(--muted);margin-top:1px}
.an-layer-pill.xray{background:rgba(129,140,248,.14);border-color:#818cf8;color:#c7d2fe;border-style:dashed}
.an-dot.lab{background:#5b4a1d}
.an-dot.lab.active{background:var(--amber);box-shadow:0 0 10px var(--amber)}
.an-pick-lab{font-size:10px;font-weight:800;color:#fcd34d;background:rgba(251,191,36,.15);border-radius:6px;padding:1px 5px;margin-left:4px}
.an-pick-item.active .an-pick-lab{color:#fff;background:rgba(255,255,255,.2)}
.an-card-btn.lab{width:100%;margin-top:8px;background:rgba(251,191,36,.14);border-color:rgba(251,191,36,.5);color:#fde68a}
.an-card-btn.lab:hover{background:rgba(251,191,36,.28);border-color:#fbbf24;color:#fff}
.an-btn:disabled{opacity:.4;cursor:not-allowed}
.an-nogl{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:#fca5a5;font-weight:700;font-size:15px;text-align:center;padding:20px;z-index:40}
.an-tip{position:absolute;z-index:45;pointer-events:none;opacity:0;transition:opacity .12s;background:rgba(8,13,26,.94);border:1px solid rgba(56,189,248,.45);border-radius:8px;padding:6px 10px;font-size:12.5px;color:#f1f5f9;max-width:260px;box-shadow:0 8px 20px rgba(0,0,0,.5)}
.an-tip b{font-weight:700}
.an-tip span{display:block;font-size:11px;color:#67e8f9;margin-top:2px}

/* practice mode hides the inspection UI */
.an-pr-top,.an-pr-bar,.an-pr-callouts,.an-pr-status{display:none}
.an-page.practice-mode .an-pr-top,.an-page.practice-mode .an-pr-bar,.an-page.practice-mode .an-pr-callouts,.an-page.practice-mode .an-pr-status{display:block}
.an-page.practice-mode .an-detail-strip,.an-page.practice-mode #anCardsLayer,.an-page.practice-mode .drag-hint{display:none}
.an-page.practice-mode #anTourBtn,.an-page.practice-mode #anHazardBtn{display:none}
.an-pr-top{position:absolute;top:14px;right:14px;z-index:32;display:flex;flex-direction:column;align-items:flex-end;gap:8px;max-width:calc(100% - 28px)}
.an-page.practice-mode .an-pr-top{display:flex}
.an-pr-readout{background:rgba(8,13,26,.92);border:1px solid rgba(148,163,184,.25);border-radius:12px;padding:8px 14px;font-family:'JetBrains Mono','Consolas',monospace;box-shadow:0 10px 24px rgba(0,0,0,.45)}
.an-pr-ro-label{font-size:10.5px;letter-spacing:1.4px;text-transform:uppercase;color:#94a3b8}
.an-pr-ro-val{font-size:17px;font-weight:700;color:#f8fafc;white-space:nowrap}
.an-pr-probes{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end;align-items:center}
.an-pr-probes-lbl{font-size:11px;color:#94a3b8;font-weight:700;margin-right:2px}
.an-pr-pill{padding:4px 11px;border-radius:20px;font-size:12px;font-weight:700;background:rgba(15,23,42,.85);border:1px solid var(--border);color:#94a3b8;transition:.15s}
.an-pr-pill:hover{color:#fff;border-color:var(--green)}
.an-pr-pill.active{background:#34d399;color:#052e1b;border-color:#34d399}
.an-pr-callouts{position:absolute;inset:0;pointer-events:none;z-index:26}
.an-pr-callout{position:absolute;max-width:210px;background:rgba(8,13,26,.9);border:1px solid rgba(103,232,249,.35);border-radius:10px;padding:8px 12px;font-size:12.5px;line-height:1.45;color:#e2e8f0;box-shadow:0 8px 22px rgba(0,0,0,.45)}
.an-pr-callout b{color:#fff}
.an-pr-status{position:absolute;z-index:28;pointer-events:none;width:270px}
.an-pr-status.pop .an-pr-status-card{animation:anCardSlideIn .35s cubic-bezier(.16,1,.3,1)}
.an-pr-status-card{background:rgba(120,85,10,.88);border:1px solid rgba(251,191,36,.55);border-radius:12px;padding:10px 14px;font-size:12.5px;line-height:1.45;color:#fef3c7;box-shadow:0 10px 26px rgba(0,0,0,.45)}
.an-pr-status-card b{display:block;font-size:11px;letter-spacing:1.5px;color:#fcd34d;margin-bottom:3px}
.an-pr-status-card div b{display:inline;font-size:inherit;letter-spacing:0;color:#fff}
.an-pr-bar{position:absolute;left:50%;bottom:10px;transform:translateX(-50%);width:min(940px,calc(100% - 20px));z-index:33;background:rgba(8,13,26,.93);border:1px solid rgba(148,163,184,.22);border-radius:16px;padding:6px 12px;box-shadow:0 16px 40px rgba(0,0,0,.55);backdrop-filter:blur(10px)}
.an-pr-row{display:flex;align-items:center;gap:7px;flex-wrap:wrap;justify-content:center;padding:3px 0}
.an-pr-row.col{flex-direction:column;gap:6px}
.an-pr-turn{font-size:11px;font-weight:800;letter-spacing:1px;color:#fbbf24;text-transform:lowercase;font-family:'JetBrains Mono','Consolas',monospace}
.an-pr-task{display:inline-flex;align-items:center;gap:7px;font-size:13px;color:#64748b;padding:3px 10px 3px 4px;border-radius:20px;background:rgba(30,41,59,.5)}
.an-pr-task i{width:18px;height:18px;border-radius:50%;border:2px solid #475569;display:inline-flex;align-items:center;justify-content:center;font-style:normal;font-size:11px;font-weight:900}
.an-pr-task.cur{color:#f1f5f9;background:rgba(251,191,36,.1)}
.an-pr-task.cur i{border-color:#fbbf24}
.an-pr-task.done{color:#94a3b8}
.an-pr-task.done i{background:#34d399;border-color:#34d399;color:#052e1b}
.an-pr-q{font-size:14px;font-weight:600;color:#e2e8f0;text-align:center}
.an-pr-q.ok{color:#6ee7b7}.an-pr-q.bad{color:#fca5a5}
.an-pr-why{font-size:12.5px;color:#cbd5e1;text-align:center;max-width:760px;line-height:1.5}
.an-pr-opts{display:flex;gap:7px;flex-wrap:wrap;justify-content:center}
.an-pr-opt{padding:6px 12px;border-radius:9px;font-size:12.5px;font-weight:600;background:rgba(30,41,59,.8);border:1px solid #334155;color:#e2e8f0;transition:.15s}
.an-pr-opt:hover{border-color:var(--accent);color:#fff}
.an-pr-act{padding:7px 16px;border-radius:11px;font-size:13.5px;font-weight:800;background:#67e8f9;color:#062a33;transition:.15s;user-select:none;touch-action:none}
.an-pr-act:hover{filter:brightness(1.08);transform:translateY(-1px)}
.an-pr-act:active{transform:translateY(1px) scale(.98)}
.an-pr-act.green{background:#34d399;color:#052e1b}
.an-pr-act.danger{background:rgba(239,68,68,.18);color:#fca5a5;border:1px solid rgba(239,68,68,.5)}
.an-pr-act.on{box-shadow:0 0 0 2px #fbbf24 inset;color:#fde68a}
.an-pr-reset{width:34px;height:34px;border-radius:10px;border:1px solid #334155;color:#94a3b8;font-size:16px}
.an-pr-reset:hover{color:#fff;border-color:var(--accent)}
.an-pr-done{font-size:12.5px;font-weight:800;color:#34d399}
@media(max-width:820px){
  .an-viewport{height:72vh;min-height:520px}
  .an-pr-top{top:8px;right:8px}
  .an-pr-ro-val{font-size:14px}
  .an-pr-callout{display:none!important}
  .an-pr-status{width:200px}
  .an-pr-task{font-size:12px}
  .an-detail-card{top:auto;bottom:10px;right:10px;left:10px;width:auto;max-height:45%}
  .an-flow-toggles{flex-wrap:wrap}
}

/* ================= ONE-SCREEN LAYOUT (no page scrolling on the work pages) ================= */
:root{--hdrH:70px}
body:has(#page-builder.active),body:has(#page-anatomy3d.active){overflow:hidden}
.container:has(#page-builder.active),.container:has(#page-anatomy3d.active){padding-top:12px;padding-bottom:12px}

/* --- builder --- */
.builder{height:calc(100vh - var(--hdrH) - 24px);min-height:480px;grid-template-rows:100%}
.lib,.inspector{height:100%;max-height:none;overflow-y:auto}
.canvas-col{display:flex;flex-direction:column;height:100%;min-height:0}
.toolbar{margin-bottom:8px;gap:6px}
.tb{padding:6px 10px;font-size:12.5px}
.view-btn{padding:5px 11px}
.tb-sep{margin:0 1px}
.tb-focus.active{background:rgba(129,140,248,.16);border-color:#818cf8;color:#c7d2fe}
.canvas-wrap{flex:1;min-height:300px;display:flex}
#canvas{width:100%;height:100%}
#container3D{height:100%!important;flex:1}
#canvas3d{display:block;width:100%!important;height:100%!important}
.statusbar{margin-top:6px;max-height:64px;overflow-y:auto;flex-shrink:0}
#formulaBar{max-height:110px;overflow-y:auto;flex-shrink:0}
body.focus-mode .builder{grid-template-columns:1fr}
body.focus-mode .lib,body.focus-mode .inspector{display:none}
.export-dropdown button small{white-space:nowrap}
#exampleMenu{min-width:290px}
/* compact 3D overlays: one slim bar, legend on demand */
.overlay-3d-bar{top:10px;left:10px;right:10px}
.ov-group{padding:3px;gap:2px;background:rgba(10,16,30,.78)}
.ov-btn{padding:5px 9px;font-size:11.5px}
.ov-sep{width:1px;background:var(--border);margin:3px 4px}
.overlay-3d-legend{bottom:10px;left:10px;padding:8px 12px;font-size:11.5px}
.overlay-3d-legend.hidden{display:none}
.leg-close{margin-left:auto;color:var(--muted);font-size:12px;padding:0 2px}
.leg-close:hover{color:#fff}

/* --- 3D anatomy: header / [viewport | side panel] / bottom bar --- */
.an-page{display:flex;flex-direction:column;height:calc(100vh - var(--hdrH) - 24px);min-height:520px}
.an-header{padding:10px 16px;align-items:center;flex-wrap:nowrap;gap:14px;position:relative;z-index:60;flex-shrink:0}
.an-title-wrap{flex:1;min-width:0}
.an-title{font-size:19px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.an-step{font-size:11px}
.an-metric-badge{flex-shrink:0;padding:5px 12px;font-size:12px;max-width:300px}
.an-app-wrap{position:relative;flex-shrink:0}
.an-app-btn{display:flex;align-items:center;gap:7px;padding:9px 14px;border-radius:11px;background:linear-gradient(135deg,#0ea5e9,#6366f1);color:#fff;font-size:13.5px;box-shadow:0 4px 14px rgba(14,165,233,.3);white-space:nowrap}
.an-app-btn b{font-weight:800}
.an-app-btn span{opacity:.8;font-size:11px}
.an-picker-pop{display:none;position:absolute;top:calc(100% + 8px);left:0;width:min(640px,calc(100vw - 48px));background:#0d1527;border:1px solid #24324f;border-radius:14px;padding:12px;box-shadow:0 22px 50px rgba(0,0,0,.65);z-index:80}
.an-picker-pop.open{display:block;animation:fadeIn .18s}
.an-pick-head{font-size:13px;font-weight:800;color:#e2e8f0;margin-bottom:10px;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.an-pick-head small{font-weight:500;color:var(--muted);font-size:11.5px}
.an-pick-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:6px}
.an-pick-item{display:flex;align-items:center;gap:8px;text-align:left;white-space:normal;padding:8px 10px;font-size:12.5px;line-height:1.25}
.an-pick-item b{min-width:30px;font-size:11px;color:#67e8f9;font-family:'JetBrains Mono','Consolas',monospace}
.an-pick-item.active b{color:#fff}
.an-pick-item span{flex:1}
.an-pick-item i{font-style:normal}

.an-body{flex:1;display:flex;min-height:0;position:relative}
.an-viewport{flex:1;min-width:0;height:auto!important;min-height:0}
.an-layers{position:absolute;top:10px;left:10px;z-index:30;max-width:calc(100% - 330px);gap:5px}
.an-layer-pill{padding:4px 10px;font-size:11.5px;background:rgba(15,23,42,.82);backdrop-filter:blur(6px)}
.drag-hint{bottom:12px;padding:6px 14px;font-size:12px}
.an-side-open{position:absolute;top:10px;right:10px;z-index:31;display:none;padding:6px 12px;border-radius:9px;font-size:12px;font-weight:700;background:rgba(15,23,42,.88);border:1px solid rgba(56,189,248,.4);color:#7dd3fc}
.an-side-open:hover{color:#fff;border-color:var(--accent)}
.an-page.side-collapsed .an-side-open{display:block}
.an-page.side-collapsed.practice-mode .an-side-open{top:auto;bottom:12px;right:12px}

.an-side{width:380px;flex-shrink:0;display:flex;flex-direction:column;min-height:0;border-left:1px solid var(--border);background:rgba(9,14,27,.96)}
.an-page.side-collapsed .an-side{display:none}
.an-side-head{display:flex;align-items:center;justify-content:space-between;padding:9px 12px 9px 16px;border-bottom:1px solid var(--border);font-size:13px;font-weight:800;color:#e2e8f0;flex-shrink:0}
.an-side-close{width:30px;height:28px;border-radius:8px;border:1px solid var(--border);color:#94a3b8;font-size:15px;font-weight:800}
.an-side-close:hover{color:#fff;border-color:var(--accent)}
.an-side-scroll{flex:1;overflow-y:auto;padding:12px 14px 16px;display:flex;flex-direction:column;gap:10px}

/* detail chips wrap inside the panel instead of a sideways-scrolling strip */
.an-detail-strip{display:flex;flex-wrap:wrap;gap:6px;padding:0;background:none;border:none;overflow:visible}
.an-detail-chip{padding:5px 10px 5px 6px;font-size:11.5px;max-width:100%}
.an-detail-chip span:last-child{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.an-cards-layer{position:static;width:auto;height:auto;pointer-events:auto}
.an-detail-card{position:static;width:auto;max-width:none;max-height:none;overflow:visible;padding:0;background:none;border:none;box-shadow:none;backdrop-filter:none;-webkit-backdrop-filter:none}
.an-detail-title{font-size:17px}
.an-card-actions{position:sticky;bottom:-16px;background:rgba(9,14,27,.97);padding-bottom:8px;margin-bottom:-8px}

/* bottom bar: one slim row */
.an-bottom-bar{padding:8px 14px;flex-shrink:0;gap:10px}
.an-step-btn{padding:7px 13px}
.an-flow-toggles{flex-wrap:wrap;gap:6px;justify-content:flex-end}
.an-btn{padding:7px 11px;font-size:12.5px}
.an-btn.danger{color:#fca5a5;border-color:rgba(239,68,68,.4)}
.an-page:not(.practice-mode) #anHintsBtn{display:none}

/* practice mode: controls live in the side panel, the 3D stays clean */
.an-page.practice-mode .an-detail-strip,.an-page.practice-mode #anCardsLayer{display:none}
.an-page.practice-mode .an-pr-status,.an-page.practice-mode .an-pr-bar{display:block}
.an-page.hide-hints .an-pr-callouts{display:none!important}
.an-pr-status{position:static;width:auto;pointer-events:auto}
.an-pr-bar{position:static;transform:none;width:auto;left:auto;bottom:auto;background:none;border:none;box-shadow:none;backdrop-filter:none;padding:0;display:none}
.an-pr-top{top:10px;right:10px}
.an-page:not(.practice-mode) .an-pr-top,.an-page:not(.practice-mode) .an-pr-callouts{display:none!important}
.an-pr-sec{background:rgba(17,26,44,.7);border:1px solid var(--border);border-radius:12px;padding:10px 12px;margin-bottom:10px}
.an-pr-sec-t{display:flex;align-items:center;gap:8px;font-size:12px;font-weight:800;color:#e2e8f0;text-transform:uppercase;letter-spacing:.6px;margin-bottom:8px}
.an-pr-sec-t small{text-transform:none;letter-spacing:0;font-weight:500;color:var(--muted)}
.an-pr-sec-t .an-pr-reset{margin-left:auto;width:auto;height:auto;padding:3px 9px;font-size:11.5px;text-transform:none;letter-spacing:0}
.an-pr-acts{display:flex;flex-wrap:wrap;gap:6px}
.an-pr-act{flex:1 1 auto}
.an-pr-tasks{list-style:none;display:flex;flex-direction:column;gap:5px}
.an-pr-task{display:flex;align-items:flex-start;gap:9px;font-size:13px;line-height:1.35;padding:6px 8px;border-radius:9px;background:rgba(30,41,59,.45);color:#64748b}
.an-pr-task i{flex-shrink:0;margin-top:1px;color:#94a3b8}
.an-pr-task.cur{color:#f1f5f9;background:rgba(251,191,36,.12)}
.an-pr-task.cur i{color:#fbbf24}
.an-pr-done{margin-top:8px;font-size:13px;font-weight:800;color:#34d399}
.an-pr-q{text-align:left;font-size:13.5px;margin-bottom:8px}
.an-pr-why{text-align:left;font-size:12.5px}
.an-pr-opts{flex-direction:column;align-items:stretch}
.an-pr-opt{text-align:left;padding:8px 11px}
.an-pr-status-card{margin-bottom:10px}

@media(max-width:1200px){
  .builder{height:auto;grid-template-rows:none}
  .lib{height:auto;max-height:calc(100vh - var(--hdrH) - 24px)}
  .inspector{height:auto}
  .canvas-col{height:auto}
  .canvas-wrap{flex:none;height:calc(100vh - var(--hdrH) - 160px);min-height:420px}
  body:has(#page-builder.active){overflow:auto}
  .an-side{width:320px}
}
@media(max-width:820px){
  .lib{max-height:none;align-items:flex-start}
  .lib-grid{display:flex;flex-direction:row;gap:8px}
  .lib-item{min-width:98px;flex-shrink:0}
  body:has(#page-anatomy3d.active){overflow:auto}
  .an-page{height:auto}
  .an-body{flex-direction:column}
  .an-viewport{height:62vh!important;flex:none}
  .an-side{width:auto;border-left:none;border-top:1px solid var(--border)}
  .an-layers{max-width:calc(100% - 20px);top:auto;bottom:52px}
  .an-header{flex-wrap:wrap}
  .an-metric-badge{display:none}
}

/* ================= FORMULAS (KaTeX or built-in fallback) ================= */
.th-formula{min-height:58px;display:flex;align-items:center;justify-content:center;color:#f1f5f9}
.th-formula .katex{font-size:1.18em}
.tx{font-family:'Cambria Math','Times New Roman',serif;font-size:21px;font-style:italic;letter-spacing:.3px;display:inline-flex;align-items:center;flex-wrap:wrap;justify-content:center;gap:1px}
.tx sup,.tx sub{font-size:.62em}
.tx-t{font-style:normal;font-family:Inter,'Segoe UI',sans-serif;font-size:.8em}
.tx-fr{display:inline-flex;flex-direction:column;align-items:center;vertical-align:middle;margin:0 4px;line-height:1.15}
.tx-fr>span:first-child{border-bottom:1.5px solid currentColor;padding:0 4px 1px}
.tx-fr>span:last-child{padding:1px 4px 0}
.tx-sq{border-top:1.5px solid currentColor;padding:0 2px}
.tx-sp{display:inline-block;width:14px}.tx-sp2{display:inline-block;width:30px}

/* ================= QUIZ ================= */
.qz-head{display:flex;justify-content:space-between;gap:16px;align-items:flex-start;margin-bottom:16px}
.qz-head h3{font-size:20px;margin-bottom:4px}
.qz-muted{color:var(--muted);font-size:13.5px}
.qz-best{background:rgba(52,211,153,.1);border:1px solid rgba(52,211,153,.35);border-radius:12px;padding:8px 14px;font-size:12px;color:#a7f3d0;text-align:center;white-space:nowrap}
.qz-best b{display:block;font-size:22px;color:var(--green)}
.qz-label{font-size:13px;font-weight:800;color:#cbd5e1;margin:16px 0 8px;display:flex;align-items:center;gap:10px}
.qz-link{font-size:12px;font-weight:600;color:var(--accent)}
.qz-topics{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px}
.qz-topic{display:flex;align-items:center;gap:9px;text-align:left;padding:10px 12px;border-radius:11px;border:2px solid var(--border);background:var(--panel2);font-size:13px;font-weight:600;color:var(--muted);transition:.15s;line-height:1.3}
.qz-topic span{font-size:16px;width:20px;text-align:center}
.qz-topic small{margin-left:auto;font-size:11px;background:rgba(148,163,184,.15);border-radius:10px;padding:1px 7px}
.qz-topic:hover{border-color:#334155;color:var(--text)}
.qz-topic.sel{border-color:var(--accent);background:rgba(34,211,238,.1);color:#e2e8f0}
.qz-start{margin-top:6px;padding:13px 30px;font-size:15px}
.qz-top{display:flex;justify-content:space-between;gap:10px;color:var(--muted);font-size:13px;margin-bottom:8px;flex-wrap:wrap}
.qz-tag{color:#a5f3fc;font-weight:600}
.q-ans b{display:inline-block;width:22px;color:var(--accent)}
.q-ans:disabled{cursor:default}
.q-ans.dim{opacity:.5}
.qz-exp{border-radius:11px;padding:12px 14px;font-size:14px;line-height:1.5;margin:-6px 0 18px}
.qz-exp.ok{background:rgba(52,211,153,.12);border:1px solid rgba(52,211,153,.4);color:#d1fae5}
.qz-exp.bad{background:rgba(248,113,113,.12);border:1px solid rgba(248,113,113,.4);color:#fee2e2}
.qz-hint{color:var(--muted);font-size:13px;margin:-8px 0 18px}
.qz-bytopic{display:flex;flex-direction:column;gap:7px}
.qz-row{display:grid;grid-template-columns:minmax(0,1fr) 160px 44px;gap:10px;align-items:center;font-size:13px}
.qz-bar{height:8px;background:var(--panel2);border-radius:5px;overflow:hidden}
.qz-bar i{display:block;height:100%;border-radius:5px}
.qz-row b{text-align:right}
.qz-wrong{display:flex;flex-direction:column;gap:8px;max-height:360px;overflow-y:auto;padding-right:4px}
.qz-w{background:var(--panel2);border:1px solid var(--border);border-radius:11px;padding:10px 13px;font-size:13px;line-height:1.45}
.qz-wq{font-weight:700;margin-bottom:4px}
.qz-wa{color:var(--muted)}
.qz-wa s{color:#fca5a5}.qz-wa b{color:#6ee7b7}
.qz-we{margin-top:4px;color:#cbd5e1}
.qz-perfect{text-align:center;font-size:16px;margin-top:14px}
.qz-actions{display:flex;gap:10px;justify-content:center;margin-top:20px;flex-wrap:wrap}
@media(max-width:600px){.qz-row{grid-template-columns:1fr 70px 36px}.qz-head{flex-direction:column}}

/* ================= LABS v2 + CALCULATOR ================= */
.lab-sec{font-size:19px;font-weight:800;margin:26px 0 12px;display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}
.lab-sec small{font-size:13px;font-weight:500;color:var(--muted)}
.lab-progress{background:var(--panel);border:1px solid var(--border);border-radius:var(--radius);padding:14px 18px;max-width:520px}
.lab-progress .prog-bar{margin:8px 0 0}
.lab-card.fault{border-color:rgba(251,191,36,.35)}
.lab-card.fault .lab-num{color:rgba(251,191,36,.25)}
.lab-card.fault.done{border-color:rgba(52,211,153,.55)}
.calc-grid{display:grid;grid-template-columns:minmax(300px,420px) 1fr;gap:16px;align-items:start}
.calc-card{background:var(--panel);border:1px solid var(--border);border-radius:var(--radius);padding:18px 20px}
.calc-card h3{font-size:15px;color:#a5f3fc;margin:6px 0 10px}
.calc-card label{display:flex;flex-direction:column;gap:6px;font-size:13px;color:var(--muted);margin-bottom:12px;font-weight:600}
.calc-card input{background:var(--panel2);border:1px solid var(--border);border-radius:9px;padding:9px 12px;color:var(--text);font-size:15px;font-weight:700}
.calc-card input:focus{outline:none;border-color:var(--accent)}
.calc-seg{display:flex;gap:4px;background:var(--panel2);border:1px solid var(--border);border-radius:10px;padding:3px}
.calc-seg button{flex:1;padding:7px 8px;border-radius:7px;font-size:12.5px;font-weight:700;color:var(--muted)}
.calc-seg button.sel{background:rgba(34,211,238,.16);color:var(--accent)}
.calc-presets{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px}
.calc-chip{padding:5px 10px;border-radius:16px;font-size:12px;font-weight:600;background:var(--panel2);border:1px solid var(--border);color:var(--muted)}
.calc-chip:hover{color:#fff;border-color:var(--accent)}
.calc-results{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:14px}
.calc-big{background:var(--panel2);border:1px solid var(--border);border-radius:12px;padding:12px 14px}
.calc-big span{display:block;font-size:12px;color:var(--muted);font-weight:600}
.calc-big b{font-size:24px;font-weight:800;color:#f8fafc}
.calc-big.accent b{color:#67e8f9}.calc-big.green b{color:#6ee7b7}.calc-big.red b{color:#fca5a5}
.calc-warn{background:rgba(251,191,36,.1);border:1px solid rgba(251,191,36,.4);border-radius:11px;padding:10px 13px;font-size:13px;line-height:1.55;color:#fde68a;margin-bottom:12px}
.calc-steps{padding-left:20px;font-size:13.5px;line-height:1.6;color:#cbd5e1;margin-bottom:14px}
.calc-steps li{margin-bottom:8px}
.calc-steps .fm{display:inline-block;background:var(--panel2);border:1px solid var(--border);border-radius:7px;padding:1px 8px;color:#f1f5f9;font-family:'JetBrains Mono','Consolas',monospace;font-size:12.5px}
@media(max-width:900px){.calc-grid{grid-template-columns:1fr}}

/* ================= APARTMENT BOARD ================= */
body:has(#page-board.active){overflow:hidden}
.container:has(#page-board.active){padding-top:12px;padding-bottom:12px}
.bd-page .an-side{width:400px}
.bd-task{max-width:560px;white-space:normal;line-height:1.4}
#bdCanvas{width:100%!important;height:100%!important;display:block;touch-action:none}
.bd-modes{display:inline-flex;flex-shrink:0;gap:3px;padding:3px;border-radius:10px;background:var(--panel2);border:1px solid var(--border)}
.bd-modes button{padding:7px 14px;border-radius:8px;font-size:13px;font-weight:700;color:var(--muted);transition:.15s}
.bd-modes button:hover{color:#fff}
.bd-modes button.active{background:var(--accent);color:#04121f}
.bd-page .an-pr-act.on{color:#04121f}
.bd-frac{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;line-height:1.25;margin:0 3px}
.bd-frac i{font-style:normal;padding:0 4px}.bd-frac i+i{border-top:1px solid currentColor}
.bd-mm{display:none}
.bf .bd-mm{display:grid;grid-template-columns:190px 1fr 1fr;grid-template-rows:auto auto;gap:5px 7px;position:absolute;top:8px;left:104px;right:12px;max-width:640px;margin:0 auto;z-index:31;padding:7px;border-radius:12px;background:#d9a514;box-shadow:0 14px 34px rgba(0,0,0,.5),inset 0 0 0 2px rgba(0,0,0,.25)}
.bf .bd-hint{bottom:5px}
.bf #bdUndoBtn,.bf #bdRedoBtn{display:none}
.bf-lcd{display:grid;grid-template-columns:1fr auto;align-items:baseline;gap:0 6px;padding:3px 11px;border-radius:8px;background:#c3cfae;color:#1c2614;font-family:'JetBrains Mono','Consolas',monospace;box-shadow:inset 0 2px 5px rgba(0,0,0,.35)}
.bf-lcd b{font-size:26px;line-height:1.1;text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.bf-lcd span{font-size:16px;font-weight:700;min-width:36px}
.bf-lcd small{grid-column:1/3;min-height:15px;font-size:11px;line-height:1.35;font-family:inherit}
.bf-lcd.bad{background:#fca5a5;color:#450a0a}
.bd-mm .bf-lcd{grid-row:1/3;align-content:center}
.bd-mm .bf-rng{grid-column:2/4}
.bf-rng{display:flex;gap:5px}
.bf-rng button{flex:1 1 auto;padding:6px 7px;border-radius:7px;background:#2b2308;color:#f5e6b3;font-size:12px;font-weight:700;white-space:nowrap}
.bf-rng button.on{background:#fff;color:#1c1917}
.bf-pr{min-width:0;display:flex;align-items:center;gap:7px;padding:5px 8px;border-radius:7px;background:rgba(43,35,8,.88);color:#f5e6b3;font-size:11.5px;font-weight:600;text-align:left;line-height:1.3;border:2px solid transparent}
.bf-pr i{flex-shrink:0;width:11px;height:11px;border-radius:50%;background:#ef4444}.bf-pr.blk i{background:#000;box-shadow:0 0 0 1.5px #f5e6b3}
.bf-pr.act{border-color:#fff;color:#fff}
.bf-say{font-size:14.5px;line-height:1.5;color:#f1f5f9;margin:2px 0 8px}
.bf-sub{margin:10px 0 6px}
.bf-list{display:flex;flex-direction:column;gap:6px;margin-top:10px}
.bf-case{display:block;width:100%;text-align:left;padding:9px 11px;border-radius:10px;background:var(--panel2);border:1px solid var(--border);transition:.15s}
.bf-case:hover{border-color:var(--accent)}
.bf-case b{display:flex;justify-content:space-between;gap:8px;font-size:12px;color:#94a3b8}
.bf-case em{font-style:normal;color:#fbbf24;letter-spacing:1px}
.bf-case span{display:block;margin-top:3px;font-size:13px;line-height:1.4;color:#e2e8f0}
.bf-case.done{border-color:rgba(52,211,153,.45)}
.bf-lines{display:flex;flex-direction:column;gap:7px}
.bf-lines>div{display:grid;grid-template-columns:1fr auto;align-items:center;gap:4px 8px;padding-bottom:7px;border-bottom:1px solid rgba(51,65,85,.6)}
.bf-lines>div:last-child{border:none;padding-bottom:0}
.bf-lines b{font-size:13px;color:#e2e8f0}
.bf-lines .bf-sw{grid-row:2;grid-column:1;justify-self:start}
.bf-lines>div>span{grid-row:1/3;grid-column:2;display:flex;gap:5px}
.bf-sw{padding:4px 9px;border-radius:8px;font-size:12px;font-weight:600;color:#94a3b8;background:rgba(30,41,59,.7);border:1px solid #334155;transition:.15s}
.bf-sw.on{color:#a7f3d0;border-color:rgba(52,211,153,.5)}
.bf-sw:hover{border-color:var(--accent)}
.bd-chip.bf-w{white-space:normal;text-align:left;font-size:11.5px}
.bf-no{font-size:12.5px;margin-bottom:8px}
.bf-notes{list-style:none;display:flex;flex-direction:column;gap:4px;font-size:12px;line-height:1.4;color:#94a3b8}
.bf-notes b{color:#f1f5f9;white-space:nowrap}
.bf-path{margin:0 0 0 18px;font-size:12.5px;line-height:1.5;color:#cbd5e1;display:flex;flex-direction:column;gap:5px}
.bf-ok{border-color:rgba(52,211,153,.5)}.bf-ok .an-pr-sec-t small{color:#fbbf24;font-size:15px;letter-spacing:2px}
.bf-stat{display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:9px;font-size:12px;color:#94a3b8}.bf-stat b{color:#e2e8f0}
.bd-dock .an-pr-act:disabled{opacity:.4;cursor:default;transform:none;filter:none}
.bd-steps{display:flex;gap:6px;margin-bottom:10px}
.bd-steps span{flex:1;display:flex;align-items:center;gap:6px;font-size:12px;font-weight:700;color:var(--muted);background:rgba(30,41,59,.5);border-radius:9px;padding:6px 8px}
.bd-steps i{width:18px;height:18px;border-radius:50%;border:2px solid #475569;display:inline-flex;align-items:center;justify-content:center;font-style:normal;font-size:10px}
.bd-steps span.done{color:#a7f3d0}.bd-steps span.done i{background:#34d399;border-color:#34d399;color:#052e1b}
.bd-sub{font-size:11.5px;color:var(--muted);line-height:1.4;margin:-4px 0 6px}
.bd-cat{display:grid;grid-template-columns:92px 1fr;gap:8px;align-items:center;margin-top:8px}
.bd-cat>span{font-size:11px;font-weight:700;color:#94a3b8;line-height:1.25}
.bd-chips{display:flex;flex-wrap:wrap;gap:6px}
.bd-chips.six{display:grid;grid-template-columns:repeat(6,1fr);gap:5px}
.bd-chip{position:relative;padding:6px 9px;border-radius:8px;background:var(--panel2);border:1px solid var(--border);font-size:12px;font-weight:700;color:var(--text);white-space:nowrap;transition:.15s}
.bd-chips.six .bd-chip{padding:6px 0;text-align:center}
.bd-chip:hover{border-color:var(--accent);color:#fff;transform:translateY(-1px)}
.bd-chip:active{transform:translateY(1px)}
.bd-chip.used{border-color:rgba(52,211,153,.55);background:rgba(52,211,153,.09)}
.bd-chip i{position:absolute;top:-7px;right:-6px;min-width:16px;height:16px;padding:0 4px;border-radius:8px;background:#34d399;color:#052e1b;font-style:normal;font-size:10px;font-weight:900;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 2px #111a2c}
.bd-groups{margin-top:10px;padding:7px 10px;border-radius:9px;background:rgba(30,41,59,.45);font-size:11.5px;color:#94a3b8;line-height:1.55}
.bd-groups b{color:#e2e8f0;margin-right:6px}
.bd-note{font-size:12px;color:#94a3b8;line-height:1.45;margin:8px 0 0}
.bd-note b{color:#e2e8f0}
.bd-row{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.bd-row .an-pr-act{flex:1 1 auto;font-size:12.5px;padding:7px 10px}
.bd-sel{margin-top:10px;padding:9px 10px;border-radius:10px;background:rgba(34,211,238,.08);border:1px solid rgba(34,211,238,.3);font-size:12.5px;line-height:1.45}
.bd-sel.act{background:rgba(251,191,36,.1);border-color:rgba(251,191,36,.45);color:#fde68a}
.bd-sel-h{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.bd-sel-h small{color:var(--muted);font-size:11px;white-space:nowrap}
.bd-ends{display:flex;flex-direction:column;gap:2px;margin-top:6px;color:#cbd5e1;font-size:12px}
.bd-ends span::before{content:'●';color:#67e8f9;margin-right:6px;font-size:9px}
.bd-mini{flex:0 0 34px;height:32px;border-radius:9px;border:1px solid #334155;color:#cbd5e1;font-size:12px;transition:.15s}
.bd-mini:hover{border-color:var(--accent);color:#fff}
.bd-score{margin-top:2px;font-size:13px;font-weight:800;color:#fca5a5}
.bd-score.ok{color:#6ee7b7}
.bd-res{list-style:none;margin-top:8px;display:flex;flex-direction:column;gap:5px}
.bd-res li{display:flex;gap:8px;font-size:12.5px;line-height:1.4;padding:6px 8px;border-radius:8px;background:rgba(30,41,59,.45)}
.bd-res li i{flex-shrink:0;width:18px;height:18px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-style:normal;font-size:11px;font-weight:900}
.bd-res li.ok i{background:#34d399;color:#052e1b}.bd-res li.bad i{background:#ef4444;color:#fff}
.bd-res li.bad{background:rgba(239,68,68,.1);cursor:pointer;transition:background .15s}
.bd-res li.bad:hover{background:rgba(239,68,68,.18)}
.bd-res li.focus{background:rgba(251,191,36,.1);box-shadow:inset 0 0 0 2px #fbbf24}
.bd-res li b{display:block;color:#e2e8f0}
.bd-res li span{color:#fecaca}
.bd-res li em{display:block;margin-top:3px;font-style:normal;font-size:11px;font-weight:700;color:#fcd34d}
.bd-passed{margin-top:8px}
.bd-passed summary{cursor:pointer;list-style:none;user-select:none;font-size:12px;font-weight:700;color:#6ee7b7;padding:3px 2px}
.bd-passed summary::-webkit-details-marker{display:none}
.bd-passed summary::before{content:'▸ ';color:#64748b}
.bd-passed[open] summary::before{content:'▾ '}
.bd-tests{margin-top:12px;padding-top:10px;border-top:1px dashed #334155}
.bd-log{margin-top:10px;display:flex;flex-direction:column;gap:6px}
.bd-log .msg{font-size:12.5px}
.bd-foot{margin-top:0}
.bd-ghost{flex:1;padding:8px 10px;border-radius:10px;border:1px solid #334155;color:#94a3b8;font-size:12.5px;font-weight:700;transition:.15s}
.bd-ghost:hover{color:#fff;border-color:var(--accent)}
.bd-dock{flex-shrink:0;display:flex;gap:8px;padding:10px 14px;border-top:1px solid var(--border);background:rgba(9,14,27,.98)}
.bd-dock .an-pr-act{flex:1;padding:9px 10px;font-size:13px}
.bd-tools{position:absolute;top:10px;left:10px;z-index:30;display:flex;gap:6px}
.bd-tools button{height:32px;min-width:34px;padding:0 10px;border-radius:9px;background:rgba(15,23,42,.88);border:1px solid rgba(56,189,248,.35);color:#cbd5e1;font-size:15px;font-weight:700;backdrop-filter:blur(6px);transition:.15s}
.bd-tools button span{font-size:12px;margin-left:4px}
.bd-tools button:hover:not(:disabled){color:#fff;border-color:var(--accent)}
.bd-tools button:disabled{opacity:.35;cursor:default}
.bd-hint{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);z-index:30;max-width:calc(100% - 24px);padding:6px 14px;border-radius:20px;background:rgba(15,23,42,.88);border:1px solid rgba(56,189,248,.28);color:#cbd5e1;font-size:12px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;pointer-events:none;backdrop-filter:blur(6px)}
.bd-hint b{color:#67e8f9}
.bd-hint.act{border-color:rgba(251,191,36,.6);color:#fde68a}
.bd-page kbd{display:inline-block;font-family:inherit;font-size:10.5px;font-weight:700;line-height:1.5;padding:0 5px;border-radius:4px;border:1px solid #475569;background:#1e293b;color:#e2e8f0}
/* ---------- the board on a phone: everything on one screen, no page scrolling ---------- */
.bd-ptabs{display:none}
/* three-phase board: load of the phases, appliances, «all cores at once» */
.b3-bars{display:grid;gap:6px;margin:6px 0 8px}
.b3-ph{display:flex;align-items:center;gap:8px;font-size:12px;color:#cbd5e1}
.b3-ph b{flex:none;width:28px;padding:2px 0;border-radius:5px;text-align:center;font-size:11px;color:#fff;background:#8b5a2b}
.b3-ph b.p2{background:#0b0f16;box-shadow:inset 0 0 0 1px #475569}.b3-ph b.p3{background:#a3adbd;color:#0f172a}
.b3-bar{flex:1;height:9px;border-radius:5px;background:#1e293b;overflow:hidden}
.b3-bar i{display:block;height:100%;border-radius:5px;background:#34d399;transition:width .25s}.b3-bar.over i{background:#ef4444}
.b3-v{flex:none;width:98px;text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.b3-ph em{flex:none;width:46px;text-align:right;font-style:normal;font-weight:700;color:#86efac;font-variant-numeric:tabular-nums}.b3-ph em.bad{color:#f87171}
.b3-use{margin:6px 0 10px}
.b3-cable{display:flex;align-items:center;gap:10px;width:100%;margin:8px 0;padding:9px 11px;border-radius:10px;border:1px solid var(--border);background:var(--panel2);text-align:left;font-size:11.5px;line-height:1.35;color:#94a3b8}
.b3-cable b{display:block;font-size:12.5px;color:#e2e8f0}
.b3-cable i{flex:none;position:relative;width:34px;height:20px;border-radius:10px;background:#334155;transition:background .15s}
.b3-cable i:after{content:'';position:absolute;left:3px;top:3px;width:14px;height:14px;border-radius:50%;background:#e2e8f0;transition:left .15s}
.b3-cable.on{border-color:var(--accent)}.b3-cable.on i{background:var(--accent)}.b3-cable.on i:after{left:17px}
body.bd-ph:has(#page-board.active){height:100vh;height:100dvh;min-height:0;overflow:hidden;display:flex;flex-direction:column}
.bd-ph:has(#page-board.active) .header{flex:none}
.bd-ph:has(#page-board.active) .hwrap{flex-wrap:nowrap;gap:8px;padding:5px 8px;width:100%}
.bd-ph:has(#page-board.active) .logo-badge{width:32px;height:32px;border-radius:9px;font-size:17px;box-shadow:none}
.bd-ph:has(#page-board.active) .logo>div:last-child,.bd-ph:has(#page-board.active) .hbtns{display:none}
.bd-ph:has(#page-board.active) .tabs{flex:1;min-width:0;margin:0;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;gap:4px}
.bd-ph:has(#page-board.active) .tabs::-webkit-scrollbar{display:none}
.bd-ph:has(#page-board.active) .tab-main{flex:none;padding:7px 11px;font-size:13px;white-space:nowrap}
.bd-ph:has(#page-board.active) .container{flex:1;min-height:0;width:100%;padding:0}
.bd-ph #page-board.active{height:100%;animation:none}
.bd-ph .bd-page{height:100%;min-height:0;border:none;border-radius:0}
.bd-ph .bd-page .an-header{padding:5px 8px;flex-wrap:nowrap}
.bd-ph .bd-page .an-title-wrap,.bd-ph .bd-task,.bd-ph .bd-page .an-side-head,.bd-ph .bd-steps{display:none}
.bd-ph .bd-modes{flex:1}
.bd-ph .bd-modes button{flex:1 1 auto;padding:8px 6px;font-size:12.5px;white-space:nowrap}
.bd-ph .bd-page .an-body{flex-direction:column}
.bd-ph #bdViewport{flex:1 1 0!important;height:auto!important;min-height:0}
.bd-ph #bdCanvas{touch-action:none}
.bd-ph .bd-page .an-side{width:auto;height:44%;flex:none;border-left:none;border-top:1px solid var(--border)}
.bd-ph .bd-page .an-side.shut{height:auto}
.bd-ph .an-side.shut .an-side-scroll{display:none}
.bd-ph .bd-ptabs{display:flex;flex:none;gap:4px;padding:5px 8px 0}
.bd-ptabs button{flex:1;min-height:38px;padding:4px;border-radius:9px 9px 0 0;font-size:13px;font-weight:700;color:var(--muted);border-bottom:2px solid transparent;white-space:nowrap}
.bd-ptabs button.on{color:#fff;border-color:var(--accent);background:rgba(34,211,238,.08)}
.bd-ptabs .bd-fold{flex:0 0 42px;font-size:17px;color:#cbd5e1}
.bd-ptabs i{display:inline-block;min-width:17px;padding:0 4px;border-radius:9px;background:#334155;color:#e2e8f0;font-style:normal;font-size:10.5px;line-height:17px;text-align:center}
.bd-ptabs i.bad{background:#ef4444;color:#fff}.bd-ptabs i.ok{background:#34d399;color:#052e1b}
.bd-ph #bdSide{padding:8px 8px 10px;overscroll-behavior:contain;-webkit-overflow-scrolling:touch}
.bd-ph #bdSide .an-pr-sec{margin-bottom:0;flex:none}
.bd-ph #bdSide[data-tab="0"]>[data-t]:not([data-t="0"]),.bd-ph #bdSide[data-tab="1"]>[data-t]:not([data-t="1"]),.bd-ph #bdSide[data-tab="2"]>[data-t]:not([data-t="2"]){display:none}
.bd-ph .bd-dock{position:static;padding:7px 8px;gap:7px}
.bd-ph .bd-dock .an-pr-act,.bd-ph .bd-dock .bd-ghost{min-height:42px;padding:6px;font-size:13px;line-height:1.2}
.bd-ph .bd-chip{min-height:38px;padding:8px 11px;font-size:12.5px}
.bd-ph .bd-chips.six .bd-chip{padding:8px 0}
.bd-ph .bd-cat{grid-template-columns:76px 1fr}
.bd-ph .bf-sw{min-height:34px}
.bd-ph .bd-tools{top:8px;left:8px}
.bd-ph .bd-tools button{height:40px;min-width:42px}
.bd-ph .bf .bd-tools{top:auto;bottom:62px}
.bd-ph #bdSide [data-t="2"]:not(.bd-foot){display:flex;flex-direction:column}
.bd-ph #bdSide [data-t="2"]>*{order:2}.bd-ph #bdSide [data-t="2"]>.an-pr-sec-t{order:0}.bd-ph #bdSide [data-t="2"]>.bd-log{order:1;margin:0 0 10px}
.bd-ph .bf.an-viewport+.an-side{height:41%}
.bd-ph .bd-hint{left:6px;right:6px;bottom:6px;transform:none;max-width:none;min-height:34px;padding:5px 12px;border-radius:12px;font-size:12px;line-height:1.3;white-space:normal;display:flex;align-items:center;justify-content:center;gap:6px;text-align:center}
.bd-ph .bd-hint.ctx{pointer-events:auto;padding:5px 5px 5px 11px;text-align:left}
.bd-hint.ctx span{flex:1;min-width:0;color:#f1f5f9}
.bd-hint.ctx button{flex:none;min-width:38px;height:38px;padding:0 9px;border-radius:9px;background:#22304d;color:#e2e8f0;font-size:12.5px;font-weight:700}
.bd-hint.ctx button.red{background:rgba(239,68,68,.25);color:#fecaca}
.bd-hint.ctx .bd-cx{background:none;color:#94a3b8;min-width:32px;padding:0}
.bd-ph:has(#page-board.active) .toast{top:104px;bottom:auto;width:max-content;max-width:calc(100vw - 24px);padding:9px 14px;font-size:13px;line-height:1.35;pointer-events:none}
.bd-ph .bf .bd-mm{grid-template-columns:112px 1fr 1fr;left:6px;right:6px;top:6px;padding:6px;gap:5px;max-width:none}
.bd-ph .bf-lcd{padding:3px 8px}.bd-ph .bf-lcd b{font-size:21px}.bd-ph .bf-lcd span{font-size:13px;min-width:24px}.bd-ph .bf-lcd small{font-size:9.5px;min-height:12px;line-height:1.2}
.bd-ph .bf-pr{padding:3px 6px;font-size:10.5px;height:40px;overflow:hidden}
.bd-ph .bf-rng button{padding:0 4px;height:34px;font-size:12px}
@media(max-width:480px){.bd-ph .bd-mi{display:none}.bd-ph .bd-modes button{padding:8px 4px;font-size:12px}}
@media(max-width:374px){.bd-ph .bd-modes button{padding:8px 2px;font-size:11.5px}}
@media(orientation:landscape) and (max-height:520px){
  .bd-ph .bd-page .an-body{flex-direction:row}
  .bd-ph .bd-tools button span{display:none}.bd-ph .bd-page .an-header{padding:3px 8px}.bd-ph .bd-modes button{padding:5px 6px}
  .bd-ph .bd-page .an-body .an-side,.bd-ph .bd-page .an-side.shut{width:300px;height:auto;border-top:none;border-left:1px solid var(--border)}
  .bd-ph .bd-page .an-side.shut{width:150px}
  .bd-ph .an-side.shut .bd-ptabs{flex-wrap:wrap}.bd-ph .an-side.shut .bd-ptabs button{flex:1 1 100%}
  .bd-ph .an-side.shut .bd-dock{flex-direction:column;margin-top:auto}
}

"""
