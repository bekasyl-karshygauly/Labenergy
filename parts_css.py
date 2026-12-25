# -*- coding: utf-8 -*-
"""
CSS styles for EnergoLab with 3D Workbench, 3D Anatomy Mode, and Grounding.
"""

CSS_CONTENT = r"""
/* ================= DESIGN TOKENS =================
   Every colour, radius, shadow and font goes through these properties;
   the 3D scenes read some of them too (themeColor), so those stay #rrggbb. */
:root{
  --wall:#3aa6a0;--tile:rgba(9,66,62,.15);--wood:#b87436;--wood-l:#d69a5a;--wood-d:#8f5522;
  --p:#23424a;--p-line:#142a30;--p-dark:#1a333a;--p2:#356069;--p3:#4b8791;
  --y:#ffc52e;--y-line:#7a4b00;--y-ink:#3c2500;
  --ink-wall:#07302e;
  --bg:#3aa6a0;--surface:#23424a;--surface-2:#2c4e57;--surface-3:#356069;
  --line:#142a30;--line-2:#3f6d77;--line-strong:#5b8f99;
  --text:#e8f2f2;--text-strong:#ffffff;--text-2:#bcd4d6;--text-3:#97b7ba;
  --accent:#ffc52e;--accent-ink:#ffd766;--on-accent:#3c2500;
  --accent-2:#8fdcd5;--accent-2-ink:#c5efeb;
  --primary-fill:#ffc52e;--on-primary:#3c2500;
  --go-fill:#ffc52e;--on-go:#3c2500;
  --stop-fill:#d93a2b;--on-stop:#fff;
  --ok:#7ddc5a;--ok-ink:#b4f09c;--on-ok:#143309;
  --warn:#ffc52e;--warn-ink:#ffe09a;--warn-dim:#7a5410;--warn-card:#7a5410;
  --danger:#ff7a66;--danger-ink:#ffc2b8;
  --hot:#ff9a3d;--hot-ink:#ffd9b5;
  --overlay:#23424a;--scrim:#0b2226;--shadow-c:#000;
  --wire:#5f6b70;--canvas-bg:#3aa6a0;--canvas-grid:#2f918b;--canvas-hint:#0b4d49;
  --viewport-bg:#3aa6a0;--callout:#14313a;
  --glow:none;--glow-dot:none;
  --shadow-1:0 5px 0 rgba(0,0,0,.25);--shadow-pop:0 8px 0 rgba(0,0,0,.28);
  --radius:14px;--r-lg:18px;--r-md:12px;--r-sm:9px;--r-pill:14px;
  --font-ui:'Rubik',-apple-system,'Segoe UI',sans-serif;--font-display:'Russo One','Rubik',sans-serif;
  --font-mono:'JetBrains Mono','Consolas',monospace;
  /* old names still used by inline styles in the JS */
  --panel:var(--surface);--panel2:var(--surface-2);--border:var(--line);--muted:var(--text-2);
  --accent2:var(--accent-2);--green:var(--ok);--amber:var(--warn);--red:var(--danger);
}

*{box-sizing:border-box;margin:0;padding:0}
body{font-family:var(--font-ui);background:var(--bg);color:var(--text);line-height:1.6;min-height:100vh}
button{cursor:pointer;font-family:inherit;border:none;background:none;color:inherit}
input,select{font-family:inherit}
::-webkit-scrollbar{width:9px;height:9px}
::-webkit-scrollbar-thumb{background:var(--line-2);border-radius:var(--r-sm)}
::-webkit-scrollbar-track{background:transparent}

.tabs{margin-left:auto;display:flex;gap:6px;flex-wrap:wrap}
.tab-main{padding:9px 17px;border-radius:var(--r-md);font-weight:600;font-size:14px;color:var(--text-2);transition:.2s;border:1px solid transparent}
.tab-main:hover{color:var(--text);background:var(--surface)}
.tab-main.active{background:var(--primary-fill);color:var(--on-primary);box-shadow:var(--glow)}

.page{display:none;animation:fadeIn .35s}.page.active{display:block}
@keyframes fadeIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}

.lib-item{background:var(--surface-2);border:1px solid var(--line);border-radius:var(--r-md);padding:8px 4px 6px;display:flex;flex-direction:column;align-items:center;gap:4px;transition:.18s;position:relative}
.lib-item:hover{border-color:var(--accent);transform:translateY(-2px);box-shadow:var(--glow)}
.lib-item.active{border-color:var(--accent);background:color-mix(in srgb,var(--accent) 12%,transparent);box-shadow:0 0 0 1px var(--accent)}
.lib-item svg{width:74px;height:44px}
.lib-item span{font-size:10.5px;color:var(--text-2);text-align:center;font-weight:600;line-height:1.25}
.lib-item:hover span{color:var(--text)}

.toolbar{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:10px;align-items:center}
.tb{padding:9px 14px;background:var(--surface);border:1px solid var(--line);border-radius:var(--r-md);font-weight:600;font-size:13px;color:var(--text-2);transition:.18s;white-space:nowrap}
.tb:hover{color:var(--text);border-color:var(--line-strong)}
.tb.active{background:color-mix(in srgb,var(--accent) 15%,transparent);border-color:var(--accent);color:var(--accent)}

/* View switcher 2D / 3D */
.view-switch{display:inline-flex;background:var(--surface-2);border:1px solid var(--line);border-radius:var(--r-md);padding:3px;gap:3px}
.view-btn{padding:6px 14px;border-radius:var(--r-sm);font-size:12.5px;font-weight:700;color:var(--text-2);transition:.2s}
.view-btn:hover{color:var(--text)}
.view-btn.active{background:var(--primary-fill);color:var(--on-primary);box-shadow:var(--glow)}

.export-wrap{position:relative;display:inline-block}
.export-dropdown{position:absolute;top:calc(100% + 6px);left:0;background:var(--surface);border:1px solid var(--line);border-radius:var(--r-md);min-width:250px;z-index:200;box-shadow:var(--shadow-pop);padding:6px;display:none;animation:fadeIn .2s}
.export-dropdown.open{display:block}
.export-dropdown button{display:flex;align-items:center;gap:10px;width:100%;text-align:left;padding:11px 14px;border-radius:var(--r-md);font-size:13.5px;font-weight:600;color:var(--text);transition:.15s}
.export-dropdown button:hover{background:var(--surface-2);color:var(--accent)}
.export-dropdown button small{margin-left:auto;color:var(--text-2);font-size:10.5px;font-weight:500}
.export-dropdown .sep{height:1px;background:var(--line);margin:5px 8px}

.canvas-wrap{background:var(--surface);border:1px solid var(--line);border-radius:var(--r-lg);overflow:hidden;position:relative;user-select:none;-webkit-user-select:none;min-height:540px}
#canvas{display:block;width:100%;height:auto;touch-action:none}
body.wire-mode #canvas{cursor:crosshair}body.place-mode #canvas{cursor:copy}body.del-mode #canvas{cursor:not-allowed}

/* 3D Workbench Container */
#container3D{position:relative;width:100%;height:680px;background:var(--scene-bg);overflow:hidden}

.overlay-3d-bar{position:absolute;top:14px;left:14px;right:14px;display:flex;justify-content:space-between;gap:8px;pointer-events:none;z-index:10;flex-wrap:wrap}
.ov-group{display:flex;gap:6px;background:color-mix(in srgb,var(--overlay) 85%,transparent);backdrop-filter:blur(10px);padding:5px;border-radius:var(--r-md);border:1px solid color-mix(in srgb,var(--line) 80%,transparent);pointer-events:auto;box-shadow:var(--shadow-pop)}
.ov-btn{padding:7px 12px;border-radius:var(--r-sm);font-size:12px;font-weight:700;color:var(--text-2);transition:.18s;white-space:nowrap}
.ov-btn:hover{color:var(--text);background:var(--surface-2)}
.ov-btn.active{background:color-mix(in srgb,var(--accent) 16%,transparent);color:var(--accent);border:1px solid color-mix(in srgb,var(--accent) 40%,transparent)}

.overlay-3d-legend{position:absolute;bottom:14px;left:14px;background:color-mix(in srgb,var(--overlay) 85%,transparent);backdrop-filter:blur(10px);padding:10px 14px;border-radius:var(--r-md);border:1px solid var(--line);font-size:12px;z-index:10;pointer-events:auto;max-width:320px;box-shadow:var(--shadow-pop)}
.leg-title{font-weight:800;font-size:12.5px;color:var(--accent-ink);margin-bottom:6px;display:flex;align-items:center;gap:6px}
.leg-item{display:flex;align-items:center;gap:8px;margin-bottom:4px;color:var(--text-2);line-height:1.35}
.leg-dot{width:10px;height:10px;border-radius:50%;flex-shrink:0}
.leg-dot.red{background:var(--danger);box-shadow:var(--glow-dot)}
.leg-dot.blue{background:var(--accent);box-shadow:var(--glow-dot)}
.leg-dot.green{background:var(--ok);box-shadow:var(--glow-dot)}
.leg-dot.gold{background:var(--warn);box-shadow:var(--glow-dot)}

.statusbar{margin-top:10px;display:flex;flex-direction:column;gap:6px;min-height:20px}
.msg{padding:11px 16px;border-radius:var(--r-md);font-size:14px;font-weight:600;border:1px solid;animation:fadeIn .3s}
.msg.error{background:color-mix(in srgb,var(--danger) 10%,transparent);border-color:color-mix(in srgb,var(--danger) 45%,transparent);color:var(--danger-ink)}
.msg.warn{background:color-mix(in srgb,var(--warn) 9%,transparent);border-color:color-mix(in srgb,var(--warn) 40%,transparent);color:var(--warn-ink)}
.msg.success{background:color-mix(in srgb,var(--ok) 10%,transparent);border-color:color-mix(in srgb,var(--ok) 45%,transparent);color:var(--ok-ink)}
.msg.info{background:color-mix(in srgb,var(--accent) 8%,transparent);border-color:color-mix(in srgb,var(--accent) 30%,transparent);color:var(--accent-ink);font-weight:500}

.formula-card{margin-top:10px;background:var(--surface);border:1px solid color-mix(in srgb,var(--ok) 45%,transparent);border-radius:var(--r-lg);padding:18px 22px;animation:fadeIn .35s}
.formula-card h4{color:var(--ok-ink);margin-bottom:12px;font-size:15.5px}
.formula-card ol{margin-left:22px}
.formula-card li{margin-bottom:7px;font-size:14px}
.formula-card .fm{font-family:var(--font-mono);background:var(--surface-2);padding:2px 9px;border-radius:var(--r-sm);color:var(--accent-ink);font-size:13px;display:inline-block;margin:1px 0}

.insp h3{font-size:16px;margin-bottom:8px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.badge{font-size:11px;background:color-mix(in srgb,var(--accent) 15%,transparent);color:var(--accent);padding:2px 9px;border-radius:var(--r-pill);font-weight:800}
.badge.pe{background:color-mix(in srgb,var(--ok) 15%,transparent);color:var(--ok)}
.badge.anode{background:color-mix(in srgb,var(--danger) 15%,transparent);color:var(--danger)}
.insp-math b{color:var(--ok-ink)}
.insp label{display:block;font-size:12px;color:var(--text-2);margin:10px 0 4px;font-weight:600}
.insp input[type=number],.insp select{width:100%;padding:9px 12px;background:var(--surface-2);border:1px solid var(--line);border-radius:var(--r-md);color:var(--text);font-size:14px}
.insp input:focus,.insp select:focus{outline:none;border-color:var(--accent)}
.insp-btns{display:flex;flex-direction:column;gap:7px;margin-top:14px}
.ib{padding:10px;border-radius:var(--r-md);font-weight:700;font-size:13px;background:var(--surface-2);border:1px solid var(--line);transition:.18s}
.ib:hover{border-color:var(--accent);color:var(--accent)}
.ib.green{background:color-mix(in srgb,var(--ok) 14%,transparent);border-color:color-mix(in srgb,var(--ok) 50%,transparent);color:var(--ok)}
.ib.red{background:color-mix(in srgb,var(--danger) 12%,transparent);border-color:color-mix(in srgb,var(--danger) 45%,transparent);color:var(--danger)}
.ib.accent{background:var(--primary-fill);color:var(--on-primary);border:none;box-shadow:var(--glow)}


/* SVG styles */
.lead{stroke:var(--text-2);stroke-width:2.5;stroke-linecap:round}
.stroke-main{stroke:var(--text);stroke-width:2.5;fill:none;stroke-linecap:round;stroke-linejoin:round}
.stroke-accent{stroke:var(--accent);stroke-width:3;fill:none;stroke-linecap:round}
.fill-main{fill:var(--text)}
.prop-text{fill:var(--accent-ink);font-size:11px;font-weight:600}
.big-sym{fill:var(--text);font-size:18px;font-weight:800}
.reading{fill:var(--ok);font-size:12.5px;font-weight:800}
.comp-label{fill:var(--text-3);font-size:11px;font-weight:700}
.term{fill:var(--bg);stroke:var(--accent);stroke-width:2;opacity:0;cursor:crosshair;transition:opacity .15s}
.comp:hover .term{opacity:.95}body.wire-mode .term{opacity:.5}
.term-hl{opacity:1!important;fill:var(--accent)}
.selbox{fill:none;stroke:var(--accent);stroke-width:1.5;stroke-dasharray:6 4;opacity:.8}
.comp{cursor:grab}.comp:active{cursor:grabbing}
.wire{stroke:var(--wire);stroke-width:3;fill:none;stroke-linecap:round;stroke-linejoin:round;cursor:pointer}
.wire:hover{stroke:var(--danger)}
.wire.live{stroke:var(--accent)}
.wire.flow{stroke:var(--accent);stroke-dasharray:10 7;animation:dashflow .8s linear infinite}
.wire.pe{stroke:var(--ok);stroke-dasharray:6 4}
/* mains wiring keeps the real insulation colours: L1 brown, L2 black (light outline), L3 grey, N blue */
.wire.ph-L1{stroke:var(--ph-l1,#c98446)}.wire.ph-L2{stroke:var(--ph-l2,#0b0f17)}.wire.ph-L3{stroke:var(--ph-l3,#a3adbd)}.wire.ph-N{stroke:var(--ph-n,#3b82f6)}
.wire-case{stroke:var(--ph-case,#94a3b8);stroke-width:5;fill:none;stroke-linecap:round;stroke-linejoin:round;pointer-events:none}
.wire[class*="ph-"]:hover{stroke:var(--danger)}
@keyframes dashflow{to{stroke-dashoffset:-17}}
.rotor{transform-box:fill-box;transform-origin:center;animation:spin .8s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.ghostwire{stroke:var(--accent);stroke-width:2.5;stroke-dasharray:7 5;fill:none;opacity:.8}

/* ================= 3D ANATOMY MODE ================= */
.an-page{position:relative;background:var(--viewport-bg);border-radius:var(--r-lg);border:1px solid var(--line);overflow:hidden;min-height:780px}
.an-header{padding:18px 24px 12px;display:flex;align-items:flex-start;justify-content:space-between;gap:16px;flex-wrap:wrap;border-bottom:1px solid color-mix(in srgb,var(--line) 70%,transparent);background:color-mix(in srgb,var(--overlay) 75%,transparent);backdrop-filter:blur(10px)}
.an-title-wrap{display:flex;flex-direction:column;gap:3px}
.an-step{font-size:12px;font-weight:700;color:var(--accent);letter-spacing:1.4px;text-transform:uppercase}
.an-title{font-size:24px;font-weight:800;color:var(--text-strong);letter-spacing:-.3px}
.an-right-stats{display:flex;flex-direction:column;align-items:flex-end;gap:8px}
.an-metric-badge{background:color-mix(in srgb,var(--overlay) 80%,transparent);border:1px solid color-mix(in srgb,var(--accent) 30%,transparent);border-radius:var(--r-md);padding:6px 14px;font-size:13px;font-weight:700;color:var(--text)}
.an-metric-badge b{color:var(--accent)}

.an-layers{display:flex;gap:6px;flex-wrap:wrap}
.an-layer-pill{padding:5px 12px;border-radius:var(--r-pill);font-size:12px;font-weight:700;cursor:pointer;transition:.18s;border:1px solid var(--line);background:var(--surface-2);color:var(--text-2)}
.an-layer-pill:hover{color:var(--text);border-color:var(--accent)}
.an-layer-pill.active{background:color-mix(in srgb,var(--accent) 18%,transparent);border-color:var(--accent);color:var(--accent-ink);box-shadow:var(--glow)}
.an-layer-pill.hidden{opacity:.45;text-decoration:line-through}

.an-viewport{position:relative;width:100%;height:600px;overflow:hidden}

/* Callout Overlay Layer */
.an-callout-overlay{position:absolute;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:20}
.an-cards-layer{position:absolute;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:25}
.an-card{position:absolute;background:color-mix(in srgb,var(--overlay) 92%,transparent);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border:1px solid color-mix(in srgb,var(--accent) 38%,transparent);border-radius:var(--r-md);padding:12px 16px;max-width:280px;box-shadow:var(--shadow-pop);color:var(--text);font-size:13px;line-height:1.45;pointer-events:auto;transition:transform .12s,opacity .2s;transform:translate(-50%,-50%)}
.an-card:hover{border-color:var(--accent);box-shadow:var(--glow);transform:translate(-50%,-53%)}
.an-card strong{color:var(--accent-ink);font-weight:700}
.an-card .card-pin{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--accent);margin-right:6px;box-shadow:var(--glow-dot)}

/* Hand Drag Hint */
.drag-hint{position:absolute;bottom:22px;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:11px;background:color-mix(in srgb,var(--overlay) 88%,transparent);backdrop-filter:blur(10px);padding:9px 20px;border-radius:var(--r-pill);border:1px solid color-mix(in srgb,var(--accent) 30%,transparent);color:var(--text);font-size:13.5px;font-weight:700;pointer-events:none;transition:opacity .4s;z-index:30;box-shadow:var(--shadow-pop)}
.drag-hint.fade{opacity:0}

/* Bottom Controls */
.an-bottom-bar{padding:14px 22px;background:color-mix(in srgb,var(--overlay) 85%,transparent);border-top:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
.an-stepper{display:flex;align-items:center;gap:10px}
.an-step-btn{padding:9px 16px;border-radius:var(--r-md);font-size:13px;font-weight:700;background:var(--surface-2);border:1px solid var(--line);color:var(--text);transition:.18s}
.an-step-btn:hover:not(:disabled){border-color:var(--accent);color:var(--accent)}
.an-step-btn:disabled{opacity:.4;cursor:not-allowed}
.an-step-dots{display:flex;gap:6px}
.an-dot{width:9px;height:9px;border-radius:50%;background:var(--line-2);transition:.2s;cursor:pointer}
.an-dot.active{background:var(--accent);transform:scale(1.25);box-shadow:var(--glow-dot)}

.an-flow-toggles{display:flex;gap:8px}
.an-btn{padding:9px 15px;border-radius:var(--r-md);font-size:13px;font-weight:700;background:var(--surface-2);border:1px solid var(--line);color:var(--text);transition:.18s;display:flex;align-items:center;gap:7px}
.an-btn:hover{border-color:var(--accent);color:var(--accent)}
.an-btn.active{background:color-mix(in srgb,var(--accent) 16%,transparent);border-color:var(--accent);color:var(--accent);box-shadow:var(--glow)}
.an-btn.primary{background:var(--primary-fill);color:var(--on-primary);border:none;box-shadow:var(--glow)}

/* Apparatus Quick Bar */
.an-pick-item{padding:7px 13px;border-radius:var(--r-sm);background:var(--surface-2);border:1px solid var(--line);font-size:12px;font-weight:700;color:var(--text-2);white-space:nowrap;transition:.18s}
.an-pick-item:hover{color:var(--text);border-color:var(--accent)}
.an-pick-item.active{background:var(--primary-fill);color:var(--on-primary);border-color:transparent;box-shadow:var(--glow)}

/* Theory, Labs, Quiz existing styles preserved */
.theory-sec{margin-bottom:34px}
.sec-title{font-size:23px;font-weight:800;margin-bottom:6px;display:flex;align-items:center;gap:11px}
.sec-title .ico{width:40px;height:40px;border-radius:var(--r-md);background:var(--primary-fill);display:flex;align-items:center;justify-content:center;font-size:20px;box-shadow:var(--glow)}
.sec-sub{color:var(--text-2);font-size:14px;margin-bottom:18px}
.th-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:16px}
.th-card{background:var(--surface);border:1px solid var(--line);border-radius:var(--r-lg);padding:22px;transition:.25s;position:relative;overflow:hidden}
.th-card::before{content:"";position:absolute;top:0;left:0;right:0;height:3px;background:var(--accent)}
.th-card:hover{transform:translateY(-4px);box-shadow:var(--shadow-pop);border-color:var(--line-2)}
.th-card h3{font-size:16.5px;margin-bottom:12px;color:var(--accent-ink)}
.th-formula{background:var(--surface-2);border:1px solid var(--line);border-radius:var(--r-md);padding:13px 16px;margin:10px 0;font-size:16px;overflow-x:auto;text-align:center}
.th-card p{font-size:13.5px;color:var(--text-2)}
.th-card b{color:var(--text)}


.quiz-card{background:var(--surface);border:1px solid var(--line);border-radius:var(--r-lg);padding:30px;max-width:820px;margin:0 auto}
.quiz-q{font-size:20px;font-weight:700;margin-bottom:20px}
.q-answers{display:grid;gap:10px;margin-bottom:22px}
.q-ans{padding:14px 18px;background:var(--surface-2);border:2px solid var(--line);border-radius:var(--r-md);cursor:pointer;transition:.18s;text-align:left;font-size:15px;color:var(--text)}
.q-ans:hover{border-color:var(--accent)}
.q-ans.sel{border-color:var(--accent);background:color-mix(in srgb,var(--accent) 12%,transparent)}
.q-ans.correct{border-color:var(--ok);background:color-mix(in srgb,var(--ok) 13%,transparent)}
.q-ans.wrong{border-color:var(--danger);background:color-mix(in srgb,var(--danger) 13%,transparent)}
.q-opts{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:12px 0 20px}
.q-opt{padding:12px;background:var(--surface-2);border:2px solid var(--line);border-radius:var(--r-md);font-weight:700;font-size:14px;transition:.18s;text-align:center;color:var(--text)}
.q-opt:hover{border-color:var(--accent)}
.q-opt.sel{border-color:var(--accent);background:color-mix(in srgb,var(--accent) 13%,transparent)}
.quiz-score{font-size:60px;font-weight:800;color:var(--accent-ink);margin:14px 0}
.prog-bar{height:7px;background:var(--surface-2);border-radius:var(--r-sm);overflow:hidden;margin-bottom:20px}
.prog-fill{height:100%;background:var(--accent);transition:width .35s}
.q-nav{display:flex;justify-content:space-between;gap:10px}
.toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%) translateY(20px);background:var(--surface-2);border:1px solid var(--accent);color:var(--text);padding:13px 24px;border-radius:var(--r-md);box-shadow:var(--shadow-pop);z-index:999;opacity:0;transition:.3s;pointer-events:none;font-weight:600;font-size:14px}
.toast.show{opacity:1;transform:translateX(-50%) translateY(0)}
.page-head{margin-bottom:22px}
.page-head h1{font-size:28px;font-weight:800;color:var(--text-strong);display:inline-block}
.page-head p{color:var(--text-2);font-size:14.5px;margin-top:4px}

/* ================= SEQUENTIAL DETAIL INSPECTOR & SAFETY MODE ================= */
.an-detail-card{position:absolute;top:20px;right:20px;width:370px;max-width:calc(100% - 40px);max-height:calc(100% - 40px);overflow-y:auto;background:color-mix(in srgb,var(--overlay) 93%,transparent);backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);border:1px solid color-mix(in srgb,var(--accent) 35%,transparent);border-radius:var(--r-pill);padding:18px 20px;box-shadow:var(--shadow-pop);color:var(--text);z-index:30;pointer-events:auto;animation:anCardSlideIn .35s cubic-bezier(.16,1,.3,1);transition:border-color .25s,box-shadow .25s}
.an-detail-card.changing{opacity:0;transform:translateY(8px) scale(.98);transition:opacity .16s ease-in,transform .16s ease-in}
@keyframes anCardSlideIn{from{opacity:0;transform:translateY(16px) scale(.96)}to{opacity:1;transform:translateY(0) scale(1)}}
.an-card-header{display:flex;align-items:center;justify-content:space-between;margin-bottom:12px;padding-bottom:10px;border-bottom:1px solid color-mix(in srgb,var(--accent) 18%,transparent)}
.an-card-badge{font-size:11px;font-weight:800;letter-spacing:1.2px;text-transform:uppercase;color:var(--accent);background:color-mix(in srgb,var(--accent) 14%,transparent);padding:3px 10px;border-radius:var(--r-pill);border:1px solid color-mix(in srgb,var(--accent) 30%,transparent)}
.an-card-counter{font-size:12px;font-weight:700;color:var(--text-2)}
.an-detail-title{font-size:18px;font-weight:800;color:var(--text-strong);margin:0 0 12px;line-height:1.3}
.an-sec-item{margin-bottom:10px;padding:10px 12px;border-radius:var(--r-md);font-size:12.5px;line-height:1.45;border-left:3px solid transparent}
.an-sec-item strong{display:flex;align-items:center;gap:6px;font-size:12px;font-weight:800;text-transform:uppercase;letter-spacing:.5px;margin-bottom:4px}
.an-sec-what{background:color-mix(in srgb,var(--surface-3) 55%,transparent);border-left-color:var(--accent);color:var(--text)}
.an-sec-what strong{color:var(--accent)}
.an-sec-danger{background:color-mix(in srgb,var(--danger) 12%,transparent);border-left-color:var(--danger);color:var(--danger-ink);border:1px solid color-mix(in srgb,var(--danger) 25%,transparent);border-left-width:4px}
.an-sec-danger strong{color:var(--danger)}
.an-sec-burns{background:color-mix(in srgb,var(--hot) 12%,transparent);border-left-color:var(--hot);color:var(--hot-ink);border:1px solid color-mix(in srgb,var(--hot) 25%,transparent);border-left-width:4px}
.an-sec-burns strong{color:var(--hot)}
.an-sec-rule{background:color-mix(in srgb,var(--ok) 12%,transparent);border-left-color:var(--ok);color:var(--ok-ink);border:1px solid color-mix(in srgb,var(--ok) 25%,transparent);border-left-width:4px}
.an-sec-rule strong{color:var(--ok)}
.an-card-actions{display:flex;gap:8px;margin-top:14px;padding-top:10px;border-top:1px solid color-mix(in srgb,var(--accent) 18%,transparent);flex-wrap:wrap}
.an-card-btn{flex:1;min-width:90px;display:flex;align-items:center;justify-content:center;gap:6px;padding:8px 10px;border-radius:var(--r-sm);font-size:12px;font-weight:700;cursor:pointer;border:1px solid color-mix(in srgb,var(--accent) 35%,transparent);background:color-mix(in srgb,var(--overlay) 80%,transparent);color:var(--text);transition:all .2s}
.an-card-btn:hover{background:color-mix(in srgb,var(--accent) 20%,transparent);border-color:var(--accent);color:var(--text-strong);transform:translateY(-1px)}
.an-card-btn:disabled{opacity:.35;cursor:not-allowed;transform:none}
.an-card-btn.primary{background:var(--primary-fill);border-color:var(--accent);color:var(--on-primary)}
.an-card-btn.hazard{background:color-mix(in srgb,var(--danger) 18%,transparent);border-color:color-mix(in srgb,var(--danger) 45%,transparent);color:var(--danger-ink)}
.an-card-btn.hazard:hover{background:color-mix(in srgb,var(--danger) 32%,transparent);border-color:var(--danger);color:var(--text-strong)}

.an-detail-strip{display:flex;align-items:center;gap:8px;padding:10px 18px;background:color-mix(in srgb,var(--overlay) 85%,transparent);border-top:1px solid color-mix(in srgb,var(--line) 70%,transparent);overflow-x:auto;scrollbar-width:thin}
.an-detail-chip{flex-shrink:0;display:flex;align-items:center;gap:8px;padding:6px 14px;border-radius:var(--r-pill);background:color-mix(in srgb,var(--overlay) 80%,transparent);border:1px solid color-mix(in srgb,var(--accent) 22%,transparent);color:var(--text-2);font-size:12px;font-weight:700;cursor:pointer;transition:all .2s}
.an-detail-chip:hover{border-color:var(--accent);color:var(--text-strong);background:color-mix(in srgb,var(--accent) 12%,transparent)}
.an-detail-chip.active{background:color-mix(in srgb,var(--accent) 22%,transparent);border-color:var(--accent);color:var(--accent);box-shadow:var(--glow)}
.an-chip-num{width:18px;height:18px;border-radius:50%;background:color-mix(in srgb,var(--accent) 20%,transparent);color:var(--accent);font-size:10.5px;display:flex;align-items:center;justify-content:center}
.an-detail-chip.active .an-chip-num{background:var(--accent);color:var(--bg);font-weight:900}

.an-hazard-modal{position:fixed;top:0;left:0;width:100vw;height:100vh;background:color-mix(in srgb,var(--scrim) 85%,transparent);backdrop-filter:blur(12px);display:flex;align-items:center;justify-content:center;z-index:9999;opacity:0;pointer-events:none;transition:opacity .25s ease}
.an-hazard-modal.show{opacity:1;pointer-events:auto}
.an-hazard-box{width:540px;max-width:92vw;background:var(--bg);border:2px solid var(--danger);border-radius:var(--r-pill);padding:24px 28px;box-shadow:var(--shadow-pop);animation:anHazardPop .3s cubic-bezier(.16,1,.3,1);color:var(--text-strong)}
@keyframes anHazardPop{from{transform:scale(.9) translateY(20px);opacity:0}to{transform:scale(1) translateY(0);opacity:1}}
.an-hazard-head{display:flex;align-items:center;gap:12px;font-size:18px;font-weight:800;color:var(--danger);margin-bottom:14px}
.an-hazard-body{font-size:13.5px;line-height:1.6;color:var(--text);margin-bottom:20px}
.an-hazard-body b{color:var(--danger-ink)}
.an-hz-box{border-radius:var(--r-md);padding:12px;margin-top:10px}
.an-hz-box div{margin-top:4px}
.an-hz-box.red{background:color-mix(in srgb,var(--danger) 15%,transparent);border:1px solid var(--danger);color:var(--danger-ink)}
.an-hz-box.red b{color:var(--danger)}
.an-hz-box.green{background:color-mix(in srgb,var(--ok) 15%,transparent);border:1px solid var(--ok);color:var(--ok-ink)}
.an-hz-box.green b{color:var(--ok)}

/* ================= 3D ANATOMY v2: layers, tooltips, practice bench ================= */
.an-viewport{height:min(66vh,680px);min-height:460px}
.an-metric-badge small{display:block;font-size:11px;font-weight:600;color:var(--text-2);margin-top:1px}
.an-layer-pill.xray{background:color-mix(in srgb,var(--accent-2) 14%,transparent);border-color:var(--accent-2);color:var(--accent-2-ink);border-style:dashed}
.an-dot.lab{background:var(--warn-dim)}
.an-dot.lab.active{background:var(--warn);box-shadow:0 0 10px var(--warn)}
.an-pick-lab{font-size:10px;font-weight:800;color:var(--warn-ink);background:color-mix(in srgb,var(--warn) 15%,transparent);border-radius:var(--r-sm);padding:1px 5px;margin-left:4px}
.an-pick-item.active .an-pick-lab{color:var(--text-strong);background:rgba(255,255,255,.2)}
.an-card-btn.lab{width:100%;margin-top:8px;background:color-mix(in srgb,var(--warn) 14%,transparent);border-color:color-mix(in srgb,var(--warn) 50%,transparent);color:var(--warn-ink)}
.an-card-btn.lab:hover{background:color-mix(in srgb,var(--warn) 28%,transparent);border-color:var(--warn);color:var(--text-strong)}
.an-btn:disabled{opacity:.4;cursor:not-allowed}
.an-nogl{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:var(--danger-ink);font-weight:700;font-size:15px;text-align:center;padding:20px;z-index:40}
.an-tip{position:absolute;z-index:45;pointer-events:none;opacity:0;transition:opacity .12s;background:color-mix(in srgb,var(--overlay) 94%,transparent);border:1px solid color-mix(in srgb,var(--accent) 45%,transparent);border-radius:var(--r-sm);padding:6px 10px;font-size:12.5px;color:var(--text);max-width:260px;box-shadow:var(--shadow-pop)}
.an-tip b{font-weight:700}
.an-tip span{display:block;font-size:11px;color:var(--accent-ink);margin-top:2px}

/* practice mode hides the inspection UI */
.an-pr-top,.an-pr-bar,.an-pr-callouts,.an-pr-status{display:none}
.an-page.practice-mode .an-pr-top,.an-page.practice-mode .an-pr-bar,.an-page.practice-mode .an-pr-callouts,.an-page.practice-mode .an-pr-status{display:block}
.an-page.practice-mode .an-detail-strip,.an-page.practice-mode #anCardsLayer,.an-page.practice-mode .drag-hint{display:none}
.an-page.practice-mode #anTourBtn,.an-page.practice-mode #anHazardBtn{display:none}
.an-pr-top{position:absolute;top:14px;right:14px;z-index:32;display:flex;flex-direction:column;align-items:flex-end;gap:8px;max-width:calc(100% - 28px)}
.an-page.practice-mode .an-pr-top{display:flex}
.an-pr-readout{background:color-mix(in srgb,var(--overlay) 92%,transparent);border:1px solid color-mix(in srgb,var(--text-2) 25%,transparent);border-radius:var(--r-md);padding:8px 14px;font-family:var(--font-mono);box-shadow:var(--shadow-pop)}
.an-pr-ro-label{font-size:10.5px;letter-spacing:1.4px;text-transform:uppercase;color:var(--text-2)}
.an-pr-ro-val{font-size:17px;font-weight:700;color:var(--text-strong);white-space:nowrap}
.an-pr-probes{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end;align-items:center}
.an-pr-probes-lbl{font-size:11px;color:var(--text-2);font-weight:700;margin-right:2px}
.an-pr-pill{padding:4px 11px;border-radius:var(--r-pill);font-size:12px;font-weight:700;background:color-mix(in srgb,var(--overlay) 85%,transparent);border:1px solid var(--line);color:var(--text-2);transition:.15s}
.an-pr-pill:hover{color:var(--text-strong);border-color:var(--ok)}
.an-pr-pill.active{background:var(--ok);color:var(--on-ok);border-color:var(--ok)}
.an-pr-callouts{position:absolute;inset:0;pointer-events:none;z-index:26}
.an-pr-callout{position:absolute;max-width:210px;background:color-mix(in srgb,var(--overlay) 90%,transparent);border:1px solid color-mix(in srgb,var(--accent) 35%,transparent);border-radius:var(--r-md);padding:8px 12px;font-size:12.5px;line-height:1.45;color:var(--text);box-shadow:var(--shadow-pop)}
.an-pr-callout b{color:var(--text-strong)}
.an-pr-status{position:absolute;z-index:28;pointer-events:none;width:270px}
.an-pr-status.pop .an-pr-status-card{animation:anCardSlideIn .35s cubic-bezier(.16,1,.3,1)}
.an-pr-status-card{background:var(--warn-card);border:1px solid color-mix(in srgb,var(--warn) 55%,transparent);border-radius:var(--r-md);padding:10px 14px;font-size:12.5px;line-height:1.45;color:var(--warn-ink);box-shadow:var(--shadow-pop)}
.an-pr-status-card b{display:block;font-size:11px;letter-spacing:1.5px;color:var(--warn-ink);margin-bottom:3px}
.an-pr-status-card div b{display:inline;font-size:inherit;letter-spacing:0;color:var(--text-strong)}
.an-pr-bar{position:absolute;left:50%;bottom:10px;transform:translateX(-50%);width:min(940px,calc(100% - 20px));z-index:33;background:color-mix(in srgb,var(--overlay) 93%,transparent);border:1px solid color-mix(in srgb,var(--text-2) 22%,transparent);border-radius:var(--r-pill);padding:6px 12px;box-shadow:var(--shadow-pop);backdrop-filter:blur(10px)}
.an-pr-row{display:flex;align-items:center;gap:7px;flex-wrap:wrap;justify-content:center;padding:3px 0}
.an-pr-row.col{flex-direction:column;gap:6px}
.an-pr-turn{font-size:11px;font-weight:800;letter-spacing:1px;color:var(--warn);text-transform:lowercase;font-family:var(--font-mono)}
.an-pr-task{display:inline-flex;align-items:center;gap:7px;font-size:13px;color:var(--text-3);padding:3px 10px 3px 4px;border-radius:var(--r-pill);background:color-mix(in srgb,var(--surface-3) 50%,transparent)}
.an-pr-task i{width:18px;height:18px;border-radius:50%;border:2px solid var(--line-strong);display:inline-flex;align-items:center;justify-content:center;font-style:normal;font-size:11px;font-weight:900}
.an-pr-task.cur{color:var(--text);background:color-mix(in srgb,var(--warn) 10%,transparent)}
.an-pr-task.cur i{border-color:var(--warn)}
.an-pr-task.done{color:var(--text-2)}
.an-pr-task.done i{background:var(--ok);border-color:var(--ok);color:var(--on-ok)}
.an-pr-q{font-size:14px;font-weight:600;color:var(--text);text-align:center}
.an-pr-q.ok{color:var(--ok-ink)}.an-pr-q.bad{color:var(--danger-ink)}
.an-pr-why{font-size:12.5px;color:var(--text);text-align:center;max-width:760px;line-height:1.5}
.an-pr-opts{display:flex;gap:7px;flex-wrap:wrap;justify-content:center}
.an-pr-opt{padding:6px 12px;border-radius:var(--r-md);font-size:12.5px;font-weight:600;background:color-mix(in srgb,var(--surface-3) 80%,transparent);border:1px solid var(--line-strong);color:var(--text);transition:.15s}
.an-pr-opt:hover{border-color:var(--accent);color:var(--text-strong)}
.an-pr-act{padding:7px 16px;border-radius:var(--r-md);font-size:13.5px;font-weight:800;background:var(--accent-ink);color:var(--on-accent);transition:.15s;user-select:none;touch-action:none}
.an-pr-act:hover{filter:brightness(1.08);transform:translateY(-1px)}
.an-pr-act:active{transform:translateY(1px) scale(.98)}
.an-pr-act.green{background:var(--ok);color:var(--on-ok)}
.an-pr-act.danger{background:color-mix(in srgb,var(--danger) 18%,transparent);color:var(--danger-ink);border:1px solid color-mix(in srgb,var(--danger) 50%,transparent)}
.an-pr-act.on{box-shadow:0 0 0 2px var(--warn) inset;color:var(--warn-ink)}
.an-pr-reset{width:34px;height:34px;border-radius:var(--r-md);border:1px solid var(--line-strong);color:var(--text-2);font-size:16px}
.an-pr-reset:hover{color:var(--text-strong);border-color:var(--accent)}
.an-pr-done{font-size:12.5px;font-weight:800;color:var(--ok)}

/* ================= ONE-SCREEN LAYOUT (no page scrolling on the work pages) ================= */
:root{--hdrH:70px}
body:has(#page-builder.active),body:has(#page-anatomy3d.active){overflow:hidden}

/* --- builder --- */
.toolbar{margin-bottom:8px;gap:6px}
.tb{padding:6px 10px;font-size:12.5px}
.view-btn{padding:5px 11px}
.tb-focus.active{background:color-mix(in srgb,var(--accent-2) 16%,transparent);border-color:var(--accent-2);color:var(--accent-2-ink)}
#canvas{width:100%;height:100%}
#container3D{height:100%!important;flex:1}
.export-dropdown button small{white-space:nowrap}
#exampleMenu{min-width:290px}
/* compact 3D overlays: one slim bar, legend on demand */
.overlay-3d-bar{top:10px;left:10px;right:10px}
.ov-group{padding:3px;gap:2px;background:color-mix(in srgb,var(--overlay) 78%,transparent)}
.ov-btn{padding:5px 9px;font-size:11.5px}
.ov-sep{width:1px;background:var(--line);margin:3px 4px}
.overlay-3d-legend{bottom:10px;left:10px;padding:8px 12px;font-size:11.5px}
.overlay-3d-legend.hidden{display:none}
.leg-close{margin-left:auto;color:var(--text-2);font-size:12px;padding:0 2px}
.leg-close:hover{color:var(--text-strong)}

/* --- 3D anatomy: header / [viewport | side panel] / bottom bar --- */
.an-page{display:flex;flex-direction:column;height:calc(100vh - var(--hdrH) - 24px);min-height:520px}
.an-header{padding:10px 16px;align-items:center;flex-wrap:nowrap;gap:14px;position:relative;z-index:60;flex-shrink:0}
.an-title-wrap{flex:1;min-width:0}
.an-title{font-size:19px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.an-step{font-size:11px}
.an-metric-badge{flex-shrink:0;padding:5px 12px;font-size:12px;max-width:300px}
.an-app-wrap{position:relative;flex-shrink:0}
.an-app-btn{display:flex;align-items:center;gap:7px;padding:9px 14px;border-radius:var(--r-md);background:var(--primary-fill);color:var(--on-primary);font-size:13.5px;box-shadow:var(--glow);white-space:nowrap}
.an-app-btn b{font-weight:800}
.an-app-btn span{opacity:.8;font-size:11px}
.an-picker-pop{display:none;position:absolute;top:calc(100% + 8px);left:0;width:min(640px,calc(100vw - 48px));background:var(--surface);border:1px solid var(--line-2);border-radius:var(--r-lg);padding:12px;box-shadow:var(--shadow-pop);z-index:80}
.an-picker-pop.open{display:block;animation:fadeIn .18s}
.an-pick-head{font-size:13px;font-weight:800;color:var(--text);margin-bottom:10px;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.an-pick-head small{font-weight:500;color:var(--text-2);font-size:11.5px}
.an-pick-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:6px}
.an-pick-item{display:flex;align-items:center;gap:8px;text-align:left;white-space:normal;padding:8px 10px;font-size:12.5px;line-height:1.25}
.an-pick-item b{min-width:30px;font-size:11px;color:var(--accent-ink);font-family:var(--font-mono)}
.an-pick-item.active b{color:var(--on-primary)}
.an-pick-item span{flex:1}
.an-pick-item i{font-style:normal}

.an-body{flex:1;display:flex;min-height:0;position:relative}
.an-viewport{flex:1;min-width:0;height:auto;min-height:0}
.an-layers{position:absolute;top:10px;left:10px;z-index:30;max-width:calc(100% - 330px);gap:5px}
.an-layer-pill{padding:4px 10px;font-size:11.5px;background:color-mix(in srgb,var(--overlay) 82%,transparent);backdrop-filter:blur(6px)}
.drag-hint{bottom:12px;padding:6px 14px;font-size:12px}
.an-side-open{position:absolute;top:10px;right:10px;z-index:31;display:none;padding:6px 12px;border-radius:var(--r-md);font-size:12px;font-weight:700;background:color-mix(in srgb,var(--overlay) 88%,transparent);border:1px solid color-mix(in srgb,var(--accent) 40%,transparent);color:var(--accent-ink)}
.an-side-open:hover{color:var(--text-strong);border-color:var(--accent)}
.an-page.side-collapsed .an-side-open{display:block}
.an-page.side-collapsed.practice-mode .an-side-open{top:auto;bottom:12px;right:12px}

.an-side{width:380px;flex-shrink:0;display:flex;flex-direction:column;min-height:0;border-left:1px solid var(--line);background:color-mix(in srgb,var(--overlay) 96%,transparent)}
.an-page.side-collapsed .an-side{display:none}
.an-side-head{display:flex;align-items:center;justify-content:space-between;padding:9px 12px 9px 16px;border-bottom:1px solid var(--line);font-size:13px;font-weight:800;color:var(--text);flex-shrink:0}
.an-side-close{width:30px;height:28px;border-radius:var(--r-sm);border:1px solid var(--line);color:var(--text-2);font-size:15px;font-weight:800}
.an-side-close:hover{color:var(--text-strong);border-color:var(--accent)}
.an-side-scroll{flex:1;overflow-y:auto;padding:12px 14px 16px;display:flex;flex-direction:column;gap:10px}

/* detail chips wrap inside the panel instead of a sideways-scrolling strip */
.an-detail-strip{display:flex;flex-wrap:wrap;gap:6px;padding:0;background:none;border:none;overflow:visible}
.an-detail-chip{padding:5px 10px 5px 6px;font-size:11.5px;max-width:100%}
.an-detail-chip span:last-child{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.an-cards-layer{position:static;width:auto;height:auto;pointer-events:auto}
.an-detail-card{position:static;width:auto;max-width:none;max-height:none;overflow:visible;padding:0;background:none;border:none;box-shadow:none;backdrop-filter:none;-webkit-backdrop-filter:none}
.an-detail-title{font-size:17px}
.an-card-actions{position:sticky;bottom:-16px;background:color-mix(in srgb,var(--overlay) 97%,transparent);padding-bottom:8px;margin-bottom:-8px}

/* bottom bar: one slim row */
.an-bottom-bar{padding:8px 14px;flex-shrink:0;gap:10px}
.an-step-btn{padding:7px 13px}
.an-flow-toggles{flex-wrap:wrap;gap:6px;justify-content:flex-end}
.an-btn{padding:7px 11px;font-size:12.5px}
.an-btn.danger{color:var(--danger-ink);border-color:color-mix(in srgb,var(--danger) 40%,transparent)}
.an-page:not(.practice-mode) #anHintsBtn{display:none}

/* practice mode: controls live in the side panel, the 3D stays clean */
.an-page.practice-mode .an-detail-strip,.an-page.practice-mode #anCardsLayer{display:none}
.an-page.practice-mode .an-pr-status,.an-page.practice-mode .an-pr-bar{display:block}
.an-page.hide-hints .an-pr-callouts{display:none!important}
.an-pr-status{position:static;width:auto;pointer-events:auto}
.an-pr-bar{position:static;transform:none;width:auto;left:auto;bottom:auto;background:none;border:none;box-shadow:none;backdrop-filter:none;padding:0;display:none}
.an-pr-top{top:10px;right:10px}
.an-page:not(.practice-mode) .an-pr-top,.an-page:not(.practice-mode) .an-pr-callouts{display:none!important}
.an-pr-sec{background:color-mix(in srgb,var(--overlay) 70%,transparent);border:1px solid var(--line);border-radius:var(--r-md);padding:10px 12px;margin-bottom:10px}
.an-pr-sec-t{display:flex;align-items:center;gap:8px;font-size:12px;font-weight:800;color:var(--text);text-transform:uppercase;letter-spacing:.6px;margin-bottom:8px}
.an-pr-sec-t small{text-transform:none;letter-spacing:0;font-weight:500;color:var(--text-2)}
.an-pr-sec-t .an-pr-reset{margin-left:auto;width:auto;height:auto;padding:3px 9px;font-size:11.5px;text-transform:none;letter-spacing:0}
.an-pr-acts{display:flex;flex-wrap:wrap;gap:6px}
.an-pr-act{flex:1 1 auto}
.an-pr-tasks{list-style:none;display:flex;flex-direction:column;gap:5px}
.an-pr-task{display:flex;align-items:flex-start;gap:9px;font-size:13px;line-height:1.35;padding:6px 8px;border-radius:var(--r-md);background:color-mix(in srgb,var(--surface-3) 45%,transparent);color:var(--text-3)}
.an-pr-task i{flex-shrink:0;margin-top:1px;color:var(--text-2)}
.an-pr-task.cur{color:var(--text);background:color-mix(in srgb,var(--warn) 12%,transparent)}
.an-pr-task.cur i{color:var(--warn)}
.an-pr-done{margin-top:8px;font-size:13px;font-weight:800;color:var(--ok)}
.an-pr-q{text-align:left;font-size:13.5px;margin-bottom:8px}
.an-pr-why{text-align:left;font-size:12.5px}
.an-pr-opts{flex-direction:column;align-items:stretch}
.an-pr-opt{text-align:left;padding:8px 11px}
.an-pr-status-card{margin-bottom:10px}

@media(max-width:1200px){
  .an-side{width:320px}
}

/* ================= FORMULAS (KaTeX or built-in fallback) ================= */
.th-formula{min-height:58px;display:flex;align-items:center;justify-content:center;color:var(--text)}
.th-formula .katex{font-size:1.18em}
.tx{font-family:'Cambria Math','Times New Roman',serif;font-size:21px;font-style:italic;letter-spacing:.3px;display:inline-flex;align-items:center;flex-wrap:wrap;justify-content:center;gap:1px}
.tx sup,.tx sub{font-size:.62em}
.tx-t{font-style:normal;font-family:var(--font-ui);font-size:.8em}
.tx-fr{display:inline-flex;flex-direction:column;align-items:center;vertical-align:middle;margin:0 4px;line-height:1.15}
.tx-fr>span:first-child{border-bottom:1.5px solid currentColor;padding:0 4px 1px}
.tx-fr>span:last-child{padding:1px 4px 0}
.tx-sq{border-top:1.5px solid currentColor;padding:0 2px}
.tx-sp{display:inline-block;width:14px}.tx-sp2{display:inline-block;width:30px}

/* ================= QUIZ ================= */
.qz-head{display:flex;justify-content:space-between;gap:16px;align-items:flex-start;margin-bottom:16px}
.qz-head h3{font-size:20px;margin-bottom:4px}
.qz-muted{color:var(--text-2);font-size:13.5px}
.qz-best{background:color-mix(in srgb,var(--ok) 10%,transparent);border:1px solid color-mix(in srgb,var(--ok) 35%,transparent);border-radius:var(--r-md);padding:8px 14px;font-size:12px;color:var(--ok-ink);text-align:center;white-space:nowrap}
.qz-best b{display:block;font-size:22px;color:var(--ok)}
.qz-label{font-size:13px;font-weight:800;color:var(--text);margin:16px 0 8px;display:flex;align-items:center;gap:10px}
.qz-link{font-size:12px;font-weight:600;color:var(--accent)}
.qz-topics{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px}
.qz-topic{display:flex;align-items:center;gap:9px;text-align:left;padding:10px 12px;border-radius:var(--r-md);border:2px solid var(--line);background:var(--surface-2);font-size:13px;font-weight:600;color:var(--text-2);transition:.15s;line-height:1.3}
.qz-topic span{font-size:16px;width:20px;text-align:center}
.qz-topic small{margin-left:auto;font-size:11px;background:color-mix(in srgb,var(--text-2) 15%,transparent);border-radius:var(--r-md);padding:1px 7px}
.qz-topic:hover{border-color:var(--line-strong);color:var(--text)}
.qz-topic.sel{border-color:var(--accent);background:color-mix(in srgb,var(--accent) 10%,transparent);color:var(--text)}
.qz-start{margin-top:6px;padding:13px 30px;font-size:15px}
.qz-top{display:flex;justify-content:space-between;gap:10px;color:var(--text-2);font-size:13px;margin-bottom:8px;flex-wrap:wrap}
.qz-tag{color:var(--accent-ink);font-weight:600}
.q-ans b{display:inline-block;width:22px;color:var(--accent)}
.q-ans:disabled{cursor:default}
.q-ans.dim{opacity:.5}
.qz-exp{border-radius:var(--r-md);padding:12px 14px;font-size:14px;line-height:1.5;margin:-6px 0 18px}
.qz-exp.ok{background:color-mix(in srgb,var(--ok) 12%,transparent);border:1px solid color-mix(in srgb,var(--ok) 40%,transparent);color:var(--ok-ink)}
.qz-exp.bad{background:color-mix(in srgb,var(--danger) 12%,transparent);border:1px solid color-mix(in srgb,var(--danger) 40%,transparent);color:var(--danger-ink)}
.qz-hint{color:var(--text-2);font-size:13px;margin:-8px 0 18px}
.qz-bytopic{display:flex;flex-direction:column;gap:7px}
.qz-row{display:grid;grid-template-columns:minmax(0,1fr) 160px 44px;gap:10px;align-items:center;font-size:13px}
.qz-bar{height:8px;background:var(--surface-2);border-radius:var(--r-sm);overflow:hidden}
.qz-bar i{display:block;height:100%;border-radius:var(--r-sm)}
.qz-row b{text-align:right}
.qz-wrong{display:flex;flex-direction:column;gap:8px;max-height:360px;overflow-y:auto;padding-right:4px}
.qz-w{background:var(--surface-2);border:1px solid var(--line);border-radius:var(--r-md);padding:10px 13px;font-size:13px;line-height:1.45}
.qz-wq{font-weight:700;margin-bottom:4px}
.qz-wa{color:var(--text-2)}
.qz-wa s{color:var(--danger-ink)}.qz-wa b{color:var(--ok-ink)}
.qz-we{margin-top:4px;color:var(--text)}
.qz-perfect{text-align:center;font-size:16px;margin-top:14px}
.qz-actions{display:flex;gap:10px;justify-content:center;margin-top:20px;flex-wrap:wrap}
@media(max-width:600px){.qz-row{grid-template-columns:1fr 70px 36px}.qz-head{flex-direction:column}}

/* ================= LABS v2 + CALCULATOR ================= */
.calc-grid{display:grid;grid-template-columns:minmax(300px,420px) 1fr;gap:16px;align-items:start}
.calc-card{background:var(--surface);border:1px solid var(--line);border-radius:var(--r-lg);padding:18px 20px}
.calc-card h3{font-size:15px;color:var(--accent-ink);margin:6px 0 10px}
.calc-card label{display:flex;flex-direction:column;gap:6px;font-size:13px;color:var(--text-2);margin-bottom:12px;font-weight:600}
.calc-card input{background:var(--surface-2);border:1px solid var(--line);border-radius:var(--r-md);padding:9px 12px;color:var(--text);font-size:15px;font-weight:700}
.calc-card input:focus{outline:none;border-color:var(--accent)}
.calc-seg{display:flex;gap:4px;background:var(--surface-2);border:1px solid var(--line);border-radius:var(--r-md);padding:3px}
.calc-seg button{flex:1;padding:7px 8px;border-radius:var(--r-sm);font-size:12.5px;font-weight:700;color:var(--text-2)}
.calc-seg button.sel{background:color-mix(in srgb,var(--accent) 16%,transparent);color:var(--accent)}
.calc-presets{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px}
.calc-chip{padding:5px 10px;border-radius:var(--r-pill);font-size:12px;font-weight:600;background:var(--surface-2);border:1px solid var(--line);color:var(--text-2)}
.calc-chip:hover{color:var(--text-strong);border-color:var(--accent)}
.calc-results{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:14px}
.calc-big{background:var(--surface-2);border:1px solid var(--line);border-radius:var(--r-md);padding:12px 14px}
.calc-big span{display:block;font-size:12px;color:var(--text-2);font-weight:600}
.calc-big b{font-size:24px;font-weight:800;color:var(--text-strong)}
.calc-big.accent b{color:var(--accent-ink)}.calc-big.green b{color:var(--ok-ink)}.calc-big.red b{color:var(--danger-ink)}
.calc-warn{background:color-mix(in srgb,var(--warn) 10%,transparent);border:1px solid color-mix(in srgb,var(--warn) 40%,transparent);border-radius:var(--r-md);padding:10px 13px;font-size:13px;line-height:1.55;color:var(--warn-ink);margin-bottom:12px}
.calc-steps{padding-left:20px;font-size:13.5px;line-height:1.6;color:var(--text);margin-bottom:14px}
.calc-steps li{margin-bottom:8px}
.calc-steps .fm{display:inline-block;background:var(--surface-2);border:1px solid var(--line);border-radius:var(--r-sm);padding:1px 8px;color:var(--text);font-family:var(--font-mono);font-size:12.5px}
@media(max-width:900px){.calc-grid{grid-template-columns:1fr}}

/* ================= APARTMENT BOARD ================= */
body:has(#page-board.active){overflow:hidden}
.bd-page .an-side{width:400px}
.bd-task{max-width:560px;white-space:normal;line-height:1.4}
.bd-modes{display:inline-flex;flex-shrink:0;gap:3px;padding:3px;border-radius:var(--r-md);background:var(--panel2);border:1px solid var(--border)}
.bd-modes button{padding:7px 14px;border-radius:var(--r-md);font-size:13px;font-weight:700;color:var(--muted);transition:.15s}
.bd-modes button:hover{color:var(--text-strong)}
.bd-modes button.active{background:var(--accent);color:var(--on-accent)}
.bd-page .an-pr-act.on{color:var(--on-accent)}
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
.bf-say{font-size:14.5px;line-height:1.5;color:var(--text-strong);margin:2px 0 8px}
.bf-sub{margin:10px 0 6px}
.bf-list{display:flex;flex-direction:column;gap:6px;margin-top:10px}
.bf-case{display:block;width:100%;text-align:left;padding:9px 11px;border-radius:var(--r-md);background:var(--panel2);border:1px solid var(--border);transition:.15s}
.bf-case:hover{border-color:var(--accent)}
.bf-case b{display:flex;justify-content:space-between;gap:8px;font-size:12px;color:var(--text-2)}
.bf-case em{font-style:normal;color:var(--warn);letter-spacing:1px}
.bf-case span{display:block;margin-top:3px;font-size:13px;line-height:1.4;color:var(--text)}
.bf-case.done{border-color:color-mix(in srgb,var(--ok) 45%,transparent)}
.bf-lines{display:flex;flex-direction:column;gap:7px}
.bf-lines>div{display:grid;grid-template-columns:1fr auto;align-items:center;gap:4px 8px;padding-bottom:7px;border-bottom:1px solid color-mix(in srgb,var(--line) 60%,transparent)}
.bf-lines>div:last-child{border:none;padding-bottom:0}
.bf-lines b{font-size:13px;color:var(--text)}
.bf-lines .bf-sw{grid-row:2;grid-column:1;justify-self:start}
.bf-lines>div>span{grid-row:1/3;grid-column:2;display:flex;gap:5px}
.bf-sw{padding:4px 9px;border-radius:var(--r-md);font-size:12px;font-weight:600;color:var(--text-2);background:color-mix(in srgb,var(--surface-3) 70%,transparent);border:1px solid var(--line-2);transition:.15s}
.bf-sw.on{color:var(--ok-ink);border-color:color-mix(in srgb,var(--ok) 50%,transparent)}
.bf-sw:hover{border-color:var(--accent)}
.bd-chip.bf-w{white-space:normal;text-align:left;font-size:11.5px}
.bf-no{font-size:12.5px;margin-bottom:8px}
.bf-notes{list-style:none;display:flex;flex-direction:column;gap:4px;font-size:12px;line-height:1.4;color:var(--text-2)}
.bf-notes b{color:var(--text-strong);white-space:nowrap}
.bf-path{margin:0 0 0 18px;font-size:12.5px;line-height:1.5;color:var(--text);display:flex;flex-direction:column;gap:5px}
.bf-ok{border-color:color-mix(in srgb,var(--ok) 50%,transparent)}.bf-ok .an-pr-sec-t small{color:var(--warn);font-size:15px;letter-spacing:2px}
.bf-stat{display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:9px;font-size:12px;color:var(--text-2)}.bf-stat b{color:var(--text)}
.bd-dock .an-pr-act:disabled{opacity:.4;cursor:default;transform:none;filter:none}
.bd-steps{display:flex;gap:6px;margin-bottom:10px}
.bd-steps span{flex:1;display:flex;align-items:center;gap:6px;font-size:12px;font-weight:700;color:var(--muted);background:color-mix(in srgb,var(--surface-3) 50%,transparent);border-radius:var(--r-md);padding:6px 8px}
.bd-steps i{width:18px;height:18px;border-radius:50%;border:2px solid var(--line-strong);display:inline-flex;align-items:center;justify-content:center;font-style:normal;font-size:10px}
.bd-steps span.done{color:var(--ok-ink)}.bd-steps span.done i{background:var(--ok);border-color:var(--ok);color:var(--on-ok)}
.bd-sub{font-size:11.5px;color:var(--muted);line-height:1.4;margin:-4px 0 6px}
.bd-cat{display:grid;grid-template-columns:92px 1fr;gap:8px;align-items:center;margin-top:8px}
.bd-cat>span{font-size:11px;font-weight:700;color:var(--text-2);line-height:1.25}
.bd-chips{display:flex;flex-wrap:wrap;gap:6px}
.bd-chips.six{display:grid;grid-template-columns:repeat(6,1fr);gap:5px}
.bd-chip{position:relative;padding:6px 9px;border-radius:var(--r-md);background:var(--panel2);border:1px solid var(--border);font-size:12px;font-weight:700;color:var(--text);white-space:nowrap;transition:.15s}
.bd-chips.six .bd-chip{padding:6px 0;text-align:center}
.bd-chip:hover{border-color:var(--accent);color:var(--text-strong);transform:translateY(-1px)}
.bd-chip:active{transform:translateY(1px)}
.bd-chip.used{border-color:color-mix(in srgb,var(--ok) 55%,transparent);background:color-mix(in srgb,var(--ok) 9%,transparent)}
.bd-chip i{position:absolute;top:-7px;right:-6px;min-width:16px;height:16px;padding:0 4px;border-radius:var(--r-md);background:var(--ok);color:var(--on-ok);font-style:normal;font-size:10px;font-weight:900;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 2px var(--surface)}
.bd-groups{margin-top:10px;padding:7px 10px;border-radius:var(--r-md);background:color-mix(in srgb,var(--surface-3) 45%,transparent);font-size:11.5px;color:var(--text-2);line-height:1.55}
.bd-groups b{color:var(--text);margin-right:6px}
.bd-note{font-size:12px;color:var(--text-2);line-height:1.45;margin:8px 0 0}
.bd-note b{color:var(--text)}
.bd-row{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.bd-row .an-pr-act{flex:1 1 auto;font-size:12.5px;padding:7px 10px}
.bd-sel{margin-top:10px;padding:9px 10px;border-radius:var(--r-md);background:color-mix(in srgb,var(--accent) 8%,transparent);border:1px solid color-mix(in srgb,var(--accent) 30%,transparent);font-size:12.5px;line-height:1.45}
.bd-sel.act{background:color-mix(in srgb,var(--warn) 10%,transparent);border-color:color-mix(in srgb,var(--warn) 45%,transparent);color:var(--warn-ink)}
.bd-sel-h{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.bd-sel-h small{color:var(--muted);font-size:11px;white-space:nowrap}
.bd-ends{display:flex;flex-direction:column;gap:2px;margin-top:6px;color:var(--text);font-size:12px}
.bd-ends span::before{content:'●';color:var(--accent-ink);margin-right:6px;font-size:9px}
.bd-mini{flex:0 0 34px;height:32px;border-radius:var(--r-md);border:1px solid var(--line-2);color:var(--text);font-size:12px;transition:.15s}
.bd-mini:hover{border-color:var(--accent);color:var(--text-strong)}
.bd-score{margin-top:2px;font-size:13px;font-weight:800;color:var(--danger-ink)}
.bd-score.ok{color:var(--ok-ink)}
.bd-res{list-style:none;margin-top:8px;display:flex;flex-direction:column;gap:5px}
.bd-res li{display:flex;gap:8px;font-size:12.5px;line-height:1.4;padding:6px 8px;border-radius:var(--r-md);background:color-mix(in srgb,var(--surface-3) 45%,transparent)}
.bd-res li i{flex-shrink:0;width:18px;height:18px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-style:normal;font-size:11px;font-weight:900}
.bd-res li.ok i{background:var(--ok);color:var(--on-ok)}.bd-res li.bad i{background:var(--danger);color:#fff}
.bd-res li.bad{background:color-mix(in srgb,var(--danger) 10%,transparent);cursor:pointer;transition:background .15s}
.bd-res li.bad:hover{background:color-mix(in srgb,var(--danger) 18%,transparent)}
.bd-res li.focus{background:color-mix(in srgb,var(--warn) 10%,transparent);box-shadow:inset 0 0 0 2px var(--warn)}
.bd-res li b{display:block;color:var(--text)}
.bd-res li span{color:var(--danger-ink)}
.bd-res li em{display:block;margin-top:3px;font-style:normal;font-size:11px;font-weight:700;color:var(--warn-ink)}
.bd-passed{margin-top:8px}
.bd-passed summary{cursor:pointer;list-style:none;user-select:none;font-size:12px;font-weight:700;color:var(--ok-ink);padding:3px 2px}
.bd-passed summary::-webkit-details-marker{display:none}
.bd-passed summary::before{content:'▸ ';color:var(--text-3)}
.bd-passed[open] summary::before{content:'▾ '}
.bd-tests{margin-top:12px;padding-top:10px;border-top:1px dashed var(--line-2)}
.bd-log{margin-top:10px;display:flex;flex-direction:column;gap:6px}
.bd-log .msg{font-size:12.5px}
.bd-foot{margin-top:0}
.bd-ghost{flex:1;padding:8px 10px;border-radius:var(--r-md);border:1px solid var(--line-2);color:var(--text-2);font-size:12.5px;font-weight:700;transition:.15s}
.bd-ghost:hover{color:var(--text-strong);border-color:var(--accent)}
.bd-dock{flex-shrink:0;display:flex;gap:8px;padding:10px 14px;border-top:1px solid var(--border);background:color-mix(in srgb,var(--overlay) 98%,transparent)}
.bd-dock .an-pr-act{flex:1;padding:9px 10px;font-size:13px}
.bd-tools{position:absolute;top:10px;left:10px;z-index:30;display:flex;gap:6px}
.bd-tools button{height:32px;min-width:34px;padding:0 10px;border-radius:var(--r-md);background:color-mix(in srgb,var(--overlay) 88%,transparent);border:1px solid color-mix(in srgb,var(--accent) 35%,transparent);color:var(--text);font-size:15px;font-weight:700;backdrop-filter:blur(6px);transition:.15s}
.bd-tools button span{font-size:12px;margin-left:4px}
.bd-tools button:hover:not(:disabled){color:var(--text-strong);border-color:var(--accent)}
.bd-tools button:disabled{opacity:.35;cursor:default}
.bd-hint{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);z-index:30;max-width:calc(100% - 24px);padding:6px 14px;border-radius:var(--r-pill);background:color-mix(in srgb,var(--overlay) 88%,transparent);border:1px solid color-mix(in srgb,var(--accent) 28%,transparent);color:var(--text);font-size:12px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;pointer-events:none;backdrop-filter:blur(6px)}
.bd-hint b{color:var(--accent-ink)}
.bd-hint.act{border-color:color-mix(in srgb,var(--warn) 60%,transparent);color:var(--warn-ink)}
.bd-page kbd{display:inline-block;font-family:inherit;font-size:10.5px;font-weight:700;line-height:1.5;padding:0 5px;border-radius:4px;border:1px solid var(--line-strong);background:var(--surface-3);color:var(--text)}

/* ================= SHARED ADDITIONS: icons, logo marks, theme hooks ================= */
.i{width:16px;height:16px;flex-shrink:0;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.i-chev{width:14px;height:14px;opacity:.7;margin:0 -3px 0 -1px}
.tb,.an-app-btn,.tab-main{display:inline-flex;align-items:center;gap:6px}
.dd-cap{padding:8px 14px 3px;font-size:11px;font-weight:700;color:var(--text-3)}
.ico:empty,.qz-topic span:empty{display:none}
.drag-hint svg{color:var(--accent)}

"""
