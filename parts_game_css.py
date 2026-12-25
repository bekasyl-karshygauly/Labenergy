# -*- coding: utf-8 -*-
"""
The look of Labenergy: an electrician's workshop drawn as a game.
A tiled wall, a wooden bench, dark panels with thick borders, one yellow key for the next step.
parts_css.py keeps the layout of the inner pages and the tokens; this file goes after it.
"""

FONTS_HEAD = r"""<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Russo+One&family=Rubik:wght@400;500;600;700&display=swap">"""

GAME_CSS = r"""
/* ================= THE ROOM ================= */
[hidden]{display:none!important}
body{font-size:16px;line-height:1.5;background-color:var(--wall);background-size:120px 60px;
  background-image:linear-gradient(90deg,transparent calc(100% - 2px),var(--tile) 0),linear-gradient(transparent calc(100% - 2px),var(--tile) 0)}
.page{animation:none}
h1,h2,h3,.big,.key,.tab-main,.lib-tabs button,.tool,.view-btn,.tb,.who b,.quest-head,.steps{font-family:var(--font-display);font-weight:400}
:is(button,a,input,select,summary):focus-visible{outline:3px solid #fff;outline-offset:2px}

.hud{background:var(--p);border:4px solid var(--p-line);border-radius:18px;box-shadow:inset 0 3px 0 rgba(255,255,255,.14),0 6px 0 rgba(0,0,0,.25);color:#fff}
.big{display:flex;align-items:center;justify-content:center;width:100%;min-height:64px;padding:8px 18px;font-size:22px;color:var(--y-ink);background:var(--y);border:4px solid var(--y-line);border-radius:18px;box-shadow:inset 0 4px 0 rgba(255,255,255,.5),0 7px 0 var(--y-line)}
.big:hover{background:#ffd050}
.big:active{transform:translateY(5px);box-shadow:inset 0 4px 0 rgba(255,255,255,.5),0 2px 0 var(--y-line)}
.big.stop{color:#fff;background:#d93a2b;border-color:#5f130c;box-shadow:inset 0 4px 0 rgba(255,255,255,.3),0 7px 0 #5f130c}
.big.stop:hover{background:#e74838}
.big.stop:active{box-shadow:inset 0 4px 0 rgba(255,255,255,.3),0 2px 0 #5f130c}
.key,.tb{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:40px;padding:6px 14px;font-size:15px;line-height:1.15;color:#fff;background:var(--p2);border:3px solid var(--p-line);border-radius:12px;box-shadow:inset 0 2px 0 rgba(255,255,255,.16),0 4px 0 rgba(0,0,0,.28);white-space:nowrap}
:is(.key,.tb,.tool):hover{background:var(--p3);color:#fff;border-color:var(--p-line)}
:is(.key,.tb):active{transform:translateY(3px);box-shadow:inset 0 2px 0 rgba(255,255,255,.16),0 1px 0 rgba(0,0,0,.28)}
.i{width:20px;height:20px;flex-shrink:0;fill:none;stroke:currentColor;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}
.i-chev{width:15px;height:15px;margin-right:-4px}

/* ================= HEADER: profile and sections ================= */
.header{position:sticky;top:0;z-index:100;display:flex;align-items:flex-start;justify-content:space-between;gap:16px;padding:22px 24px 14px;background:none;border:0;backdrop-filter:none;pointer-events:none}
.header>*{pointer-events:auto}
.profile{display:flex;align-items:center;gap:14px;height:76px;padding:0 20px 0 16px;text-decoration:none;flex-shrink:0}
.ava{display:flex;align-items:center;justify-content:center;width:46px;height:50px}
.ava img{max-width:100%;max-height:100%}
.who b{display:block;font-size:20px;line-height:1.2;white-space:nowrap}
.xp{display:block;height:11px;margin-top:6px;border:2px solid var(--p-line);border-radius:7px;background:var(--p-dark);overflow:hidden}
.xp i{display:block;height:100%;background:var(--y);box-shadow:inset 0 2px 0 rgba(255,255,255,.45);transition:width .5s}
.sign{flex:1;min-width:0;align-self:center;text-align:center;font:400 34px/1 var(--font-display);color:rgba(8,70,66,.42);pointer-events:none;overflow:hidden;white-space:nowrap}
.net-chip,.install-btn{align-self:center;flex:none}
.net-chip{display:flex;align-items:center;gap:8px;padding:8px 14px;font:400 15px/1.2 var(--font-display);color:var(--y);border-width:3px;border-radius:12px;box-shadow:none}
.sign[hidden]~.net-chip{margin:0 auto}
.install-btn{min-height:46px}
.tabs{display:flex;align-items:center;gap:2px;height:60px;margin:0;padding:0 10px;flex-wrap:nowrap}
.tab-main{padding:8px 11px;font-size:18px;color:#fff;border:0;border-radius:10px;white-space:nowrap}
.tab-main:hover{background:rgba(255,255,255,.08);color:#fff}
.tab-main.active,.tab-main.active:hover{background:none;color:var(--y);box-shadow:none}

/* ================= WORKSHOP ================= */
:root{--wl:362px;--wr:24px;--wt:146px;--wb:214px}
#page-builder.active{position:fixed;inset:0}
body:has(#page-builder.active) .header{position:fixed;left:0;right:0}
.container{max-width:none;margin:0;padding:0}
.canvas-wrap{position:absolute;inset:0;display:block;min-height:0;background:none;border:0;border-radius:0;overflow:hidden}
#canvas{position:absolute;left:var(--wl);top:var(--wt);width:calc(100% - var(--wl) - var(--wr));height:calc(100% - var(--wt) - var(--wb));overflow:visible;touch-action:none}
.r-wall{fill:var(--wall)}.tile-line{fill:none;stroke:#0a4a46;stroke-opacity:.13;stroke-width:1.7}
.r-edge{fill:var(--wood-l)}.r-bench{fill:var(--wood)}
.cv-hint{fill:#0b4d49;font:400 21px var(--font-display);pointer-events:none}

/* task */
.quest{position:absolute;left:24px;top:118px;width:318px;max-height:calc(100% - 118px - var(--wb) - 6px);display:flex;flex-direction:column;overflow:hidden}
.quest-head{display:flex;align-items:baseline;justify-content:space-between;gap:10px;width:100%;padding:16px 20px 8px 22px;text-align:left;cursor:default}
.quest-head h2{font-size:22px;line-height:1.15;color:var(--y)}
.quest-head b{flex-shrink:0;font-size:15px;font-weight:400;color:#a9c6c9}
.quest-body{display:flex;flex-direction:column;min-height:0;overflow-y:auto;padding:2px 20px 14px 22px}
.steps{list-style:none;display:flex;flex-direction:column;gap:6px;font-size:16px;line-height:1.25}
.steps li{display:grid;grid-template-columns:18px 1fr;gap:4px;color:#a9c6c9}
.steps li i{font-style:normal}
.steps li.ok{color:#fff}.steps li.ok i::before{content:'✓'}
.steps li.cur{color:#fff}.steps li.cur i::before{content:'';display:block;width:0;height:0;margin:4px 0 0 2px;border:6px solid transparent;border-left:9px solid var(--y)}
.steps li:not(.ok):not(.cur) i::before{content:'';display:block;width:6px;height:6px;margin:7px 0 0 4px;border-radius:50%;background:#6d989e}
.steps .tale{display:block;margin-bottom:4px;font:400 14.5px/1.45 var(--font-ui);color:#dcebec}
.quest-keys{display:flex;flex-wrap:wrap;gap:8px;padding:12px 0 4px}
.quest-keys .key{min-height:36px;padding:4px 12px;font-size:14px}
body:not(:has(#formulaBar .formula-card)) .key.math{display:none}
.quest.win{animation:win .5s cubic-bezier(.3,1.6,.5,1)}
.quest.done{border-color:var(--y-line);box-shadow:inset 0 3px 0 rgba(255,255,255,.14),0 0 0 4px var(--y),0 10px 0 rgba(0,0,0,.25)}
@keyframes win{0%{transform:scale(.9)}60%{transform:scale(1.04)}100%{transform:none}}
.statusbar{display:flex;flex-direction:column;gap:6px;margin:0;min-height:0;max-height:none;overflow:visible}
.statusbar:not(:empty){margin-top:12px}
.msg{padding:9px 11px;border:0;border-radius:10px;font:400 14px/1.4 var(--font-ui);color:#fff;animation:none}
.msg.info{padding:0;background:none;color:#dcebec}
.msg.success{background:#2c6e3b}.msg.warn{background:#7a5410}.msg.error{background:#8d2b20}

/* views, schemes, file */
.toolbar{position:absolute;right:24px;top:94px;display:flex;align-items:flex-start;gap:8px;margin:0;flex-wrap:nowrap}
.view-switch{display:flex;gap:3px;padding:3px;border-width:3px;border-radius:13px;background:var(--p-dark);box-shadow:0 4px 0 rgba(0,0,0,.25)}
.view-btn{min-height:34px;padding:4px 13px;font-size:15px;color:#cfe3e4;border-radius:9px}
.view-btn:hover{color:#fff;background:rgba(255,255,255,.08)}
.view-btn.active,.view-btn.active:hover{background:var(--p3);color:#fff;box-shadow:none}
.toolbar .tb{min-height:46px}
.tb-focus.active{background:var(--p3);color:#fff;border-color:var(--p-line)}
.export-dropdown{left:auto;right:0;min-width:290px;max-height:calc(100vh - 170px);overflow-y:auto;padding:8px;background:var(--p);border:4px solid var(--p-line);border-radius:16px;box-shadow:0 8px 0 rgba(0,0,0,.28);animation:none}
.export-dropdown button{padding:8px 12px;font:500 15px/1.3 var(--font-ui);color:#fff;border-radius:10px}
.export-dropdown button:hover{background:var(--p2);color:#fff}
.export-dropdown button small{font-size:12.5px;color:#a9c6c9;white-space:normal;text-align:right}
.export-dropdown .sep{background:var(--p-line)}
#exampleMenu{min-width:min(440px,calc(100vw - 40px))}
.dd-cap{padding:8px 12px 2px;font:400 14px var(--font-display);color:var(--y)}

/* bench: tools, parts, the big key */
.dock{position:absolute;left:24px;right:24px;bottom:26px;display:flex;align-items:flex-end;gap:24px;pointer-events:none}
.dock>*{pointer-events:auto}
.bag{position:relative;flex:1;min-width:0;height:140px;display:flex;gap:14px;padding:13px 14px}
.tools{flex-shrink:0;display:grid;grid-template-columns:78px 78px;gap:6px}
.tool{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;font-size:12.5px;color:#dcebec;background:#1d383f;border:3px solid var(--p-line);border-radius:12px}
.tool.active{background:var(--p3);border-color:var(--y);color:#fff}
.lib{flex:1;min-width:0;height:auto;max-height:none;padding:0;background:none;border:0;border-radius:0;overflow:visible}
.lib-tabs{position:absolute;left:174px;right:12px;bottom:calc(100% + 1px);display:flex;gap:3px}
.lib-tabs button{position:relative;padding:7px 13px 6px;font-size:14.5px;color:#a9c6c9;background:#1d383f;border:4px solid var(--p-line);border-bottom:0;border-radius:12px 12px 0 0;white-space:nowrap}
.lib-tabs button:hover{color:#fff}
.lib-tabs button[aria-selected="true"]{z-index:1;margin-bottom:-6px;padding-bottom:12px;background:#2c4e57;color:#fff}
.lib-tabs button.want::after{content:'';position:absolute;right:-3px;top:-7px;width:14px;height:14px;border-radius:50%;background:var(--y);border:3px solid var(--y-line)}
.lib-row{display:flex;gap:20px;height:100%;overflow-x:auto;overflow-y:hidden;scrollbar-width:none;overscroll-behavior-x:contain}
.lib-grid{display:flex;gap:8px;flex:none;position:relative}
.lib-grid+.lib-grid::before{content:'';position:absolute;left:-12px;top:14px;bottom:14px;width:4px;border-radius:2px;background:var(--p-line)}
.lib-item{position:relative;flex:none;width:99px;height:100%;padding:5px 3px 5px;gap:2px;justify-content:flex-end;background:var(--p2);border:3px solid var(--p-line);border-radius:14px;transition:none;touch-action:pan-x}
.lib-item:hover{background:var(--p3);border-color:var(--p-line);transform:none;box-shadow:none}
.lib-item.active{background:var(--p3);border-color:var(--y);box-shadow:none}
.lib-item img{flex:1;min-height:0;width:88%;object-fit:contain;pointer-events:none}
.lib-item span,.lib-item:hover span{font:500 12px/1.15 var(--font-ui);color:#fff}
.lib-item .cnt{position:absolute;right:4px;top:3px;min-width:21px;padding:0 5px;font:400 14px/21px var(--font-display);color:var(--y-ink);background:var(--y);border-radius:8px}
.lib-item.want{border-color:var(--y);animation:want .8s ease-in-out infinite alternate}
@keyframes want{to{background:#5b9aa4}}
.go{position:relative;flex:0 0 250px}
.go .big{min-height:118px;font-size:29px;border-radius:18px}
.go .off{position:absolute;right:0;bottom:calc(100% + 14px)}
.box-drag{position:fixed;left:0;top:0;z-index:500;width:104px;pointer-events:none;filter:drop-shadow(0 10px 6px rgba(0,0,0,.3))}

/* the chosen part takes the place of the parts in the box */
.inspector{display:none;flex:1;min-width:0;height:auto;min-height:0;padding:0;background:none;border:0;border-radius:0;overflow:visible}
body.has-sel .inspector{display:block}
body.has-sel .lib{flex:0 0 0}body.has-sel .lib-row{visibility:hidden;width:0}
.insp{display:grid;grid-template-columns:minmax(190px,1.3fr) minmax(150px,1fr) minmax(210px,1.15fr);gap:16px;height:100%;padding-right:30px;position:relative}
.insp>*{min-height:0;overflow-y:auto;scrollbar-width:thin}
.insp h3{font-size:18px;line-height:1.15;margin:0 0 6px;gap:8px}
.badge,.badge.pe{padding:1px 8px;font:400 14px/1.5 var(--font-display);color:var(--y-ink);background:var(--y);border-radius:7px}
.insp-info{margin:0;padding:0;border:0;background:none;font-size:13.5px;line-height:1.4;color:#dcebec}
.insp-num{display:flex;flex-direction:column;gap:8px}
.insp label{display:block;margin:0;font-size:13px;font-weight:500;color:#cfe3e4}
.insp input[type=number]{display:block;width:100%;margin-top:3px;padding:6px 10px;font:600 16px var(--font-ui);color:#14202b;background:#fff;border:3px solid var(--p-line);border-radius:10px}
.insp input:focus{border-color:var(--y)}
.insp-math{margin:0;padding:8px 11px;border:0;border-radius:10px;background:#1d383f;font-size:13.5px;line-height:1.45;color:#dcebec}
.insp-math b{color:#fff}
.insp-btns{display:flex;flex-flow:row wrap;align-content:flex-start;gap:7px;margin:0}
.ib{flex:1 1 calc(50% - 7px);padding:7px 9px;font:500 13.5px/1.2 var(--font-ui);color:#fff;background:var(--p2);border:3px solid var(--p-line);border-radius:11px}
.ib:hover{color:#fff;background:var(--p3);border-color:var(--p-line)}
.ib.green,.ib.accent{color:var(--y-ink);background:var(--y);border:3px solid var(--y-line);box-shadow:none}
.ib.red{color:#fff;background:#8d2b20;border-color:var(--p-line)}
.ib:is(.green,.accent):hover{background:#ffd050;color:var(--y-ink);border-color:var(--y-line)}.ib.red:hover{background:#a93a2c}
.insp-x{position:absolute;right:-6px;top:-4px;width:30px;height:30px;font-size:15px;color:#cfe3e4;border-radius:9px;overflow:visible}
.insp-x:hover{background:var(--p2);color:#fff}

/* paper with the calculation */
.sheet{position:absolute;left:var(--wl);top:158px;z-index:20;display:none;width:min(600px,calc(100% - var(--wl) - 30px));max-height:calc(100% - 158px - var(--wb));overflow-y:auto;padding:26px 30px 20px;background:#fff;color:#22323a;box-shadow:0 9px 0 rgba(0,0,0,.25)}
.sheet.open{display:block}.sheet:has(#formulaBar:empty){display:none}
.sheet-x{position:sticky;float:right;top:-14px;width:34px;height:34px;margin:-10px -14px 0 0;font-size:17px;color:#22323a;border-radius:9px}
.sheet-x:hover{background:#e6edee}
#formulaBar{max-height:none;overflow:visible}
.formula-card{margin:0;padding:0;background:none;border:0;border-radius:0;animation:none}
.formula-card h4{margin-bottom:12px;font:400 20px/1.2 var(--font-display);color:#22323a}
.formula-card li{margin-bottom:10px;font-size:15px}
.formula-card .fm{padding:2px 9px;font:500 15px/1.4 var(--font-ui);color:#22323a;background:#e6edee;border-radius:7px}
.sheet .th-formula{background:#eef3f3;border:0;color:#22323a}

body.focus-mode{--wl:24px;--wb:40px}
body.focus-mode #page-builder :is(.quest,.bag){display:none}
body.focus-mode .dock{left:auto}

.toast{bottom:auto;top:112px;z-index:999;white-space:normal;text-align:center;max-width:min(560px,calc(100vw - 32px));width:max-content;padding:12px 26px;font:400 19px/1.25 var(--font-display);color:var(--y-ink);background:var(--y);border:4px solid var(--y-line);border-radius:16px;box-shadow:inset 0 3px 0 rgba(255,255,255,.5),0 6px 0 rgba(0,0,0,.25);transform:translateX(-50%) translateY(-24px)}

body:has(#page-builder.active) .toast{left:calc(50% + var(--wl)/2 - var(--wr)/2);top:160px}
body:not(.bd-ph):has(#page-board.active):has(#bdViewport:not(.bf)) .toast{left:calc(50% - 156px);top:calc(var(--hdrH) + 92px);max-width:min(540px,calc(100vw - 640px))}   /* over the empty wall above the board */

/* ================= THE OTHER ROOMS ================= */
body{display:flex;flex-direction:column;min-height:100vh;background-attachment:fixed}
main.container{flex:1 0 auto;width:100%;max-width:1440px;margin:0 auto;padding:26px 24px 64px}
body::after{content:'';flex:none;height:76px;background:linear-gradient(var(--wood-l) 14px,var(--wood) 0)}
body:has(#page-builder.active)::after{display:none}
.header{background:inherit}
.header::after{content:'';position:absolute;left:0;right:0;top:100%;height:9px;background:linear-gradient(var(--wood-l) 4px,var(--wood) 0);box-shadow:0 5px 0 rgba(6,50,48,.2)}
body:has(:is(#page-builder,#page-anatomy3d,#page-board).active) .header{background:none}
body:has(:is(#page-builder,#page-anatomy3d,#page-board).active) .header::after{display:none}
.page-head{margin-bottom:26px}
.page-head h1{display:block;font-size:34px;line-height:1.15;font-weight:400;color:var(--ink-wall)}
.page-head p{max-width:72ch;margin-top:6px;font-size:16.5px;color:var(--ink-wall)}
.lb{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:8px 18px;font:400 16px/1.15 var(--font-display);color:#fff;background:var(--p2);border:3px solid var(--p-line);border-radius:12px;box-shadow:inset 0 2px 0 rgba(255,255,255,.16),0 4px 0 rgba(0,0,0,.28)}
.lb:hover{color:#fff;background:var(--p3);border-color:var(--p-line)}
.lb.primary,.lb.primary:hover{color:var(--y-ink);background:var(--y);border:3px solid var(--y-line);box-shadow:inset 0 3px 0 rgba(255,255,255,.5),0 5px 0 var(--y-line)}
.lb.primary:hover{background:#ffd050}
:is(.lb,.lb.primary):active{transform:translateY(4px);box-shadow:inset 0 2px 0 rgba(255,255,255,.3),0 1px 0 rgba(0,0,0,.4)}

/* tasks: parts on shelves, one task behind each */
.map{display:grid;grid-template-columns:minmax(0,1fr) 350px;gap:44px;align-items:start}
.chap{margin-bottom:30px}
.chap h2{display:flex;align-items:baseline;gap:12px;margin-bottom:12px;font-size:23px;line-height:1.2;color:var(--ink-wall)}
.chap h2 small{font:500 15px var(--font-ui)}
.lane{display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));row-gap:18px}
.lv{position:relative;display:flex;flex-direction:column;align-items:center;text-align:center}
.lv-pic{display:flex;align-items:flex-end;justify-content:center;width:100%;height:92px;padding:0 9px}
.lv-pic img{max-width:100%;max-height:100%;filter:drop-shadow(0 3px 0 rgba(6,50,48,.25));transition:transform .15s}
.lv:hover .lv-pic img{transform:translateY(-5px)}
.lv-shelf{display:flex;justify-content:center;width:100%;height:25px;background:linear-gradient(var(--wood-l) 5px,#c4813f 0);border-bottom:3px solid var(--wood-d);box-shadow:0 5px 0 rgba(6,50,48,.2)}
.lv:first-child .lv-shelf{border-radius:5px 0 0 5px}.lv:last-child .lv-shelf{border-radius:0 5px 5px 0}.lv:only-child .lv-shelf{border-radius:5px}
.lv-shelf b{min-width:30px;margin-top:4px;padding:0 7px;font:400 14px/18px var(--font-display);color:#4a2a08;background:#efd0a4;border-radius:4px}
.lv.done .lv-shelf b{color:#fff;background:#2c7a3f}
.lv.next .lv-shelf b{color:var(--y-ink);background:var(--y);box-shadow:0 0 0 2px var(--y-line)}
.lv-n{width:100%;padding:11px 5px 0;font-size:14px;line-height:1.2;font-weight:500;color:var(--ink-wall)}
.lv.cur::before{content:'';position:absolute;left:50%;top:-14px;width:128px;height:118px;transform:translateX(-50%);background:radial-gradient(closest-side,rgba(255,250,205,.85),rgba(255,250,205,0))}
.lv.cur .lv-pic{position:relative}
.lv.cur .lv-n{font-weight:700}
.task-card{position:sticky;top:calc(var(--hdrH) + 26px);display:flex;flex-direction:column;gap:12px;padding:20px 22px 22px}
.task-card>img{align-self:center;height:128px;max-width:100%;object-fit:contain}
.task-card h2{font-size:25px;line-height:1.15;color:var(--y)}
.task-card p{font-size:16px;line-height:1.45;color:#e8f2f2}
.task-card details{font-size:15px;color:#cfe3e4}
.task-card summary{font-weight:600;cursor:pointer}
.task-card details p{margin-top:6px;font-size:15px}
.task-card .big{margin-top:4px}
.task-card .map-sum{font-size:14.5px;color:#a9c6c9;text-align:center}

/* theory: sheets of paper on the wall, each group has its own insulating tape */
.theory-sec{margin-bottom:46px;--tape:#d93a2b}
.theory-sec:nth-child(5n+2){--tape:#1f5fd6}.theory-sec:nth-child(5n+3){--tape:repeating-linear-gradient(115deg,#2f9e44 0 13px,#ffd92e 13px 26px)}.theory-sec:nth-child(5n+4){--tape:#24282c}.theory-sec:nth-child(5n){--tape:#8e5226}
.sec-title{margin-bottom:4px;font:400 25px/1.2 var(--font-display);color:var(--ink-wall)}
.sec-title .ico:empty{display:none}
.sec-sub{margin-bottom:24px;font-size:16px;color:var(--ink-wall)}
.th-grid{grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:34px 26px}
.th-card{padding:30px 24px 22px;background:#fff;border:0;border-radius:0;overflow:visible;box-shadow:0 7px 0 rgba(6,50,48,.25);transition:none}
.th-card:hover{transform:none;box-shadow:0 7px 0 rgba(6,50,48,.25)}
.th-card::before{left:50%;right:auto;top:-13px;width:96px;height:26px;margin-left:-48px;background:var(--tape);transform:rotate(-2deg)}
.th-card:nth-child(even)::before{transform:rotate(2.5deg)}
.th-card h3{margin-bottom:10px;font-size:19px;line-height:1.25;color:#16282e}
.th-card p{font-size:15.5px;line-height:1.5;color:#33474e}.th-card b{color:#16282e}
.th-card .th-formula{margin:12px 0;padding:14px;min-height:84px;background:#e9f1f1;border:0;border-radius:10px;color:#16282e}

/* sizing: the answers on the screens of a tester, the working on paper */
.calc-grid{grid-template-columns:minmax(300px,410px) minmax(0,1fr);gap:28px}
.calc-card{padding:20px 22px 8px;background:var(--p);border:4px solid var(--p-line);border-radius:18px;box-shadow:inset 0 3px 0 rgba(255,255,255,.14),0 6px 0 rgba(0,0,0,.25);color:#fff}
.calc-card h3{margin:0 0 12px;font-size:20px;color:var(--y)}
.calc-card h3:not(:first-child){margin-top:22px}
.calc-card :is(label,.calc-f){display:flex;flex-direction:column;gap:6px;margin-bottom:14px;font-size:14.5px;font-weight:500;color:#cfe3e4}
.calc-card input{padding:9px 14px;font:600 18px var(--font-ui);color:#14202b;background:#fff;border:3px solid var(--p-line);border-radius:11px}
.calc-card input:focus{border-color:var(--y)}
.calc-seg{gap:4px;padding:4px;background:var(--p-dark);border:0;border-radius:13px}
.calc-seg button{min-height:40px;padding:6px 8px;font-size:14.5px;font-weight:500;color:#cfe3e4;border-radius:9px}
.calc-seg button:hover{color:#fff}
.calc-seg button.sel{background:var(--p3);color:#fff}
.calc-presets{gap:7px;margin-bottom:16px}
.calc-chip{padding:7px 12px;font-size:14px;font-weight:500;color:#fff;background:var(--p2);border:2px solid var(--p-line);border-radius:10px}
.calc-chip:hover{color:#fff;background:var(--p3);border-color:var(--p-line)}
.tester{padding:18px 20px 22px;background:#e5ad12;border:4px solid #553b00;border-radius:22px;box-shadow:inset 0 4px 0 rgba(255,255,255,.4),0 7px 0 rgba(0,0,0,.28)}
.calc-results{grid-template-columns:repeat(auto-fit,minmax(176px,1fr));gap:12px;margin:0}
.calc-big{padding:9px 14px 10px;background:#c3cfae;border:3px solid #553b00;border-radius:11px;box-shadow:inset 0 4px 0 rgba(28,38,20,.2)}
.calc-big span{font-size:13.5px;font-weight:500;color:#1c2614}
.calc-big b,.calc-big:is(.accent,.green) b{font:400 28px/1.25 var(--font-display);color:#141d0e;white-space:nowrap}
.calc-big.red{background:#f0a596}.calc-big.red b{color:#4c0d04}
.calc-sheet{position:relative;margin-top:36px;padding:30px 30px 24px;background:#fff;color:#22323a;box-shadow:0 7px 0 rgba(6,50,48,.25)}
.calc-sheet::before{content:'';position:absolute;left:42px;top:-13px;width:96px;height:26px;background:#1f5fd6;transform:rotate(-2deg)}
.calc-sheet h3{margin-bottom:12px;font-size:21px;color:#16282e}
.calc-warn{margin-bottom:16px;padding:12px 16px;font-size:15px;line-height:1.5;color:#4a3200;background:#ffe9ad;border:0;border-radius:10px}
.calc-steps{padding-left:22px;font-size:15.5px;line-height:1.6;color:#22323a}
.calc-steps li{margin-bottom:12px}
.calc-steps .fm{padding:3px 11px;font:500 15.5px/1.5 var(--font-ui);color:#16282e;background:#e9f1f1;border:0;border-radius:8px}

/* quiz: a panel with big keys */
#page-quiz .page-head{max-width:880px;margin-left:auto;margin-right:auto}
.quiz-card{max-width:880px;padding:28px 32px 32px;background:var(--p);border:4px solid var(--p-line);border-radius:18px;box-shadow:inset 0 3px 0 rgba(255,255,255,.14),0 6px 0 rgba(0,0,0,.25);color:#fff}
.quiz-card h3{font-size:24px;color:var(--y)}
.quiz-q{margin:6px 0 20px;font:400 23px/1.3 var(--font-display)}
.qz-label{margin:22px 0 10px;font:400 17px var(--font-display);color:#fff}
.qz-link{font:500 14.5px var(--font-ui);color:var(--y);text-decoration:underline;text-underline-offset:3px}
.qz-muted,.qz-hint,.qz-top{font-size:15px;color:#bcd4d6}
.qz-tag{color:#bcd4d6;font-weight:500}
:is(.qz-topic,.q-opt,.q-ans){color:#fff;background:var(--p2);border:3px solid var(--p-line);border-radius:12px;box-shadow:inset 0 2px 0 rgba(255,255,255,.14),0 4px 0 rgba(0,0,0,.25)}
:is(.qz-topic,.q-opt):hover,.q-ans:hover:not(:disabled){color:#fff;background:var(--p3);border-color:var(--p-line)}
:is(.qz-topic,.q-opt).sel{color:#fff;background:var(--p3);border-color:var(--y)}
.qz-topics{gap:12px 10px}
.qz-foot{position:sticky;bottom:0;z-index:3;margin-top:12px;padding:10px 0 14px;background:var(--p)}.qz-start{margin-top:0}   /* always within reach on a low screen */
.qz-topic{padding:10px 14px;font-size:14.5px;font-weight:500}
.qz-topic small{font:400 13px/20px var(--font-display);color:#dcebec;background:var(--p-dark);border-radius:7px}
.q-opts{gap:10px}.q-opt{padding:11px;font:400 17px var(--font-display)}
.q-answers{gap:14px}
.q-ans{display:flex;gap:14px;align-items:center;min-height:56px;padding:12px 18px;font-size:17px;line-height:1.35}
.q-ans b{flex:none;display:flex;align-items:center;justify-content:center;width:32px;height:32px;font:400 17px var(--font-display);color:#fff;background:var(--p-dark);border-radius:9px}
.q-ans.correct{background:#2c7a3f;border-color:#0f3318;opacity:1}.q-ans.wrong{background:#a5301f;border-color:#480f07}.q-ans.dim{opacity:.55}
.qz-exp{margin:2px 0 20px;padding:14px 18px;font-size:16px;color:#22323a;background:#fff;border:0;border-radius:12px}
.qz-exp.ok,.qz-exp.bad{color:#22323a;background:#fff;border:0}
.qz-exp.ok>b{color:#1e6a33}.qz-exp.bad>b{color:#a5301f}
.prog-bar{height:14px;background:var(--p-dark);border:2px solid var(--p-line);border-radius:8px}
.prog-fill{background:var(--y);box-shadow:inset 0 2px 0 rgba(255,255,255,.45)}
.quiz-score{font:400 76px/1 var(--font-display);color:var(--y)}
.qz-best{color:#fff;background:var(--p-dark);border:0;font-size:13.5px}.qz-best b{font:400 24px var(--font-display);color:var(--y)}
.qz-row{font-size:15px;grid-template-columns:minmax(0,1fr) clamp(70px,14vw,160px) 60px}.qz-bar{height:12px;background:var(--p-dark)}
.qz-w{padding:12px 16px;font-size:15px;color:#fff;background:var(--surface-2);border:0;border-radius:11px}

/* 3D rooms: the model in front of the wall, panels around it, keys on the bench */
.container:has(:is(#page-anatomy3d,#page-board).active){max-width:none;padding:0 24px}
body:has(:is(#page-anatomy3d,#page-board).active){height:100vh;overflow:hidden}
body:has(:is(#page-anatomy3d,#page-board).active)::after{position:fixed;left:0;right:0;bottom:0;height:86px;z-index:-1}
.an-page{height:calc(100vh - var(--hdrH));min-height:0;background:none;border:0;border-radius:0;overflow:visible}
.an-header{padding:0 0 12px;gap:18px;background:none;border:0;backdrop-filter:none}
.an-step{font:500 15px var(--font-ui);letter-spacing:0;text-transform:none;color:var(--ink-wall)}
.an-title{font:400 25px/1.2 var(--font-display);letter-spacing:0;color:var(--ink-wall)}
.an-metric-badge{padding:7px 15px;font-size:14.5px;font-weight:500;color:#fff;background:var(--p);border:3px solid var(--p-line);border-radius:13px;box-shadow:0 4px 0 rgba(0,0,0,.25)}
.an-metric-badge b{color:var(--y)}.an-metric-badge small{font-size:12.5px;color:#a9c6c9}
.an-app-btn{min-height:48px;padding:8px 18px;font:400 18px var(--font-display);color:var(--y-ink);background:var(--y);border:3px solid var(--y-line);border-radius:14px;box-shadow:inset 0 3px 0 rgba(255,255,255,.5),0 5px 0 var(--y-line)}
.an-app-btn b{font-weight:400}
.an-picker-pop{width:min(830px,calc(100vw - 48px));padding:14px;background:var(--p);border:4px solid var(--p-line);border-radius:18px;box-shadow:0 8px 0 rgba(0,0,0,.28);max-height:calc(100vh - var(--hdrH) - 90px);overflow-y:auto}
.an-pick-head{font:400 17px var(--font-display);color:var(--y)}.an-pick-head small{font:400 14px var(--font-ui);color:#bcd4d6}
.an-pick-item{padding:9px 9px 9px 11px;font-size:14px;font-weight:500;color:#fff;background:var(--p2);border:3px solid var(--p-line);border-radius:12px}
.an-pick-item:hover{background:var(--p3);border-color:var(--p-line);color:#fff}
.an-pick-item b{font:400 13px var(--font-display);color:var(--y)}.an-pick-item span{min-width:0}
.an-pick-grid{grid-template-columns:repeat(auto-fill,minmax(250px,1fr))}.an-pick-lab{flex:none;margin:0;padding:1px 7px;font:500 12.5px/1.5 var(--font-ui);color:#ffe9b8;background:#7a5410;border-radius:6px}.an-pick-item.active .an-pick-lab{background:#7a5410}
.an-pick-item.active{color:#fff;background:var(--p3);border-color:var(--y);box-shadow:none}.an-pick-item.active b{color:var(--y)}
.an-body{gap:22px;padding-bottom:20px}
.an-viewport{overflow:visible;z-index:0}
:is(#anatomyCanvas3d,#bdCanvas,#canvas3d){display:block;outline:none;touch-action:none}
:is(.an-side,.an-bottom-bar){position:relative;z-index:30}
.free-place{position:absolute;inset:0;pointer-events:none;visibility:hidden}#bdFree{bottom:54px}#anFree{top:36px;bottom:50px}
.an-side{width:390px;overflow:hidden;background:var(--p);border:4px solid var(--p-line);border-radius:18px;box-shadow:inset 0 3px 0 rgba(255,255,255,.14),0 6px 0 rgba(0,0,0,.25)}
.an-side-head{padding:13px 14px 9px 20px;font:400 19px var(--font-display);color:var(--y);border:0}
.an-side-close{border:0;color:#cfe3e4}.an-side-close:hover{background:var(--p2)}
.an-side-scroll{padding:4px 18px 18px;scrollbar-width:thin}
.an-layers{top:0;left:0;gap:7px}
.an-layer-pill{padding:6px 12px;font-size:14px;font-weight:500;color:#fff;background:var(--p2);border:2px solid var(--p-line);border-radius:10px;backdrop-filter:none}
.an-layer-pill:hover{color:#fff;background:var(--p3);border-color:var(--p-line)}
.an-layer-pill.active{color:#fff;background:var(--p);border-color:var(--p-line);box-shadow:none}
.an-layer-pill.hidden{opacity:1;color:#fff;background:rgba(20,42,48,.42);border-color:transparent;text-decoration:none}
.an-layer-pill.xray{color:#fff;background:var(--p3);border-color:#fff}
.an-detail-strip{flex-direction:column;align-items:stretch;gap:6px}
.an-detail-chip{padding:7px 12px 7px 8px;font-size:15px;font-weight:500;text-align:left;color:#dcebec;background:var(--surface-2);border:3px solid transparent;border-radius:12px}
.an-detail-chip:hover{color:#fff;background:var(--p2);border-color:transparent}
.an-detail-chip.active{color:#fff;background:var(--p3);border-color:var(--y);box-shadow:none}
.an-chip-num,.an-detail-chip.active .an-chip-num{width:24px;height:24px;font:400 14px var(--font-display);color:var(--y-ink);background:var(--y);border-radius:7px}
.an-detail-chip:not(.active) .an-chip-num{color:#cfe3e4;background:var(--p-dark)}
.an-detail-card{margin-top:6px}
.an-card-header{margin-bottom:8px;padding:0;border:0}
.an-card-badge{padding:0;font:500 14px var(--font-ui);letter-spacing:0;text-transform:none;color:#a9c6c9;background:none;border:0}
.an-card-counter{display:none}
.an-detail-title{font:400 20px/1.25 var(--font-display);color:#fff}
.an-sec-item{padding:12px 14px;font-size:15px;line-height:1.45;border:0!important;border-radius:12px}
.an-sec-item strong{font:400 15.5px var(--font-display);letter-spacing:0;text-transform:none}
.an-sec-what{color:#e8f2f2;background:var(--surface-2)}.an-sec-what strong{color:#fff}
.an-sec-danger{color:#ffe2dc;background:#6d2a22}.an-sec-danger strong{color:#fff}
.an-sec-burns{color:#ffe7cd;background:#6a4313}.an-sec-burns strong{color:#fff}
.an-sec-rule{color:#dff5d6;background:#275a37}.an-sec-rule strong{color:#fff}
.an-card-actions{bottom:-18px;margin:12px -18px -18px;padding:12px 18px 16px;background:var(--p);border-top:3px solid var(--p-line)}
:is(.an-btn,.an-step-btn,.an-card-btn,.an-pr-act,.bd-ghost,.an-side-open){min-height:42px;padding:7px 15px;font:400 15px/1.15 var(--font-display);letter-spacing:0;color:#fff;background:var(--p2);border:3px solid var(--p-line);border-radius:12px;box-shadow:inset 0 2px 0 rgba(255,255,255,.16),0 4px 0 rgba(0,0,0,.28);transition:none}
:is(.an-btn,.an-step-btn,.an-card-btn,.an-pr-act,.bd-ghost,.an-side-open):is(:hover,:hover:not(:disabled)){color:#fff;background:var(--p3);border-color:var(--p-line);transform:none;filter:none}
:is(.an-btn,.an-step-btn,.an-card-btn,.an-pr-act,.bd-ghost):active{transform:translateY(3px)}
.an-btn.active{color:#fff;background:var(--p3);border-color:var(--y);box-shadow:none}
:is(.an-btn,.an-card-btn).primary,:is(.an-btn,.an-card-btn).primary:hover,.an-pr-act.green,.an-pr-act.green:hover{color:var(--y-ink);background:var(--y);border:3px solid var(--y-line);box-shadow:inset 0 3px 0 rgba(255,255,255,.5),0 4px 0 var(--y-line)}
:is(.an-btn.danger,.an-card-btn.hazard,.an-pr-act.danger),:is(.an-btn.danger,.an-card-btn.hazard,.an-pr-act.danger):hover{color:#fff;background:#8d2b20;border-color:var(--p-line)}
.an-card-btn.lab,.an-card-btn.lab:hover{color:var(--y-ink);background:var(--y);border:3px solid var(--y-line)}
.an-pr-act.on{color:#fff;border-color:var(--y);box-shadow:none}
.an-bottom-bar{padding:0 0 18px;background:none;border:0}
.an-dot{width:13px;height:13px;border-radius:4px;background:rgba(60,30,6,.45)}.an-dot.active,.an-dot.lab.active{background:var(--y);box-shadow:0 0 0 2px var(--y-line);transform:none}.an-dot.lab{background:#7a4b00}
.drag-hint{padding:9px 18px;font-size:14.5px;color:#fff;background:var(--p);border:3px solid var(--p-line);border-radius:14px;box-shadow:0 4px 0 rgba(0,0,0,.25);backdrop-filter:none}
.an-tip{padding:8px 13px;font-size:15px;color:#fff;background:var(--p);border:3px solid var(--p-line);border-radius:12px}.an-tip span{font-size:13px;color:#cfe3e4}
.an-pr-sec{padding:14px 16px;background:var(--surface-2);border:0;border-radius:14px}
.an-pr-sec-t{font:400 17px var(--font-display);letter-spacing:0;text-transform:none;color:#fff}.an-pr-sec-t small{font:400 13.5px var(--font-ui);color:#bcd4d6}
.an-pr-task{padding:8px 11px;font-size:15px;color:#a9c6c9;background:var(--p);border-radius:11px}
.an-pr-task.cur{color:#fff;background:var(--p2)}.an-pr-task.cur i{color:var(--y)}.an-pr-task.done{color:#dcebec}
.an-pr-done{font:400 16px var(--font-display);color:var(--y)}
.an-pr-q{font-size:15.5px}.an-pr-why{font-size:14.5px}
.an-pr-opt{padding:10px 14px;font-size:15px;font-weight:500;color:#fff;background:var(--p2);border:3px solid var(--p-line);border-radius:12px}
.an-pr-opt:hover{background:var(--p3);border-color:var(--p-line)}
.an-pr-reset{color:#cfe3e4;border:2px solid var(--p-line);border-radius:9px}
.an-pr-status-card{padding:12px 15px;font-size:15px;color:#fff;background:#7a5410;border:0;border-radius:12px;box-shadow:none}
.an-pr-status-card b{font:400 14.5px var(--font-display);letter-spacing:0;color:#fff}.an-pr-status-card div b{color:#fff}
.an-pr-readout{padding:7px 15px 8px;font-family:var(--font-display);color:#141d0e;background:#c3cfae;border:4px solid var(--p-line);border-radius:13px;box-shadow:inset 0 4px 0 rgba(28,38,20,.2),0 4px 0 rgba(0,0,0,.25)}
.an-pr-ro-label{font:500 13px var(--font-ui);letter-spacing:0;text-transform:none;color:#1c2614}.an-pr-ro-val{display:flex;gap:18px;font-weight:400;font-size:21px;color:#141d0e}
.an-pr-probes-lbl{font-size:14px;color:var(--ink-wall)}
.an-pr-pill{padding:6px 13px;font-size:14px;font-weight:500;color:#fff;background:var(--p);border:2px solid var(--p-line);border-radius:10px}
.an-pr-pill.active{color:var(--y-ink);background:var(--y);border-color:var(--y-line)}
.an-pr-callout{padding:9px 13px;font-size:14px;color:#fff;background:var(--p);border:3px solid var(--p-line);border-radius:12px;box-shadow:none}
.an-hazard-modal{background:rgba(11,34,38,.72);backdrop-filter:none}
.an-hazard-box{padding:26px 30px;background:var(--p);border:4px solid var(--p-line);border-radius:18px;box-shadow:inset 0 3px 0 rgba(255,255,255,.14),0 8px 0 rgba(0,0,0,.3)}
.an-hazard-head{font:400 23px var(--font-display);color:var(--y)}.an-hazard-body{font-size:16px;color:#e8f2f2}
.an-hz-box{border:0!important;border-radius:12px}.an-hz-box.red{color:#ffe2dc;background:#6d2a22}.an-hz-box.green{color:#dff5d6;background:#275a37}.an-hz-box b{color:#fff!important}

/* the board */
.bd-page{padding-bottom:6px}
.bd-modes{padding:4px;background:var(--p-dark);border:3px solid var(--p-line);border-radius:14px;box-shadow:0 4px 0 rgba(0,0,0,.25)}
.bd-modes button{min-height:38px;padding:6px 16px;font:400 16px var(--font-display);color:#cfe3e4;border-radius:9px}
.bd-modes button.active{color:#fff;background:var(--p3)}
.bd-task{flex:0 1 470px;min-width:0;font-size:14px;max-width:470px}
.bd-tools{top:0;left:0;gap:8px}
.bd-tools button{height:42px;min-width:44px;font:400 19px var(--font-display);color:#fff;background:var(--p2);border:3px solid var(--p-line);border-radius:12px;box-shadow:inset 0 2px 0 rgba(255,255,255,.16),0 4px 0 rgba(0,0,0,.28);backdrop-filter:none}
.bd-tools button span{font-size:15px}
.bd-tools button{display:inline-flex;align-items:center;justify-content:center;gap:6px}
.bd-tools button:disabled{opacity:1;color:rgba(255,255,255,.35)}
.bd-mini .i{width:18px;height:18px;vertical-align:-4px}
.bd-ptabs{display:none}
.bd-hint{bottom:2px;padding:9px 18px;font-size:14.5px;font-weight:500;color:#fff;background:var(--p);border:3px solid var(--p-line);border-radius:14px;box-shadow:0 4px 0 rgba(0,0,0,.25);backdrop-filter:none}
.bd-steps span{padding:7px 9px;font:400 14px var(--font-display);color:#a9c6c9;background:var(--surface-2);border-radius:10px}
.bd-hint{width:max-content;white-space:normal;text-align:center}.bd-hint kbd{white-space:nowrap}
.bf #bdFree{top:78px}
.bd-steps i{border:0;border-radius:6px;color:#cfe3e4;background:var(--p-dark)}.bd-steps span.done{color:#fff}.bd-steps span.done i{color:var(--y-ink);background:var(--y)}
.bd-sub,.bd-note{font-size:14px;color:#bcd4d6}.bd-note b{color:#fff}
.bd-cat{grid-template-columns:104px 1fr;margin-top:11px}.bd-cat>span{font-size:13.5px;font-weight:500;color:#cfe3e4}
.bd-chips{gap:7px}
.bd-chip{padding:7px 11px;font-size:14px;font-weight:500;color:#fff;background:var(--p2);border:2px solid var(--p-line);border-radius:10px;box-shadow:0 3px 0 rgba(0,0,0,.25)}
.bd-chip:hover{color:#fff;background:var(--p3);border-color:var(--p-line);transform:none}
.bd-chip.used{background:var(--p);border-color:var(--y)}
.bd-chip i{top:-8px;border-radius:6px;color:var(--y-ink);background:var(--y);box-shadow:0 0 0 2px var(--surface-2);font:400 12px/16px var(--font-display)}
.bd-chips.six{padding-top:4px}.bd-chips.six .bd-chip i{top:-10px;right:-7px;min-width:14px;height:14px;padding:0 3px;font-size:10px}   /* narrow keys: the mark must not cover the digits */
.bd-groups{padding:11px 14px;font-size:14px;color:#cfe3e4;background:var(--p);border-radius:11px}.bd-groups b{color:#fff}
.bd-sel{padding:12px 14px;font-size:14.5px;color:#e8f2f2;background:var(--p);border:0;border-radius:12px}
.bd-sel.act{color:#fff;background:#7a5410}
.bd-mini{color:#fff;background:var(--p2);border:2px solid var(--p-line)}
.bd-res li{padding:8px 11px;font-size:14.5px;background:var(--p);border-radius:11px}
.bd-res li.bad,.bd-res li.bad:hover{background:#6d2a22}.bd-res li.bad span{color:#ffe2dc}
.bd-res li i{border-radius:6px}
.bd-dock{gap:10px;padding:12px 16px 16px;background:var(--p);border-top:3px solid var(--p-line)}
.bd-dock .an-pr-act{min-height:50px;font-size:16px}
.bd-page .an-pr-act.on{color:#fff}
.bd-page kbd{color:#fff;background:var(--p-dark);border:0;font-size:13px;padding:1px 7px;border-radius:6px}
/* three phases: the load of each one, what works now, «all cores at once» */
.b3-bars{display:grid;gap:9px;margin:9px 0 12px}
.b3-ph{display:flex;align-items:center;gap:10px;font-size:14px;color:#e8f2f2}
.b3-ph b{flex:none;width:34px;padding:3px 0;border-radius:7px;text-align:center;font:400 13px/1.25 var(--font-display);color:#fff;background:#8b5a2b}
.b3-ph b.p2{background:#15181d}.b3-ph b.p3{color:#15181d;background:#a9b1bd}
.b3-bar{flex:1;min-width:30px;height:14px;border:2px solid var(--p-line);border-radius:8px;background:var(--p-dark);overflow:hidden}
.b3-bar i{display:block;height:100%;background:var(--y);box-shadow:inset 0 2px 0 rgba(255,255,255,.45);transition:width .25s}.b3-bar.over i{background:#ea5a45}
.b3-v{flex:none;width:104px;text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.b3-ph em{flex:none;width:46px;text-align:right;font-style:normal;font-weight:600;color:#b9f0b0;font-variant-numeric:tabular-nums}.b3-ph em.bad{color:#ffb3a6}
.b3-use{margin:8px 0 14px}
.b3-cable{display:flex;align-items:center;gap:13px;width:100%;margin:12px 0 4px;padding:10px 13px;text-align:left;font-size:14px;line-height:1.35;color:#cfe3e4;background:var(--p);border:3px solid var(--p-line);border-radius:12px}
.b3-cable+.bd-sub{margin-top:14px}
.b3-cable:hover{background:var(--p2)}
.b3-cable b{display:block;margin-bottom:2px;font:400 15.5px/1.25 var(--font-display);color:#fff}
.b3-cable i{flex:none;position:relative;width:48px;height:28px;border:3px solid var(--p-line);border-radius:14px;background:var(--p-dark);transition:background .15s}
.b3-cable i::after{content:'';position:absolute;left:3px;top:3px;width:16px;height:16px;border-radius:50%;background:#cfe3e4;transition:left .15s}
.b3-cable.on{border-color:var(--y)}.b3-cable.on i{background:var(--y);border-color:var(--y-line)}.b3-cable.on i::after{left:23px;background:var(--y-ink)}
.bf-say{font-size:15.5px}.bf-case{padding:12px 14px;background:var(--p);border:3px solid transparent;border-radius:12px}.bf-case:hover{border-color:var(--y)}
.bf-case b{font-size:14px;font-weight:500;color:#cfe3e4}.bf-case em{color:var(--y)}.bf-case span{font-size:15px;color:#fff}
.bf .bd-mm{border:4px solid #553b00;border-radius:18px;background:#e5ad12;box-shadow:inset 0 3px 0 rgba(255,255,255,.4),0 5px 0 rgba(0,0,0,.28)}
.bf-lcd{font-family:var(--font-display)}.bf-lcd b{font-weight:400}.bf-lcd small{font-family:var(--font-ui)}
.bf-lines b,.bf-path,.bf-notes{font-size:14px}.bf-sw{font-size:13.5px;color:#cfe3e4;background:var(--p2);border-color:var(--p-line)}

/* the bench in 3D takes the whole window, its keys stay clear of the panels */
#container3D{position:absolute;inset:0;height:100%!important;background:none}
#free3D{position:absolute;left:var(--wl);right:var(--wr);top:200px;bottom:calc(var(--wb) + 6px);pointer-events:none}
.overlay-3d-bar{left:var(--wl);right:24px;top:154px}
.ov-group{padding:4px;gap:3px;background:var(--p-dark);border:3px solid var(--p-line);border-radius:13px;backdrop-filter:none;box-shadow:0 4px 0 rgba(0,0,0,.25)}
.ov-btn{min-height:32px;padding:4px 11px;font:500 14px var(--font-ui);color:#cfe3e4;border-radius:8px;border:0}
.ov-btn:hover{color:#fff;background:rgba(255,255,255,.08)}.ov-btn.active{color:#fff;background:var(--p3);border:0}
.overlay-3d-legend{left:var(--wl);bottom:calc(var(--wb) + 4px);padding:14px 18px;font-size:14.5px;background:var(--p);border:4px solid var(--p-line);border-radius:16px;backdrop-filter:none;box-shadow:0 5px 0 rgba(0,0,0,.25)}
.leg-title{font:400 16px var(--font-display);color:var(--y)}.leg-item{color:#e8f2f2}

/* ================= PARTS AND CABLES ================= */
.part{cursor:grab}.part.dragged{cursor:grabbing}
.part .p-area{fill:transparent}
.pic use{transition:opacity .12s}
.part:hover .pic{filter:brightness(1.07)}
body.del-mode .part:hover .pic{filter:brightness(.8) sepia(1) hue-rotate(-50deg) saturate(3)}
.part.burnt .pic{filter:brightness(.42) saturate(.4)}
.on-part{font-family:var(--font-ui);font-weight:700;pointer-events:none}
.p-shadow{fill:rgba(60,30,6,.38)}
.sh-drop{fill:rgba(6,50,48,.24)}
.sh-top{fill:#e2ab6c}.sh-lip{fill:url(#gWood);stroke:#7d4a1d;stroke-width:1.6}
.plate-t{font:600 13px var(--font-ui);fill:#3c2106;pointer-events:none}.plate-t.sm{font-size:11.5px}
.plate-n{font-weight:700}
.tagp rect{fill:#fff;stroke:#1d3a42;stroke-width:1.6}.tagp .plate-t{fill:#14202b}
.bad .sh-lip,.tagp.bad rect{fill:#d93a2b;stroke:#5f130c}.bad .plate-t{fill:#fff}
.t-tag{font:700 11.5px var(--font-ui);fill:#fff;paint-order:stroke;stroke:#12494a;stroke-width:3.4px;stroke-linejoin:round;pointer-events:none}
.glow{pointer-events:none;animation:glow .25s ease-out}
@keyframes glow{from{opacity:0}}
.needle{transition:transform .45s cubic-bezier(.3,1.5,.5,1)}
.fan.run{animation:spin .55s linear infinite}.fan.run.rev{animation-direction:reverse}
.cable path{fill:none;stroke-linecap:round;stroke-linejoin:round;pointer-events:none}
.cable .cb-s{stroke:rgba(5,45,43,.22);stroke-width:9;transform:translate(2px,6px)}
.cable .cb-e{stroke:var(--e);stroke-width:9.4}
.cable .cb-c{stroke:var(--c);stroke-width:7}
.cable .cb-y{stroke:#ffd92e;stroke-width:7;stroke-dasharray:9 9;stroke-linecap:butt}
.cable .cb-h{stroke:#fff;stroke-opacity:.3;stroke-width:1.6;transform:translate(-.8px,-1.6px)}
.cable .cb-f{stroke:#fff;stroke-width:4;stroke-dasharray:.1 18;animation:flow .6s linear infinite}
.cable .cb-f.rev{animation-direction:reverse}.cable .cb-f.ac{animation:flowac .5s ease-in-out infinite alternate}
@keyframes flow{to{stroke-dashoffset:-18.1}}@keyframes flowac{from{stroke-dashoffset:-5}to{stroke-dashoffset:5}}
.cable .cb-hit,.cable .cb-hit:hover{stroke:transparent;stroke-width:22;pointer-events:stroke;cursor:pointer}
body.del-mode .cable:hover .cb-c{stroke:#ff9a8a}
.thin .cable .cb-s{stroke-width:6;transform:translate(1px,4px)}.thin .cable .cb-e{stroke-width:6.8}.thin .cable :is(.cb-c,.cb-y){stroke-width:4.8}.thin .cable .cb-h{stroke-width:1.1}.thin .cable .cb-f{stroke-width:3}
.stub{fill:none;stroke:#5f6b70;stroke-width:2.6;stroke-linecap:round;pointer-events:none}
.joint{fill:var(--c);pointer-events:none}
g.term{opacity:1;fill:none;stroke:none;cursor:crosshair;transition:none}
.t-hit{fill:transparent}
.t-ring{fill:#173138;stroke:var(--y);stroke-width:2.6}.t-core{fill:var(--y)}
g.term.used{opacity:0}
body.wire-mode g.term.used,g.term.used:hover{opacity:1}
g.term:hover .t-ring,g.term-hl .t-ring{fill:var(--y);r:9.5px}
.ghostpart{opacity:.62;pointer-events:none}rect.ghostpart{fill:#cfe3e4;stroke:#22323a}
#ghostG,.ghostcable{pointer-events:none}.ghostcable{opacity:.9}
.part .selbox{fill:rgba(255,197,46,.1);stroke:var(--y);stroke-width:3;stroke-dasharray:none;opacity:1}
.act{cursor:pointer}.act circle{fill:var(--y);stroke:var(--y-line);stroke-width:3}.act path{fill:none;stroke:var(--y-ink);stroke-width:2.8;stroke-linecap:round;stroke-linejoin:round}
.act:hover circle{fill:#ffd968}

/* circuit diagram on paper */
.paper{fill:#fff}.paper-drop{fill:rgba(5,45,43,.25)}
.tape{fill:#2f9e44}.tape-y{fill:none;stroke:#ffd92e;stroke-width:7}
.sch .term{fill:#fff;stroke:#d9480f;opacity:0}.sch .comp:hover .term,.wire-mode .sch .term{opacity:1}
.sch .selbox{stroke:#d9480f;stroke-width:2;stroke-dasharray:none;opacity:1}
.sch .ghostwire{stroke:#d9480f}
.sch .wire.flow{stroke-dasharray:10 7}

/* ================= SMALLER SCREENS ================= */
.export-dropdown .phone-only,.quest-head .i-chev{display:none}
.an-detail-chip{white-space:normal;line-height:1.25}.an-detail-chip span:last-child{white-space:normal}
@media(max-width:1520px){.header:has(.install-btn:not([hidden])) .sign{display:none}.install-btn{margin-left:auto}}
@media(max-width:1430px){:is(.net-chip,.install-btn) span{display:none}.net-chip,.install-btn{padding:8px 11px}.net-chip{min-height:46px}}
@media(max-width:1340px){
  .sign{display:none}
  .bd-page .an-title-wrap{display:none}
  body:not(.bd-ph):has(#page-board.active):has(#bdViewport:not(.bf)) .toast{left:calc(50% - 120px)}
  .lib-tabs button{padding:7px 9px 6px;font-size:13px}
}
@media(max-width:1180px){
  :root{--wl:316px}
  .header{padding-left:16px;padding-right:16px}
  .tabs{padding:0 6px}.tab-main{padding:8px;font-size:16px}
  :is(.net-chip,.install-btn){min-height:42px;padding:6px 8px}.header:has(.install-btn:not([hidden])):has(.net-chip:not([hidden])){gap:8px}
  .quest{left:16px;top:150px;width:284px}
  .toolbar{right:16px}
  .dock{left:16px;right:16px;gap:16px}
  .go{flex-basis:200px}.go .big{font-size:24px}
  .lib-tabs{gap:2px;overflow-x:auto;overflow-y:hidden;scrollbar-width:none;padding-right:8px}
  .lib-tabs button{padding:7px 4px 6px;font-size:12px;border-width:3px;border-bottom:0}
  .map{grid-template-columns:minmax(0,1fr) 300px;gap:28px}
  .an-side,.bd-page .an-side{width:340px}
  .insp{grid-template-columns:minmax(0,1.15fr) minmax(0,.8fr) minmax(0,1.1fr);gap:12px;padding-right:26px}
  .ib{padding:6px 5px;font-size:13px}
  .bd-steps{gap:4px}.bd-steps span{gap:4px;padding:6px 5px;font-size:12.5px}
  .bd-cat{grid-template-columns:84px 1fr}
}
/* a low window of a laptop */
@media(min-width:821px) and (max-height:770px){
  :root{--wt:124px;--wb:176px}
  .header{padding-top:12px;padding-bottom:10px}
  .profile{height:60px}.ava{width:40px;height:42px}.who b{font-size:18px}
  .tabs{height:50px}
  .toolbar{top:71px}
  .quest{top:84px}
  .dock{bottom:16px}
  .bag{height:118px;padding:9px 12px}
  .tool{font-size:11.5px;gap:0}
  .lib-item{width:88px}
  .go .big{min-height:98px;font-size:25px}.go .off{bottom:calc(100% + 11px)}
  .sheet{top:126px;max-height:calc(100% - 126px - var(--wb))}
  .overlay-3d-bar{top:128px}#free3D{top:176px}
  body:has(#page-builder.active) .toast{top:134px}
  .an-body{padding-bottom:14px}.an-bottom-bar{padding-bottom:11px}
  .task-card{gap:9px;padding:14px 20px 18px}.task-card>img{height:88px}
  body:has(:is(#page-anatomy3d,#page-board).active)::after{height:72px}
}
@media(min-width:821px) and (max-width:1180px) and (max-height:770px){.quest{top:128px}}
@media(min-width:821px) and (max-width:1000px){
  .header{gap:10px;padding-left:10px;padding-right:10px}
  .profile{gap:9px;padding:0 14px 0 9px}.ava{width:34px;height:36px}.who b{font-size:16px}
  .tab-main{padding:8px 6px;font-size:14.5px}
  .bd-page .bd-task,.an-metric-badge{display:none}
  .an-layers{right:0;max-width:none;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}.an-layer-pill{flex:none;white-space:nowrap}
}
/* a phone on its side: the workshop keeps its height and the page scrolls */
@media(min-width:821px) and (max-height:520px){
  main.container:has(#page-builder.active){max-width:none;padding:0}
  #page-builder.active{position:relative;height:540px;margin-top:calc(-1*var(--hdrH))}
  body:has(#page-builder.active) .header{position:relative}
  body:has(:is(#page-builder,#page-anatomy3d,#page-board).active){height:auto;overflow:auto}
  .an-page{height:540px}
}

@media(max-width:820px){
  :root{--wl:8px;--wr:8px;--wt:232px;--wb:214px}
  .export-dropdown .phone-only{display:flex}
  .header{top:-58px;flex-wrap:wrap;gap:8px;padding:8px 8px 6px}
  body:has(#page-builder.active) .header{top:0}
  .profile{height:44px;gap:9px;padding:0 14px 0 9px;border-width:3px;border-radius:13px}
  .ava{width:28px;height:30px}.who b{font-size:15px}.xp{height:8px;margin-top:3px}
  :is(.net-chip,.install-btn){min-height:44px;margin:0}.install-btn{margin-left:auto}.sign[hidden]~.net-chip{margin:0}
  .net-chip{flex:0 1 auto;min-width:0;font-size:13px}@media(min-width:390px){.header:has(.install-btn[hidden]) .net-chip span{display:inline}}
  .tabs{order:2;width:100%;height:42px;padding:0 3px;gap:0;overflow-x:auto;scrollbar-width:none;border-width:3px;border-radius:13px}
  .tab-main{flex:none;padding:6px 9px;font-size:15px}

  .qz-start{width:100%}.q-opts{grid-template-columns:repeat(3,minmax(0,1fr))}.q-opt{padding-left:6px;padding-right:6px}

  /* workshop */
  .toolbar{left:8px;right:8px;top:112px;gap:6px}
  .view-btn{min-height:32px;padding:4px 10px;font-size:14px}
  .toolbar .tb{min-height:42px;padding:6px 9px;font-size:14px}
  .toolbar .export-wrap{position:static}
  .tb-clear,.tb-focus:not(.active){display:none}
  .export-dropdown{left:0;right:0;top:46px;max-height:62vh}
  .quest{left:8px;right:8px;top:162px;width:auto;max-height:calc(100% - 162px - var(--wb));border-width:3px;border-radius:14px;z-index:15}
  .quest-head{align-items:center;padding:7px 12px 0 14px;cursor:pointer}
  .quest-head h2{flex:1;font-size:17px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .quest-head .i-chev{display:block;width:18px;height:18px;color:#cfe3e4}.quest.open .quest-head .i-chev{transform:rotate(180deg)}
  .quest-body{padding:1px 12px 8px 14px}
  .steps{font-size:14.5px}
  .quest:not(.open) :is(.steps li:not(.cur),.quest-keys,.msg:not(:first-child)){display:none}
  .quest:not(.open) .statusbar:not(:empty){margin-top:2px}
  .quest:not(.open) .msg{padding:0;background:none;font-size:13.5px;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
  .quest:not(.open) .msg.error{color:#ffc1b6}.quest:not(.open) .msg.success{color:#b9f0b0}.quest:not(.open) .msg.warn{color:#ffd98a}
  .quest:not(.open):has(.cur) .msg:not(.error){display:none}
  .quest.done{box-shadow:0 0 0 3px var(--y),0 6px 0 rgba(0,0,0,.25)}

  .dock{left:8px;right:8px;bottom:8px;display:grid;grid-template-columns:auto minmax(0,1fr);gap:8px}
  .bag{display:contents}
  .tools{grid-area:2/1;grid-template-columns:repeat(4,44px);gap:5px}
  .tool{height:54px;font-size:0;gap:0;background:var(--p);box-shadow:0 4px 0 rgba(0,0,0,.25)}.tool .i{width:22px;height:22px}
  .go{grid-area:2/2}.go .big{min-height:54px;padding:6px;font-size:20px;border-width:3px;border-radius:14px;box-shadow:inset 0 3px 0 rgba(255,255,255,.5),0 4px 0 var(--y-line)}
  .go .big.stop{box-shadow:inset 0 3px 0 rgba(255,255,255,.3),0 4px 0 #5f130c}
  .go .off{right:0;bottom:calc(100% + 154px)}
  :is(.lib,body.has-sel .lib){grid-area:1/1/2/3;min-width:0;padding:6px;background:var(--p);border:3px solid var(--p-line);border-radius:14px;box-shadow:0 5px 0 rgba(0,0,0,.25)}
  .lib-tabs{position:static;gap:3px;margin-bottom:6px;padding:0}
  .lib-tabs button,.lib-tabs button[aria-selected="true"]{flex:none;margin:0;padding:5px 9px;font-size:13px;border:0;border-radius:8px;background:none}
  .lib-tabs button[aria-selected="true"]{background:var(--p3)}
  .lib-tabs button.want::after{right:0;top:0;width:10px;height:10px;border-width:2px}
  .lib-row{gap:16px;height:80px}.lib-grid{gap:6px}.lib-grid+.lib-grid::before{left:-10px;width:3px}
  .lib-item{width:78px;border-width:2px;border-radius:11px}.lib-item span{font-size:11px}
  .inspector{grid-area:1/1/2/3;max-height:44vh;overflow-y:auto;padding:11px 13px;background:var(--p);border:3px solid var(--p-line);border-radius:14px;box-shadow:0 5px 0 rgba(0,0,0,.25);z-index:2}
  body.has-sel .lib{display:none}
  .insp{display:flex;flex-direction:column;gap:9px;height:auto;padding:0}
  .insp>*{overflow:visible}
  .insp-who{display:contents}.insp h3{margin:0;padding-right:34px}.insp-info{order:3}
  .insp label{display:flex;align-items:center;justify-content:space-between;gap:12px}.insp input[type=number]{width:130px;margin:0;padding:4px 10px}
  .ib{padding:9px;font-size:14px}
  .insp-x{right:-4px;top:-3px}

  .sheet{left:8px;right:8px;top:162px;width:auto;max-height:calc(100% - 162px - 76px);padding:20px 18px 14px}
  .overlay-3d-bar{left:8px;right:8px;top:var(--wt);flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;gap:6px;justify-content:flex-start}
  .ov-group{flex:none}
  #free3D{left:0;right:0;top:calc(var(--wt) + 52px)}
  .overlay-3d-legend{left:8px;right:8px}
  body.focus-mode{--wl:8px;--wt:166px;--wb:80px}
  .toast,body:has(#page-builder.active) .toast{left:50%;top:166px;padding:10px 18px;font-size:16px}

  /* the other rooms */
  main.container{padding:22px 14px 40px}
  body::after{height:46px}
  .page-head{margin-bottom:20px}.page-head h1{font-size:27px}.page-head p{font-size:15.5px}
  .map{display:block}
  .chap h2{font-size:20px}
  .lane{grid-template-columns:repeat(3,minmax(0,1fr))}
  .lv-n{font-size:13px}
  .task-card{position:sticky;bottom:10px;top:auto;display:grid;grid-template-columns:74px minmax(0,1fr);gap:4px 14px;padding:12px 14px 14px;z-index:20}
  .task-card>img{grid-row:1/3;height:74px;place-self:center}
  .task-card h2{font-size:19px;align-self:end}
  .task-card>p:not(.map-sum){font-size:13.5px;line-height:1.35;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
  .task-card .big{grid-column:1/-1;min-height:50px;font-size:19px}
  .task-card :is(details,.map-sum,.key){display:none}
  .sec-title{font-size:21px}.sec-sub{font-size:15px}
  .th-grid{grid-template-columns:minmax(0,1fr);gap:30px}.th-card{padding:28px 18px 18px}
  .calc-grid{grid-template-columns:minmax(0,1fr)}
  .calc-card{padding:16px 16px 4px}.tester{padding:14px 14px 18px}.calc-results{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}.calc-big b,.calc-big:is(.accent,.green) b{font-size:22px}
  .calc-sheet{padding:26px 18px 16px}
  .quiz-card{padding:18px 16px 22px}.quiz-q{font-size:19px}.quiz-score{font-size:58px}
  .q-ans{padding:10px 12px;font-size:15.5px;gap:11px}

  /* 3D rooms: the model, its keys, then the description */
  .container:has(:is(#page-anatomy3d,#page-board).active){padding:12px 10px 30px}
  body:has(:is(#page-anatomy3d,#page-board).active){height:auto;overflow:auto}
  body:has(:is(#page-anatomy3d,#page-board).active)::after{position:static;height:46px}
  .an-page{height:auto;gap:12px}
  .an-header{order:0;flex-wrap:wrap;gap:8px 12px;padding:0}
  .an-title-wrap{flex:1 1 200px}.an-title{font-size:19px;white-space:normal}.an-step{font-size:13.5px}
  .an-app-btn{min-height:42px;font-size:16px}
  .an-picker-pop{position:fixed;left:8px;right:8px;top:112px;width:auto;max-width:none;max-height:calc(100vh - 130px)}
  .an-metric-badge{display:none}
  .an-body{display:contents}
  .an-viewport{order:1;flex:none;height:min(56vh,460px);min-height:330px;overflow:hidden;border-radius:16px;margin:0 -2px}
  .an-bottom-bar{order:2;padding:0;gap:10px}
  .an-stepper{width:100%;justify-content:space-between}
  .an-flow-toggles{justify-content:flex-start;gap:7px}.an-flow-toggles .an-btn{flex:1 1 auto;justify-content:center;padding:7px 10px;font-size:14px}
  :is(.an-side,.bd-page .an-side){order:3;width:auto;overflow:visible}
  .an-side-close,.an-side-open{display:none!important}
  .an-page.side-collapsed .an-side{display:flex}
  .an-side-scroll{overflow:visible;padding:4px 14px 16px}
  .an-layers{left:0;right:0;top:0;max-width:none;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}.an-layer-pill{flex:none}
  .an-pr-top{left:0;right:0;top:44px;max-width:none;align-items:flex-start;gap:6px}.an-pr-ro-val{font-size:16px;gap:12px}
  .an-pr-callout{display:none!important}
  #anFree{top:44px;bottom:46px}.practice-mode #anFree{top:124px}
  .an-page.practice-mode .an-viewport{height:min(64vh,520px)}
  .an-card-actions{bottom:0;margin:12px -14px -16px;padding:12px 14px}
  .drag-hint{bottom:2px;white-space:nowrap;padding:5px 14px}
}

/* ================= THE BOARD ON A PHONE: one screen, no page scrolling ================= */
body.bd-ph:has(#page-board.active){display:flex;flex-direction:column;height:100vh;height:100dvh;min-height:0;overflow:hidden}
body.bd-ph:has(#page-board.active)::after{display:none}
.bd-ph:has(#page-board.active) .header{position:relative;top:0;flex:none;flex-wrap:nowrap;padding:7px 8px 6px}
.bd-ph:has(#page-board.active) :is(.profile,.install-btn,.sign,.net-chip){display:none}
.bd-ph:has(#page-board.active) .tabs{order:0;flex:1;width:auto;min-width:0;height:42px;padding:0 3px;gap:0;overflow-x:auto;scrollbar-width:none;border-width:3px;border-radius:13px}
.bd-ph:has(#page-board.active) .tab-main{flex:none;padding:6px 9px;font-size:15px}
.bd-ph:has(#page-board.active) .container{flex:1;width:100%;min-height:0;max-width:none;margin:0;padding:0}
.bd-ph #page-board.active{height:100%}
.bd-ph .bd-page{display:flex;flex-direction:column;gap:0;height:100%;min-height:0;padding:0}
.bd-ph .bd-page .an-header{flex:none;order:0;flex-wrap:nowrap;padding:0 8px 6px}
.bd-ph .bd-page :is(.an-title-wrap,.bd-task,.an-side-head,.bd-steps){display:none}
.bd-ph .bd-modes{flex:1;padding:3px;border-radius:12px;box-shadow:none}
.bd-ph .bd-modes button{flex:1 1 auto;min-height:36px;padding:4px 5px;font-size:12.5px;white-space:nowrap}
.bd-ph .bd-page .an-body{display:flex;flex-direction:column;flex:1;min-height:0;gap:0;padding:0}
.bd-ph #bdViewport{order:0;flex:1 1 0;height:auto;min-height:0;margin:0;border-radius:0;overflow:hidden}
.bd-ph .bd-tools{top:4px;left:8px;gap:6px}
.bd-ph .bd-tools button{width:44px;height:44px;min-width:0;padding:0}.bd-ph .bd-tools button span{display:none}
.bd-ph .bf .bd-tools{top:auto;bottom:62px}.bd-ph .bf .bd-tools button:not(:last-child){display:none}
.bd-ph .bd-hint{left:8px;right:8px;bottom:8px;display:flex;align-items:center;justify-content:center;gap:6px;width:auto;max-width:none;min-height:42px;padding:5px 12px;transform:none;font-size:14px;line-height:1.25;border-radius:12px}
.bd-ph .bd-hint.ctx{padding:4px 4px 4px 12px;text-align:left;pointer-events:auto}
.bd-hint.ctx>span{flex:1;min-width:0;font-size:13.5px;line-height:1.2}.bd-hint.ctx span b{font-weight:600}
.bd-hint.ctx button{display:inline-flex;align-items:center;justify-content:center;flex:none;min-width:40px;height:40px;padding:0 8px;font:400 14px var(--font-display);color:#fff;background:var(--p2);border:2px solid var(--p-line);border-radius:10px}
.bd-hint.ctx button.red{background:#a83526}.bd-hint.ctx .bd-cx{min-width:34px;padding:0;background:none;border:0;color:#cfe3e4}
.bd-ph .bd-page .an-side{order:1;display:flex;flex:none;width:auto;height:45%;border-width:3px 0 0;border-radius:16px 16px 0 0;box-shadow:none;overflow:hidden}
.bd-ph .bf.an-viewport+.an-side{height:42%}
.bd-ph .bd-page .an-side.shut{height:auto}.bd-ph .an-side.shut .an-side-scroll{display:none}
.bd-ph .bd-ptabs{display:flex;flex:none;gap:4px;padding:6px 8px 0}
.bd-ptabs button{display:flex;align-items:center;justify-content:center;gap:6px;flex:1;min-width:0;min-height:40px;padding:4px;font:400 14px/1.1 var(--font-display);color:#a9c6c9;border-radius:10px;white-space:nowrap}
.bd-ptabs button.on{color:var(--y-ink);background:var(--y)}
.bd-ptabs i{min-width:19px;padding:0 5px;border-radius:7px;background:var(--p-dark);color:#fff;font:400 12px/19px var(--font-display);text-align:center}
.bd-ptabs i.bad{background:#c23b2a}.bd-ptabs i.ok{padding:0;background:none;color:inherit}
.bd-ptabs .bd-fold{flex:0 0 42px;color:#cfe3e4}.bd-ptabs .bd-fold .i{width:22px;height:22px}.an-side.shut .bd-fold .i{transform:rotate(180deg)}
.bd-ph #bdSide{flex:1;min-height:0;padding:9px 9px 12px;overflow-y:auto;overscroll-behavior:contain}
.bd-ph #bdSide .an-pr-sec{flex:none;margin-bottom:0;padding:12px}
.bd-ph #bdSide .an-pr-sec+.an-pr-sec{margin-top:10px}
.bd-ph #bdSide[data-tab="0"]>[data-t]:not([data-t="0"]),.bd-ph #bdSide[data-tab="1"]>[data-t]:not([data-t="1"]),.bd-ph #bdSide[data-tab="2"]>[data-t]:not([data-t="2"]){display:none}
.bd-ph #bdSide [data-t="2"]:not(.bd-foot){display:flex;flex-direction:column}
.bd-ph #bdSide[data-tab]:not([data-tab="2"])>[data-t="2"]{display:none}
.bd-ph #bdSide [data-t="2"]>*{order:2}.bd-ph #bdSide [data-t="2"]>.an-pr-sec-t{order:0}.bd-ph #bdSide [data-t="2"]>.bd-log{order:1;margin:0 0 10px}
.bd-ph .bd-dock{position:static;gap:9px;padding:8px 9px 12px}
.bd-ph .bd-dock :is(.an-pr-act,.bd-ghost){min-height:46px;padding:6px 8px;font-size:15px;line-height:1.15}
.bd-ph .bd-cat{grid-template-columns:minmax(0,1fr);gap:7px;margin-top:12px}.bd-ph .bd-cat>span{line-height:1.25}
.bd-ph :not(.bf)+.an-side [data-t="0"]>.an-pr-sec-t{display:none}   /* the tab above says the same */
.bd-ph .bd-chips.six{display:grid;grid-template-columns:repeat(6,minmax(0,1fr))}
.bd-ph .bd-chip{min-height:40px;padding:8px 12px}.bd-ph .bd-chips.six .bd-chip{padding:8px 0}
.bd-ph .bf-lines>div{display:flex;flex-wrap:wrap;gap:6px}.bd-ph .bf-lines b{flex:1 0 100%}.bd-ph .bf-sw{flex:1 1 auto;min-height:40px;text-align:left}.bd-ph .bf-lines>div>span{gap:6px}
.bd-ph:has(#page-board.active) .toast{top:112px;width:max-content;max-width:calc(100vw - 24px);pointer-events:none}
.bd-ph .bf .bd-mm{grid-template-columns:112px 1fr 1fr;gap:5px;left:8px;right:8px;top:4px;max-width:none;padding:6px;border-width:3px;border-radius:14px}
.bd-ph .bf-lcd{padding:3px 8px}.bd-ph .bf-lcd b{font-size:20px}.bd-ph .bf-lcd span{font-size:13px;min-width:24px}.bd-ph .bf-lcd small{font-size:10px;min-height:13px;line-height:1.2}
.bd-ph .bf-pr{height:42px;padding:3px 6px;font-size:11px;overflow:hidden}.bd-ph .bf-rng button{height:36px;padding:0 4px;font-size:12px}
@media(max-width:400px){.bd-ph .bd-modes button{padding:4px 3px;font-size:11.5px}}
@media(max-width:345px){.bd-ph .bd-modes button{padding:4px 1px;font-size:10px}.bd-ptabs button{font-size:12.5px}.bd-ptabs .bd-fold{flex-basis:32px}
  .bd-ph .bf .bd-mm{grid-template-columns:94px minmax(0,1fr) minmax(0,1fr)}.bd-ph .bf-rng button{padding:0 2px;font-size:10.5px}.bd-ph .bf-pr{padding:3px 4px;font-size:10px}}
/* the same, a phone on its side: the panel goes to the right */
@media(orientation:landscape) and (max-height:520px){
  .bd-ph:has(#page-board.active) .header{width:50%;padding-right:4px}   /* sections and versions of the board share one line */
  .bd-ph:has(#page-board.active) .tab-main{padding:6px 8px;font-size:14px}
  .bd-ph .bd-page .an-header{position:fixed;top:7px;right:0;width:50%;padding:0 8px 0 4px}
  .bd-ph .bd-modes{height:42px;min-width:0;padding:0 3px;align-items:center;overflow-x:auto;scrollbar-width:none}.bd-ph .bd-modes button{min-height:32px;padding:2px 3px;font:500 clamp(11.5px,1.75vw,14px) var(--font-ui)}
  .bd-ptabs button{flex:1 1 auto;gap:4px;padding:4px 2px;font-size:13px}.bd-ptabs .bd-fold{flex:0 0 30px}
  .bd-ph .bd-page .an-body{flex-direction:row}
  .bd-ph .bd-page .an-side,.bd-ph .bf.an-viewport+.an-side{width:310px;height:auto;border-width:3px 0 0 3px;border-radius:16px 0 0 0}
  .bd-ph .bd-page .an-side.shut{width:158px}
  @media(max-width:640px){
    .bd-ph .bd-page .an-side:not(.shut),.bd-ph .bf.an-viewport+.an-side:not(.shut){width:248px}
    .bd-ph .bd-modes button{padding:2px;font-size:10.3px}.bd-ptabs button{gap:3px;font-size:11.5px}.bd-ptabs i{min-width:16px;padding:0 3px;font-size:10.5px}.bd-ptabs .bd-fold{flex-basis:26px}
    .bd-ph .bf .bd-mm{grid-template-columns:84px minmax(0,1fr) minmax(0,1fr)}.bd-ph .bf-rng button{padding:0 2px;font-size:10.5px}.bd-ph .bf-pr{padding:3px 4px;font-size:10px;gap:4px}
  }
  .bd-ph .an-side.shut .bd-ptabs{flex-wrap:wrap}.bd-ph .an-side.shut .bd-ptabs button{flex:1 1 100%}
  .bd-ph .an-side.shut .bd-dock{flex-direction:column;margin-top:auto}
  .bd-ph:has(#page-board.active) .toast{top:58px}
}

@media(max-width:380px){
  .toolbar{gap:5px}.view-btn{padding:4px 8px;font-size:13px}.toolbar .tb{padding:6px 7px;font-size:13px;gap:2px}
}
@media(prefers-reduced-motion:reduce){*{animation-duration:.01ms!important;animation-iteration-count:1!important;transition:none!important}}
"""
