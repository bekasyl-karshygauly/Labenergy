# -*- coding: utf-8 -*-
"""
Additional builder components for real-life wiring practice:
mains input 230 V (L/N/PE, TN-C-S), RCD (УЗО), thermal overload relay,
socket with PE and "fault to case", rocker switch, WAGO clamp, energy meter,
NC «СТОП» push button, human body (touch test). Also upgrades the contactor
(auxiliary 13–14 contact, coil voltage) and the breaker (rated current).
"""

DEFS2_JS = r"""
/* ================= EXTRA COMPONENTS (real installations) ================= */
CATS.home='🏠 Электроустановка 230 В';
const BOX=(w,h,col)=>`<rect x="2" y="4" width="${w-4}" height="${h-8}" rx="8" fill="#111a2c" stroke="${col||'#1e2a44'}" stroke-width="1.5"/>`;
const PIN=(x,y)=>`<circle cx="${x}" cy="${y}" r="4.5" class="fill-main"/>`;

/* breaker: rated current now matters (overload / instant trip) */
Object.assign(DEFS.breaker,{
  props:{In:16},fields:[['In','Номинальный ток, А',1,125]],
  info:'Автоматический выключатель (QF), характеристика C. Тепловой расцепитель отключает перегрузку (ток > 1,45·Iн), электромагнитный — КЗ (ток > 5·Iн). Двойной клик — взвести.',
  draw(c,s){
    const ok=c.on&&!c.tripped,col=c.tripped?'#ef4444':(ok?'#22c55e':'#94a3b8'),In=+((c.props&&c.props.In)||16);
    return `${BOX(110,64,col)}
    <line class="lead" x1="0" y1="32" x2="30" y2="32" stroke-width="3"/><line class="lead" x1="80" y1="32" x2="110" y2="32" stroke-width="3"/>
    ${PIN(30,32)}${PIN(80,32)}
    ${ok?`<line x1="30" y1="32" x2="80" y2="32" stroke="${col}" stroke-width="3.8" stroke-linecap="round"/>`:`<line x1="30" y1="32" x2="74" y2="11" stroke="${col}" stroke-width="3.8" stroke-linecap="round"/>`}
    <path d="M59 6 L52 17 L58 17 L53 26" stroke="#fbbf24" stroke-width="2.2" fill="none" stroke-linecap="round"/>
    <text x="55" y="58" text-anchor="middle" fill="${col}" font-size="10.5" font-weight="800">${c.tripped?(c.tripWhy==='over'?'ПЕРЕГРУЗКА':'СРАБОТАЛ (КЗ)'):(ok?'ВКЛ C'+In:'ОТКЛ C'+In)}</text>`;
  }
});

/* contactor: + auxiliary contact 13–14 (self-hold) and coil voltage */
Object.assign(DEFS.contactor,{
  terms:[{x:0,y:24},{x:0,y:66},{x:132,y:24},{x:132,y:66},{x:44,y:92},{x:88,y:92}],
  termsDesc:['Катушка A1','Катушка A2','Силовой 1L1 (сеть)','Силовой 2T1 (нагрузка)','Блок-контакт 13 (NO)','Блок-контакт 14 (NO)'],
  props:{U:230},fields:[['U','Напряжение катушки, В',6,400]],
  info:'Магнитный пускатель (KM). Катушка A1–A2 притягивает якорь, когда на ней ≥ 70 % номинального напряжения. Главный контакт 1L1–2T1 коммутирует двигатель, блок-контакт 13–14 (внизу) — для самоподхвата параллельно кнопке ПУСК.',
  draw(c,s){
    const on=s.relays&&s.relays[c.id],col=on?'#fbbf24':'#e2e8f0';
    return `<rect x="2" y="4" width="128" height="80" rx="8" fill="#111a2c" stroke="${on?'#fbbf24':'#1e2a44'}" stroke-width="1.5"/>
    <line class="lead" x1="0" y1="24" x2="30" y2="24" stroke-width="3"/><line class="lead" x1="0" y1="66" x2="30" y2="66" stroke-width="3"/>
    <path d="M30 24 a8 7 0 0 1 0 14 a8 7 0 0 1 0 14 a8 7 0 0 1 0 14" stroke="${col}" stroke-width="2.8" fill="none"/>
    <text x="12" y="18" fill="#60a5fa" font-size="9" font-weight="800">A1</text><text x="12" y="80" fill="#60a5fa" font-size="9" font-weight="800">A2</text>
    <line class="lead" x1="132" y1="24" x2="100" y2="24" stroke-width="3"/><line class="lead" x1="132" y1="66" x2="100" y2="66" stroke-width="3"/>
    ${PIN(100,24)}${PIN(100,66)}
    ${on?`<line x1="100" y1="66" x2="100" y2="24" stroke="#fbbf24" stroke-width="4.5" stroke-linecap="round"/>`:`<line x1="100" y1="66" x2="84" y2="30" stroke="#e2e8f0" stroke-width="4" stroke-linecap="round"/>`}
    <text x="106" y="18" fill="#94a3b8" font-size="8.5" font-weight="700">1L1</text><text x="106" y="80" fill="#94a3b8" font-size="8.5" font-weight="700">2T1</text>
    <line class="lead" x1="44" y1="92" x2="44" y2="76" stroke-width="2.5"/><line class="lead" x1="88" y1="92" x2="88" y2="76" stroke-width="2.5"/>
    ${on?`<line x1="44" y1="76" x2="88" y2="76" stroke="#a855f7" stroke-width="3.2" stroke-linecap="round"/>`:`<line x1="44" y1="76" x2="82" y2="64" stroke="#a855f7" stroke-width="3" stroke-linecap="round"/>`}
    <text x="34" y="74" fill="#c084fc" font-size="8.5" font-weight="800">13</text><text x="92" y="74" fill="#c084fc" font-size="8.5" font-weight="800">14</text>
    <line x1="36" y1="46" x2="96" y2="46" stroke="#475569" stroke-width="1.4" stroke-dasharray="4 4"/>
    <text x="66" y="40" text-anchor="middle" fill="${on?'#fcd34d':'#64748b'}" font-size="13" font-weight="800">KM</text>
    <text x="66" y="58" text-anchor="middle" fill="#64748b" font-size="8.5">${(c.props&&c.props.U)||230} В</text>`;
  }
});

Object.assign(DEFS,{
mains:{
  name:'Ввод сети ~230 В',code:'XP',cat:'home',w:110,h:92,terms:[{x:110,y:20},{x:110,y:46},{x:110,y:72}],
  termsDesc:['L — фаза (коричневый)','N — рабочий ноль (синий)','PE — защитный проводник (жёлто-зелёный)'],
  info:'Ввод от сети 230 В, 50 Гц, система TN-C-S: N и PE соединены только на вводе (у трансформатора), дальше идут отдельно. Ток, ушедший в PE или в землю, возвращается мимо провода N — это и ловит УЗО.',
  draw(c,s){return `${BOX(110,92,'#a16207')}
    <path d="M14 46 q8 -16 16 0 t16 0" stroke="#fbbf24" stroke-width="2.6" fill="none"/>
    <text x="30" y="24" text-anchor="middle" fill="#fde68a" font-size="11" font-weight="800">СЕТЬ</text>
    <text x="30" y="72" text-anchor="middle" fill="#94a3b8" font-size="10" font-weight="700">~230 В</text>
    <line x1="64" y1="20" x2="110" y2="20" stroke="#a16207" stroke-width="3.2"/><text x="68" y="16" fill="#d6a15c" font-size="10" font-weight="800">L</text>
    <line x1="64" y1="46" x2="110" y2="46" stroke="#3b82f6" stroke-width="3.2"/><text x="68" y="42" fill="#60a5fa" font-size="10" font-weight="800">N</text>
    <line x1="64" y1="72" x2="110" y2="72" stroke="#22c55e" stroke-width="3.2" stroke-dasharray="6 4"/><line x1="70" y1="72" x2="110" y2="72" stroke="#facc15" stroke-width="3.2" stroke-dasharray="4 6" stroke-dashoffset="-6"/>
    <text x="68" y="68" fill="#4ade80" font-size="10" font-weight="800">PE</text>
    <line x1="60" y1="46" x2="60" y2="72" stroke="#64748b" stroke-width="1.5" stroke-dasharray="2 3"/>`;}
},
rcd:{
  name:'УЗО 30 мА',code:'QD',cat:'home',w:132,h:92,terms:[{x:0,y:24},{x:0,y:66},{x:132,y:24},{x:132,y:66}],
  termsDesc:['L вход (сеть)','N вход (сеть)','L выход (нагрузка)','N выход (нагрузка)'],
  props:{Idn:30},fields:[['Idn','Ток утечки срабатывания IΔn, мА',10,300]],
  info:'УЗО (QD) сравнивает ток в фазе и в нуле. Если часть тока ушла «на сторону» — через человека или пробой на корпус в PE — разница больше IΔn и УЗО отключает обе линии за 0,03 с. От КЗ и перегрузки УЗО НЕ защищает — ставится в паре с автоматом. Двойной клик — взвести.',
  draw(c,s){
    const ok=c.on&&!c.tripped,col=c.tripped?'#ef4444':(ok?'#22c55e':'#94a3b8');
    const pole=(y)=>ok?`<line x1="88" y1="${y}" x2="108" y2="${y}" stroke="${col}" stroke-width="3.5" stroke-linecap="round"/>`:`<line x1="88" y1="${y}" x2="104" y2="${y-14}" stroke="${col}" stroke-width="3.5" stroke-linecap="round"/>`;
    return `${BOX(132,92,col)}
    <line class="lead" x1="0" y1="24" x2="88" y2="24" stroke-width="3"/><line class="lead" x1="0" y1="66" x2="88" y2="66" stroke-width="3"/>
    <line class="lead" x1="108" y1="24" x2="132" y2="24" stroke-width="3"/><line class="lead" x1="108" y1="66" x2="132" y2="66" stroke-width="3"/>
    ${PIN(88,24)}${PIN(88,66)}${PIN(108,24)}${PIN(108,66)}${pole(24)}${pole(66)}
    <ellipse cx="44" cy="45" rx="13" ry="30" fill="none" stroke="#a78bfa" stroke-width="2.6"/>
    <text x="10" y="20" fill="#d6a15c" font-size="9" font-weight="800">L</text><text x="10" y="80" fill="#60a5fa" font-size="9" font-weight="800">N</text>
    <rect x="62" y="38" width="16" height="14" rx="3" fill="#475569"/><text x="70" y="49" text-anchor="middle" fill="#fff" font-size="10" font-weight="800">T</text>
    <text x="66" y="88" text-anchor="middle" fill="${col}" font-size="9.5" font-weight="800">${c.tripped?'СРАБОТАЛО — УТЕЧКА':('IΔn '+((c.props&&c.props.Idn)||30)+' мА')}</text>`;
  }
},
thermal:{
  name:'Тепловое реле',code:'KK',cat:'control',w:132,h:92,terms:[{x:0,y:24},{x:132,y:24},{x:0,y:70},{x:132,y:70}],
  termsDesc:['Силовой вход (от пускателя 2T1)','Силовой выход (к двигателю)','Контакт 95 (NC)','Контакт 96 (NC)'],
  props:{Iset:4},fields:[['Iset','Уставка тока, А',0.1,100]],
  info:'Тепловое реле (KK) стоит после пускателя. Биметаллы греются током двигателя; при перегрузке (ток > 1,2 × уставки) размыкается контакт 95–96, включённый последовательно в цепь катушки пускателя — двигатель останавливается. Двойной клик — сброс (кнопка Reset).',
  draw(c,s){
    const t=c.tripped,col=t?'#ef4444':'#94a3b8';
    return `${BOX(132,92,t?'#ef4444':'#1e2a44')}
    <line class="lead" x1="0" y1="24" x2="44" y2="24" stroke-width="3"/><line class="lead" x1="88" y1="24" x2="132" y2="24" stroke-width="3"/>
    <rect x="44" y="14" width="44" height="20" rx="3" fill="none" stroke="#fb923c" stroke-width="2.4"/>
    <path d="M48 24 l5 -6 l6 12 l6 -12 l6 12 l6 -12 l4 6" stroke="#fb923c" stroke-width="2" fill="none"/>
    <line class="lead" x1="0" y1="70" x2="44" y2="70" stroke-width="3"/><line class="lead" x1="88" y1="70" x2="132" y2="70" stroke-width="3"/>
    ${PIN(44,70)}${PIN(88,70)}
    ${t?`<line x1="44" y1="70" x2="82" y2="56" stroke="#ef4444" stroke-width="3.4" stroke-linecap="round"/>`:`<line x1="44" y1="70" x2="88" y2="70" stroke="#22c55e" stroke-width="3.4" stroke-linecap="round"/><line x1="88" y1="70" x2="88" y2="62" stroke="#22c55e" stroke-width="2.4"/>`}
    <text x="30" y="64" fill="#94a3b8" font-size="8.5" font-weight="800">95</text><text x="94" y="64" fill="#94a3b8" font-size="8.5" font-weight="800">96</text>
    <text x="66" y="50" text-anchor="middle" fill="${col}" font-size="10" font-weight="800">${t?'СРАБОТАЛО':'KK · '+((c.props&&c.props.Iset)||4)+' А'}</text>`;
  }
},
socket:{
  name:'Розетка с заземлением',code:'XS',cat:'home',w:110,h:92,terms:[{x:0,y:20},{x:0,y:46},{x:0,y:72}],
  termsDesc:['L — фаза','N — ноль','PE — заземляющий контакт'],
  props:{R:529},fields:[['R','Нагрузка: прибор в розетке, Ом (529 Ом ≈ 100 Вт)',1,100000]],
  info:'Розетка (XS) с прибором. Заземляющие «усики» соединяют металлический корпус прибора с PE. В инспекторе можно устроить «пробой на корпус»: если PE подключён — сработает защита; если нет — корпус окажется под 230 В.',
  draw(c,s){
    const f=c.props&&c.props.fault;
    return `${BOX(110,92,f?'#ef4444':'#1e2a44')}
    <line x1="0" y1="20" x2="26" y2="20" stroke="#a16207" stroke-width="3"/><line x1="0" y1="46" x2="26" y2="46" stroke="#3b82f6" stroke-width="3"/>
    <line x1="0" y1="72" x2="26" y2="72" stroke="#22c55e" stroke-width="3"/>
    <text x="12" y="16" fill="#d6a15c" font-size="8.5" font-weight="800">L</text><text x="12" y="42" fill="#60a5fa" font-size="8.5" font-weight="800">N</text><text x="9" y="68" fill="#4ade80" font-size="8.5" font-weight="800">PE</text>
    <circle cx="68" cy="44" r="27" fill="#e5e7eb" stroke="#94a3b8" stroke-width="2"/>
    <circle cx="58" cy="44" r="4" fill="#111827"/><circle cx="78" cy="44" r="4" fill="#111827"/>
    <rect x="64" y="16" width="8" height="6" rx="1.5" fill="#9ca3af"/><rect x="64" y="66" width="8" height="6" rx="1.5" fill="#9ca3af"/>
    ${f?`<path d="M92 10 L84 26 L92 26 L86 40" stroke="#ef4444" stroke-width="3" fill="none" stroke-linecap="round"/><text x="68" y="88" text-anchor="middle" fill="#ef4444" font-size="9.5" font-weight="800">ПРОБОЙ НА КОРПУС</text>`
       :`<text x="68" y="88" text-anchor="middle" fill="#64748b" font-size="9">${Math.round(230*230/((c.props&&c.props.R)||529))} Вт</text>`}`;
  }
},
wallswitch:{
  name:'Выключатель клавишный',code:'SA',cat:'home',w:110,h:64,terms:[T0,T1],
  termsDesc:['Вход (фаза L от автомата)','Выход (к лампе)'],
  info:'Бытовой клавишный выключатель (SA). ВАЖНО: он должен разрывать ФАЗУ L, а не ноль — иначе патрон лампы остаётся под напряжением даже при выключенном свете. Двойной клик — переключить.',
  draw(c,s){return `${BOX(110,64,c.on?'#22d3ee':'#1e2a44')}
    <line class="lead" x1="0" y1="32" x2="30" y2="32" stroke-width="3"/><line class="lead" x1="80" y1="32" x2="110" y2="32" stroke-width="3"/>
    ${PIN(30,32)}${PIN(80,32)}
    ${c.on?`<line x1="30" y1="32" x2="80" y2="32" class="stroke-accent" stroke-width="3.8"/>`:`<line x1="30" y1="32" x2="74" y2="14" class="stroke-main" stroke-width="3.8" stroke-linecap="round"/>`}
    <rect x="44" y="40" width="22" height="16" rx="4" fill="#e5e7eb" stroke="#94a3b8"/>
    <rect x="46" y="${c.on?42:48}" width="18" height="6" rx="2" fill="${c.on?'#22d3ee':'#64748b'}"/>
    <text x="96" y="58" text-anchor="middle" fill="${c.on?'#22d3ee':'#64748b'}" font-size="9" font-weight="800">${c.on?'ВКЛ':'ОТКЛ'}</text>`;}
},
wago:{
  name:'Клемма WAGO (3 провода)',code:'XT',cat:'home',w:84,h:64,terms:[{x:0,y:32},{x:84,y:32},{x:42,y:64}],
  termsDesc:['Провод 1','Провод 2','Провод 3'],
  info:'Пружинная клемма WAGO (XT) — соединяет несколько проводов в одну точку без скрутки. Зачистить провод на длину по метке на корпусе (≈11 мм) и вставить до упора; рычажок закрыть.',
  draw(c,s){return `${BOX(84,64)}
    <rect x="16" y="16" width="52" height="30" rx="5" fill="rgba(226,232,240,.12)" stroke="#94a3b8" stroke-width="1.6"/>
    ${[24,42,60].map(x=>`<rect x="${x-6}" y="10" width="12" height="16" rx="3" fill="#f97316"/>`).join('')}
    <line class="lead" x1="0" y1="32" x2="16" y2="32" stroke-width="3"/><line class="lead" x1="68" y1="32" x2="84" y2="32" stroke-width="3"/>
    <line class="lead" x1="42" y1="46" x2="42" y2="64" stroke-width="3"/>
    <line x1="16" y1="32" x2="68" y2="32" stroke="#cbd5e1" stroke-width="2" stroke-dasharray="3 3"/>`;}
},
meter:{
  name:'Электросчётчик',code:'PI',cat:'home',w:110,h:64,terms:[T0,T1],
  termsDesc:['Вход (от ввода)','Выход (к щитку)'],
  info:'Счётчик электроэнергии (PI) включается последовательно сразу после ввода, до автоматов квартиры. Показывает потребляемую мощность P = U·I.',
  draw(c,s){const p=s.readP&&s.readP[c.id];return `${BOX(110,64,p?'#22d3ee':'#1e2a44')}
    <line class="lead" x1="0" y1="32" x2="16" y2="32" stroke-width="3"/><line class="lead" x1="94" y1="32" x2="110" y2="32" stroke-width="3"/>
    <rect x="16" y="10" width="78" height="36" rx="5" fill="#0b1220" stroke="#475569"/>
    <rect x="22" y="16" width="66" height="16" rx="2" fill="#a3b18a"/>
    <text x="85" y="28" text-anchor="end" fill="#1f2a16" font-size="11" font-family="monospace" font-weight="800">${p?p+' Вт':'0 Вт'}</text>
    <circle cx="30" cy="39" r="3" fill="${p?'#ef4444':'#334155'}"/><text x="56" y="42" fill="#64748b" font-size="8">кВт·ч</text>
    <text x="55" y="58" text-anchor="middle" fill="#94a3b8" font-size="9" font-weight="700">PI</text>`;}
},
button_nc:{
  name:'Кнопка СТОП (NC)',code:'SB',cat:'control',w:110,h:64,terms:[T0,T1],
  termsDesc:['Контакт 1 (NC)','Контакт 2 (NC)'],
  info:'Кнопка «СТОП» (SB) с нормально ЗАМКНУТЫМ контактом NC 1–2: цепь замкнута, пока кнопку НЕ нажимают. Клик при включённом питании — короткое нажатие.',
  draw(c,s){return `${BOX(110,64)}
    <line class="lead" x1="0" y1="36" x2="30" y2="36" stroke-width="3"/><line class="lead" x1="80" y1="36" x2="110" y2="36" stroke-width="3"/>
    ${PIN(30,36)}${PIN(80,36)}
    ${c.on?`<line x1="30" y1="36" x2="74" y2="50" stroke="#ef4444" stroke-width="3.5" stroke-linecap="round"/>`:`<line x1="30" y1="36" x2="84" y2="30" class="stroke-accent" stroke-width="3.5" stroke-linecap="round"/><line x1="80" y1="36" x2="80" y2="28" class="stroke-accent" stroke-width="2.5"/>`}
    <rect x="46" y="${c.on?12:5}" width="18" height="8" rx="3" fill="#ef4444"/>
    <line x1="55" y1="${c.on?20:13}" x2="55" y2="32" stroke="#64748b" stroke-width="2" stroke-dasharray="3 3"/>
    <text x="55" y="60" text-anchor="middle" fill="#fca5a5" font-size="9" font-weight="800">СТОП · NC</text>`;}
},
human:{
  name:'Человек (касание)',code:'H',cat:'home',w:110,h:64,terms:[{x:0,y:20},{x:110,y:54}],
  termsDesc:['Рука (касается провода / корпуса)','Ноги (стоят на земле)'],
  info:'Тело человека ≈ 1 кОм. Подключи «руку» к фазе или к корпусу прибора, а «ноги» — к заземлению: увидишь, какой ток пойдёт через тело и спасёт ли УЗО. 10 мА — уже не отпустить провод, 50–100 мА — остановка сердца.',
  draw(c,s){const i=s.humanI&&s.humanI[c.id],danger=i&&i>0.01;return `${BOX(110,64,danger?'#ef4444':'#1e2a44')}
    <line class="lead" x1="0" y1="20" x2="34" y2="20" stroke-width="3"/><line class="lead" x1="70" y1="54" x2="110" y2="54" stroke-width="3"/>
    <circle cx="55" cy="13" r="6" fill="none" stroke="${danger?'#ef4444':'#e2e8f0'}" stroke-width="2.4"/>
    <path d="M55 19 L55 38 M55 24 L36 20 M55 24 L70 32 M55 38 L46 54 M55 38 L66 54 L70 54" stroke="${danger?'#ef4444':'#e2e8f0'}" stroke-width="2.6" fill="none" stroke-linecap="round"/>
    ${danger?`<path d="M30 8 l-6 9 h6 l-5 8" stroke="#fbbf24" stroke-width="2.2" fill="none"/><text x="86" y="16" text-anchor="middle" fill="#fca5a5" font-size="10" font-weight="800">${Math.round(i*1000)} мА</text>`:'<text x="88" y="16" text-anchor="middle" fill="#64748b" font-size="9">1 кОм</text>'}`;}
}
});

/* LED that burnt out (too much current, e.g. no series resistor) */
(function(){
  const base=DEFS.led.draw;
  DEFS.led.draw=function(c,s){
    if(!c.blown)return base(c,s);
    return `${BOX(110,64,'#7f1d1d')}
    <line class="lead" x1="0" y1="32" x2="42" y2="32" stroke-width="3"/><line class="lead" x1="68" y1="32" x2="110" y2="32" stroke-width="3"/>
    <path d="M42 18 L42 46 L67 32 Z" stroke="#64748b" stroke-width="2.8" fill="#1f2937"/>
    <line x1="68" y1="17" x2="68" y2="47" stroke="#64748b" stroke-width="4"/>
    <path d="M46 12 L62 52 M62 12 L46 52" stroke="#ef4444" stroke-width="2.4"/>
    <text x="55" y="60" text-anchor="middle" fill="#ef4444" font-size="10" font-weight="800">СГОРЕЛ</text>`;
  };
  DEFS.led.info+=' Без токоограничивающего резистора светодиод сгорает. Двойной клик по сгоревшему — заменить.';
})();
"""
