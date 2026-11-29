# -*- coding: utf-8 -*-
"""
High-detail, crisp component definitions (DEFS) for 2D schematic simulator,
conforming to electrical CAD standards, with connection dots and polarity badges.
"""

DEFS_JS = r"""
/* ================= COMPONENT DEFS ================= */
const CATS={
  power:'🔋 Источники',
  load:'💡 Нагрузки',
  control:'🎛 Коммутация и защита',
  measure:'📊 Измерения',
  radio:'📻 Радиоэлементы'
};
const T0={x:0,y:32},T1={x:110,y:32};

const DEFS={
battery:{
  name:'Источник питания',code:'GB',cat:'power',w:110,h:64,terms:[T0,T1],
  termsDesc:['− АНОД (отдача e⁻)','+ КАТОД (приём e⁻)'],
  props:{V:12},fields:[['V','Напряжение, В',1,48]],
  info:'Источник постоянного тока (GB). При разряде: отрицательный полюс — Анод (отдаёт электроны), положительный — Катод (принимает электроны). Ток течёт от «+» к «−».',
  draw(c,s){return `
  <rect x="2" y="4" width="106" height="56" rx="8" fill="#111a2c" stroke="#1e2a44" stroke-width="1.5"/>
  <line class="lead" x1="0" y1="32" x2="44" y2="32" stroke-width="3"/>
  <line class="lead" x1="66" y1="32" x2="110" y2="32" stroke-width="3"/>
  <!-- Short thick negative plate (Anode) -->
  <line x1="44" y1="18" x2="44" y2="46" stroke="#94a3b8" stroke-width="6" stroke-linecap="round"/>
  <!-- Long thin positive plate (Cathode) -->
  <line x1="66" y1="10" x2="66" y2="54" stroke="#ef4444" stroke-width="3.2" stroke-linecap="round"/>
  <text x="24" y="18" fill="#38bdf8" font-size="11" font-weight="800">− АНОД</text>
  <text x="66" y="18" fill="#ef4444" font-size="11" font-weight="800">+ КАТОД</text>
  <rect x="36" y="49" width="38" height="13" rx="4" fill="#0b1220"/>
  <text class="prop-text" x="55" y="59.5" text-anchor="middle" font-size="11" font-weight="700">${c.props.V} В</text>`;}
},

acsource:{
  name:'Генератор ~',code:'G',cat:'power',w:110,h:64,terms:[T0,T1],
  termsDesc:['N (Нейтраль, 0 В)','L (Фаза, ~)'],
  props:{E:12,f:50},fields:[['E','Амплитуда, В',1,100],['f','Частота, Гц',1,1000]],
  info:'Источник переменного тока (G). Синусоидальное напряжение. Действующее значение U = E/√2.',
  draw(c,s){return `
  <rect x="2" y="4" width="106" height="56" rx="8" fill="#111a2c" stroke="#1e2a44" stroke-width="1.5"/>
  <line class="lead" x1="0" y1="32" x2="33" y2="32" stroke-width="3"/>
  <line class="lead" x1="77" y1="32" x2="110" y2="32" stroke-width="3"/>
  <circle cx="55" cy="32" r="22" class="stroke-main" stroke-width="2.8" fill="rgba(129,140,248,.1)"/>
  <path d="M41 32 q7 -15 14 0 q7 15 14 0" stroke="#a5b4fc" stroke-width="2.6" fill="none" stroke-linecap="round"/>
  <text x="14" y="17" fill="#94a3b8" font-size="10.5" font-weight="700">N (Ноль)</text>
  <text x="68" y="17" fill="#fbbf24" font-size="10.5" font-weight="700">L (Фаза)</text>
  <text class="prop-text" x="55" y="61" text-anchor="middle" font-size="10.5">${c.props.E}В · ${c.props.f}Гц</text>`;}
},

ground:{
  name:'Заземление (PE)',code:'PE',cat:'control',w:110,h:64,terms:[{x:55,y:14}],
  termsDesc:['PE (Защитное заземление, 0 В)'],
  props:{Rg:4},fields:[['Rg','Сопротивление заземлителя, Ом',0.5,30]],
  info:'Защитное заземление (PE). Отводит токи утечки и короткого замыкания в грунт (0 В). Вызывает быстрое отключение автомата защиты (QF) при аварии на корпус.',
  draw(c,s){
    const live=s.peFault&&s.peFault.has(c.id);
    return `
    <rect x="8" y="2" width="94" height="60" rx="8" fill="#111a2c" stroke="${live?'#ef4444':'#22c55e'}" stroke-width="${live?'2.5':'1.5'}"/>
    <line class="lead" x1="55" y1="14" x2="55" y2="32" stroke="${live?'#fbbf24':'#22c55e'}" stroke-width="3.5"/>
    <line x1="28" y1="32" x2="82" y2="32" stroke="${live?'#ef4444':'#22c55e'}" stroke-width="4.5" stroke-linecap="round"/>
    <line x1="38" y1="40" x2="72" y2="40" stroke="${live?'#ef4444':'#22c55e'}" stroke-width="3.5" stroke-linecap="round"/>
    <line x1="47" y1="48" x2="63" y2="48" stroke="${live?'#ef4444':'#22c55e'}" stroke-width="2.5" stroke-linecap="round"/>
    <rect x="30" y="51" width="50" height="12" rx="3" fill="#0b1220"/>
    <text x="55" y="60.5" text-anchor="middle" fill="#22c55e" font-size="10.5" font-weight="800">PE (0 В)</text>
    ${live?`<circle cx="55" cy="32" r="20" fill="#ef4444" opacity=".4" filter="url(#blur6)"/>`:''}`;
  }
},

pe_bus:{
  name:'Шина заземления (ГЗШ)',code:'PE_BUS',cat:'control',w:132,h:64,terms:[{x:22,y:18},{x:66,y:18},{x:110,y:18}],
  termsDesc:['PE 1','PE 2','PE 3'],
  props:{},fields:[],
  info:'Главная заземляющая шина (ГЗШ / PE Bus). Объединяет защитные проводники оборудования, контур заземления и металлические корпуса.',
  draw(c,s){return `
  <rect x="2" y="6" width="128" height="52" rx="8" fill="#111a2c" stroke="#1e2a44" stroke-width="1.5"/>
  <rect x="12" y="24" width="108" height="18" rx="4" fill="#b45309" stroke="#fbbf24" stroke-width="2"/>
  <line x1="12" y1="33" x2="120" y2="33" stroke="#22c55e" stroke-width="3.5" stroke-dasharray="8 6"/>
  <circle cx="22" cy="18" r="4.5" fill="#22c55e" stroke="#0b1220" stroke-width="1.5"/>
  <circle cx="66" cy="18" r="4.5" fill="#22c55e" stroke="#0b1220" stroke-width="1.5"/>
  <circle cx="110" cy="18" r="4.5" fill="#22c55e" stroke="#0b1220" stroke-width="1.5"/>
  <line x1="22" y1="18" x2="22" y2="24" stroke="#22c55e" stroke-width="3"/>
  <line x1="66" y1="18" x2="66" y2="24" stroke="#22c55e" stroke-width="3"/>
  <line x1="110" y1="18" x2="110" y2="24" stroke="#22c55e" stroke-width="3"/>
  <text x="66" y="56" text-anchor="middle" fill="#22c55e" font-size="11" font-weight="800">ШИНА PE (ГЗШ)</text>`;}
},

lamp:{
  name:'Лампа',code:'HL',cat:'load',w:110,h:64,terms:[T0,T1],
  termsDesc:['Клемма 1','Клемма 2'],
  props:{R:24},fields:[['R','Сопротивление, Ом',1,2000]],
  info:'Лампа накаливания (HL). Вольфрамовая нить разогревается током до 2500°C и светится.',
  draw(c,s){
    const lit=s.lit&&s.lit.has(c.id),b=(s.bright&&s.bright[c.id])||0;
    return `
    <rect x="2" y="4" width="106" height="56" rx="8" fill="#111a2c" stroke="#1e2a44" stroke-width="1.5"/>
    ${lit?`<circle cx="55" cy="32" r="28" fill="#fbbf24" opacity="${.25+.5*b}" filter="url(#blur6)"/>`:''}
    <line class="lead" x1="0" y1="32" x2="35" y2="32" stroke-width="3"/>
    <line class="lead" x1="75" y1="32" x2="110" y2="32" stroke-width="3"/>
    <circle cx="55" cy="32" r="20" class="stroke-main" stroke-width="2.5" fill="${lit?'#fbbf24':'rgba(148,163,184,.08)'}"/>
    <line x1="41" y1="18" x2="69" y2="46" stroke="${lit?'#78350f':'#e2e8f0'}" stroke-width="2.5" stroke-linecap="round"/>
    <line x1="69" y1="18" x2="41" y2="46" stroke="${lit?'#78350f':'#e2e8f0'}" stroke-width="2.5" stroke-linecap="round"/>
    <text class="prop-text" x="55" y="60" text-anchor="middle">${c.props.R} Ом</text>`;
  }
},

motor:{
  name:'Двигатель',code:'M',cat:'load',w:110,h:64,terms:[T0,T1],
  termsDesc:['Обмотка A1','Обмотка A2'],
  props:{R:8},fields:[['R','Сопротивление обмоток, Ом',1,2000]],
  info:'Электродвигатель (M). Вращается под действием силы Лоренца. Корпус заземляется через провод PE!',
  draw(c,s){
    const run=s.motors&&s.motors.has(c.id);
    return `
    <rect x="2" y="4" width="106" height="56" rx="8" fill="#111a2c" stroke="#1e2a44" stroke-width="1.5"/>
    ${run?`<circle cx="55" cy="32" r="27" fill="#22d3ee" opacity=".22" filter="url(#blur6)"/>`:''}
    <line class="lead" x1="0" y1="32" x2="34" y2="32" stroke-width="3"/>
    <line class="lead" x1="76" y1="32" x2="110" y2="32" stroke-width="3"/>
    <circle cx="55" cy="32" r="21" class="stroke-main" stroke-width="2.8" fill="rgba(148,163,184,.08)" ${run?'stroke="#22d3ee"':''}/>
    <g class="${run?'rotor':''}">
      <line x1="55" y1="14" x2="55" y2="50" stroke="${run?'#22d3ee':'#e2e8f0'}" stroke-width="2.6"/>
      <line x1="37" y1="32" x2="73" y2="32" stroke="${run?'#22d3ee':'#e2e8f0'}" stroke-width="2.6"/>
    </g>
    <circle cx="55" cy="32" r="4.5" fill="${run?'#22d3ee':'#e2e8f0'}"/>
    <text x="55" y="61" text-anchor="middle" fill="#64748b" font-size="10" font-weight="700">M (~)</text>`;
  }
},

resistor:{
  name:'Резистор',code:'R',cat:'load',w:110,h:64,terms:[T0,T1],
  termsDesc:['Вывод 1','Вывод 2 (без полярности)'],
  props:{R:100},fields:[['R','Сопротивление, Ом',0.1,100000]],
  info:'Резистор (R). Ограничивает силу тока. Внутри керамический стержень с нарезной проводящей спиралью.',
  draw(c,s){return `
  <rect x="2" y="4" width="106" height="56" rx="8" fill="#111a2c" stroke="#1e2a44" stroke-width="1.5"/>
  <line class="lead" x1="0" y1="32" x2="32" y2="32" stroke-width="3"/>
  <line class="lead" x1="78" y1="32" x2="110" y2="32" stroke-width="3"/>
  <rect x="32" y="20" width="46" height="24" rx="4" class="stroke-main" stroke-width="2.5" fill="#1e293b"/>
  <!-- Color bands -->
  <line x1="42" y1="20" x2="42" y2="44" stroke="#78350f" stroke-width="3"/>
  <line x1="50" y1="20" x2="50" y2="44" stroke="#18181b" stroke-width="3"/>
  <line x1="58" y1="20" x2="58" y2="44" stroke="#ef4444" stroke-width="3"/>
  <line x1="68" y1="20" x2="68" y2="44" stroke="#fbbf24" stroke-width="2.5"/>
  <text class="prop-text" x="55" y="58" text-anchor="middle">${c.props.R} Ом</text>`;}
},

switch:{
  name:'Выключатель',code:'SA',cat:'control',w:110,h:64,terms:[T0,T1],
  termsDesc:['Вход','Выход'],
  info:'Выключатель (SA). Двойной клик — переключить состояние.',
  draw(c,s){return `
  <rect x="2" y="4" width="106" height="56" rx="8" fill="#111a2c" stroke="#1e2a44" stroke-width="1.5"/>
  <line class="lead" x1="0" y1="32" x2="30" y2="32" stroke-width="3"/>
  <line class="lead" x1="80" y1="32" x2="110" y2="32" stroke-width="3"/>
  <circle cx="30" cy="32" r="4.5" class="fill-main"/>
  <circle cx="80" cy="32" r="4.5" class="fill-main"/>
  ${c.on?`<line x1="30" y1="32" x2="80" y2="32" class="stroke-accent" stroke-width="3.8"/>`:`<line x1="30" y1="32" x2="74" y2="10" class="stroke-main" stroke-width="3.8" stroke-linecap="round"/>`}
  <text x="55" y="58" text-anchor="middle" fill="${c.on?'#22d3ee':'#64748b'}" font-size="11" font-weight="700">${c.on?'ВКЛ':'ОТКЛ'}</text>`;}
},

button:{
  name:'Кнопка',code:'SB',cat:'control',w:110,h:64,terms:[T0,T1],
  termsDesc:['Контакт 1','Контакт 2'],
  info:'Кнопка (SB). Двойной клик — нажать/отпустить.',
  draw(c,s){return `
  <rect x="2" y="4" width="106" height="56" rx="8" fill="#111a2c" stroke="#1e2a44" stroke-width="1.5"/>
  <line class="lead" x1="0" y1="32" x2="30" y2="32" stroke-width="3"/>
  <line class="lead" x1="80" y1="32" x2="110" y2="32" stroke-width="3"/>
  <circle cx="30" cy="32" r="4.5" class="fill-main"/>
  <circle cx="80" cy="32" r="4.5" class="fill-main"/>
  ${c.on?`<line x1="30" y1="32" x2="80" y2="32" class="stroke-accent" stroke-width="3.5"/>`:`<line x1="30" y1="32" x2="74" y2="12" class="stroke-main" stroke-width="3.5"/>`}
  <rect x="46" y="${c.on?11:4}" width="18" height="7" rx="3" fill="${c.on?'#22d3ee':'#ef4444'}"/>
  <line x1="55" y1="${c.on?18:11}" x2="55" y2="${c.on?32:23}" stroke="#64748b" stroke-width="2" stroke-dasharray="3 3"/>`;}
},

breaker:{
  name:'Автомат (QF)',code:'QF',cat:'control',w:110,h:64,terms:[T0,T1],
  termsDesc:['Питание (Вход)','Нагрузка (Выход)'],
  info:'Автоматический выключатель (QF). Содержит соленоид мгновенной отсечки КЗ и биметаллическую пластину перегрузки. Двойной клик — взвести.',
  draw(c,s){
    const ok=c.on&&!c.tripped,col=c.tripped?'#ef4444':(ok?'#22c55e':'#94a3b8');
    return `
    <rect x="2" y="4" width="106" height="56" rx="8" fill="#111a2c" stroke="${col}" stroke-width="1.5"/>
    <line class="lead" x1="0" y1="32" x2="30" y2="32" stroke-width="3"/>
    <line class="lead" x1="80" y1="32" x2="110" y2="32" stroke-width="3"/>
    <circle cx="30" cy="32" r="4.5" class="fill-main"/>
    <circle cx="80" cy="32" r="4.5" class="fill-main"/>
    ${ok?`<line x1="30" y1="32" x2="80" y2="32" stroke="${col}" stroke-width="3.8" stroke-linecap="round"/>`:`<line x1="30" y1="32" x2="74" y2="11" stroke="${col}" stroke-width="3.8" stroke-linecap="round"/>`}
    <path d="M59 6 L52 17 L58 17 L53 26" stroke="#fbbf24" stroke-width="2.2" fill="none" stroke-linecap="round"/>
    <text x="55" y="58" text-anchor="middle" fill="${col}" font-size="10.5" font-weight="800">${c.tripped?'СРАБОТАЛ (КЗ)':(ok?'ВКЛ (C16)':'ОТКЛ')}</text>`;
  }
},

fuse:{
  name:'Предохранитель',code:'FU',cat:'control',w:110,h:64,terms:[T0,T1],
  termsDesc:['Контакт 1','Контакт 2'],
  info:'Плавкий предохранитель (FU). Калиброванная серебряная нить сгорает при КЗ. Двойной клик — замена.',
  draw(c,s){return `
  <rect x="2" y="4" width="106" height="56" rx="8" fill="#111a2c" stroke="#1e2a44" stroke-width="1.5"/>
  <line class="lead" x1="0" y1="32" x2="35" y2="32" stroke-width="3"/>
  <line class="lead" x1="75" y1="32" x2="110" y2="32" stroke-width="3"/>
  <rect x="35" y="22" width="40" height="20" rx="6" class="stroke-main" stroke-width="2" fill="rgba(148,163,184,.08)"/>
  ${c.blown?`<path d="M44 32 L50 26 M60 38 L66 32" stroke="#ef4444" stroke-width="3"/><text x="55" y="37" text-anchor="middle" fill="#ef4444" font-size="13" font-weight="800">✕ СГОРЕЛ</text>`:`<line x1="37" y1="32" x2="73" y2="32" stroke="#e2e8f0" stroke-width="2.2"/>`}`;}
},

relay:{
  name:'Реле',code:'K',cat:'control',w:132,h:92,terms:[{x:0,y:24},{x:0,y:66},{x:132,y:24},{x:132,y:66}],
  termsDesc:['Катушка A1','Катушка A2','Контакт NO 1','Контакт NO 2'],
  info:'Реле (K). Катушка слева (A1–A2), подвижные силовые контакты справа. Гальваническая развязка цепей.',
  draw(c,s){
    const on=s.relays&&s.relays[c.id];
    return `
    <rect x="2" y="4" width="128" height="84" rx="8" fill="#111a2c" stroke="${on?'#22d3ee':'#1e2a44'}" stroke-width="1.5"/>
    <line class="lead" x1="0" y1="24" x2="30" y2="24" stroke-width="3"/>
    <line class="lead" x1="0" y1="66" x2="30" y2="66" stroke-width="3"/>
    <path d="M30 24 a8 7 0 0 1 0 14 a8 7 0 0 1 0 14 a8 7 0 0 1 0 14" stroke="${on?'#22d3ee':'#e2e8f0'}" stroke-width="2.8" fill="none"/>
    <rect x="44" y="9" width="44" height="74" rx="8" stroke="${on?'#22d3ee':'#64748b'}" stroke-width="2" fill="${on?'rgba(34,211,238,.12)':'rgba(148,163,184,.05)'}"/>
    <line x1="36" y1="46" x2="98" y2="46" stroke="#475569" stroke-width="1.6" stroke-dasharray="4 4"/>
    <line class="lead" x1="132" y1="24" x2="100" y2="24" stroke-width="3"/>
    <line class="lead" x1="132" y1="66" x2="100" y2="66" stroke-width="3"/>
    <circle cx="100" cy="24" r="4" class="fill-main"/>
    <circle cx="100" cy="66" r="4" class="fill-main"/>
    ${on?`<line x1="100" y1="66" x2="100" y2="24" class="stroke-accent" stroke-width="3.5"/>`:`<line x1="100" y1="66" x2="85" y2="31" class="stroke-main" stroke-width="3.5"/>`}
    ${on?`<circle cx="120" cy="12" r="4.5" fill="#22c55e"/>`:''}
    <text x="66" y="51" text-anchor="middle" fill="${on?'#67e8f9':'#64748b'}" font-size="14" font-weight="800">K</text>`;
  }
},

contactor:{
  name:'Пускатель (контактор)',code:'KM',cat:'control',w:132,h:92,terms:[{x:0,y:24},{x:0,y:66},{x:132,y:24},{x:132,y:66}],
  termsDesc:['Катушка A1','Катушка A2','Силовой контакт 1','Силовой контакт 2'],
  info:'Магнитный пускатель (KM). Рассчитан на мощные токи электродвигателей.',
  draw(c,s){
    const on=s.relays&&s.relays[c.id];
    return `
    <rect x="2" y="4" width="128" height="84" rx="8" fill="#111a2c" stroke="${on?'#fbbf24':'#1e2a44'}" stroke-width="1.5"/>
    <line class="lead" x1="0" y1="24" x2="30" y2="24" stroke-width="3"/>
    <line class="lead" x1="0" y1="66" x2="30" y2="66" stroke-width="3"/>
    <path d="M30 24 a8 7 0 0 1 0 14 a8 7 0 0 1 0 14 a8 7 0 0 1 0 14" stroke="${on?'#fbbf24':'#e2e8f0'}" stroke-width="2.8" fill="none"/>
    <rect x="44" y="9" width="44" height="74" rx="8" stroke="${on?'#fbbf24':'#64748b'}" stroke-width="2" fill="${on?'rgba(251,191,36,.12)':'rgba(148,163,184,.05)'}"/>
    <line class="lead" x1="132" y1="24" x2="100" y2="24" stroke-width="3"/>
    <line class="lead" x1="132" y1="66" x2="100" y2="66" stroke-width="3"/>
    <circle cx="100" cy="24" r="4.5" class="fill-main"/>
    <circle cx="100" cy="66" r="4.5" class="fill-main"/>
    ${on?`<line x1="100" y1="66" x2="100" y2="24" stroke="#fbbf24" stroke-width="4.5" stroke-linecap="round"/>`:`<line x1="100" y1="66" x2="84" y2="30" stroke="#e2e8f0" stroke-width="4" stroke-linecap="round"/>`}
    ${on?`<circle cx="120" cy="12" r="4.5" fill="#22c55e"/>`:''}
    <text x="66" y="51" text-anchor="middle" fill="${on?'#fcd34d':'#64748b'}" font-size="13" font-weight="800">KM</text>`;
  }
},

ammeter:{
  name:'Амперметр',code:'A',cat:'measure',w:110,h:64,terms:[T0,T1],
  termsDesc:['Вход (+)','Выход (−)'],
  info:'Амперметр (A). Измеряет ток цепи. Включается строго ПОСЛЕДОВАТЕЛЬНО в разрыв провода.',
  draw(c,s){
    const r=s.readA&&s.readA[c.id];
    return `
    <rect x="2" y="4" width="106" height="56" rx="8" fill="#111a2c" stroke="#1e2a44" stroke-width="1.5"/>
    <line class="lead" x1="0" y1="32" x2="35" y2="32" stroke-width="3"/>
    <line class="lead" x1="75" y1="32" x2="110" y2="32" stroke-width="3"/>
    <circle cx="55" cy="32" r="21" class="stroke-main" stroke-width="2.5" fill="rgba(52,211,153,.08)"/>
    <text x="55" y="39" text-anchor="middle" class="big-sym" fill="#6ee7b7" font-weight="900">A</text>
    <text x="24" y="22" fill="#ef4444" font-size="11" font-weight="800">+</text>
    <text x="86" y="22" fill="#38bdf8" font-size="11" font-weight="800">−</text>
    ${r!==undefined?`<text class="reading" x="55" y="61" text-anchor="middle">${r} А</text>`:''}`;
  }
},

voltmeter:{
  name:'Вольтметр',code:'V',cat:'measure',w:110,h:64,terms:[T0,T1],
  termsDesc:['Щуп (+)','Щуп (−)'],
  info:'Вольтметр (V). Измеряет электрическое напряжение. Подключается строго ПАРАЛЛЕЛЬНО.',
  draw(c,s){
    const r=s.readV&&s.readV[c.id];
    return `
    <rect x="2" y="4" width="106" height="56" rx="8" fill="#111a2c" stroke="#1e2a44" stroke-width="1.5"/>
    <line class="lead" x1="0" y1="32" x2="35" y2="32" stroke-width="3"/>
    <line class="lead" x1="75" y1="32" x2="110" y2="32" stroke-width="3"/>
    <circle cx="55" cy="32" r="21" class="stroke-main" stroke-width="2.5" fill="rgba(129,140,248,.08)"/>
    <text x="55" y="39" text-anchor="middle" class="big-sym" fill="#a5b4fc" font-weight="900">V</text>
    <text x="24" y="22" fill="#ef4444" font-size="11" font-weight="800">+</text>
    <text x="86" y="22" fill="#38bdf8" font-size="11" font-weight="800">−</text>
    ${r!==undefined?`<text class="reading" x="55" y="61" text-anchor="middle">${r} В</text>`:''}`;
  }
},

scope:{
  name:'Осциллограф',code:'OS',cat:'measure',w:110,h:64,terms:[T0,T1],
  termsDesc:['Вход (Сигнальный щуп)','Земля («Крокодил» 0 В)'],
  info:'Осциллограф (OS). Показывает форму волны напряжения во времени. Подогреваемый Катод испускает пучок электронов к люминесцентному экрану!',
  draw(c,s){
    const sd=s.scopeData&&s.scopeData[c.id];let trace='M30 32 L80 32';
    if(sd&&sd.vals.length>2){
      const vals=sd.vals,n=26;let mx=0;for(const v of vals)mx=Math.max(mx,Math.abs(v));mx=Math.max(mx,0.1);
      let pts=[];for(let i=0;i<n;i++){const v=vals[Math.floor(i*(vals.length-1)/(n-1))];pts.push((30+i*(50/(n-1))).toFixed(1)+','+(32-v/mx*13).toFixed(1));}
      trace='M'+pts.join(' L');
    }
    return `
    <rect x="2" y="4" width="106" height="56" rx="8" fill="#111a2c" stroke="#1e2a44" stroke-width="1.5"/>
    <line class="lead" x1="0" y1="32" x2="24" y2="32" stroke-width="3"/>
    <line class="lead" x1="86" y1="32" x2="110" y2="32" stroke-width="3"/>
    <rect x="24" y="10" width="62" height="44" rx="7" stroke="${sd?'#34d399':'#e2e8f0'}" stroke-width="2.4" fill="#04140c"/>
    <path d="${trace}" stroke="#34d399" stroke-width="2" fill="none"/>
    <text x="14" y="24" fill="#38bdf8" font-size="9" font-weight="700">CH1</text>
    <text x="96" y="24" fill="#22c55e" font-size="9" font-weight="700">GND</text>`;
  }
},

diode:{
  name:'Диод (Анод / Катод)',code:'VD',cat:'radio',w:110,h:64,terms:[T0,T1],
  termsDesc:['Анод (+ / P-область)','Катод (− / N-область, полоса)'],
  info:'Полупроводниковый диод (VD). Пропускает ток только от АНОДА (+) к КАТОДУ (−). На корпусе со стороны КАТОДА нанесена серебристая кольцевая полоска! Электроны движутся навстречу: от Катода к Аноду.',
  draw(c,s){
    const on=s.diodesOn&&s.diodesOn.has(c.id);
    return `
    <rect x="2" y="4" width="106" height="56" rx="8" fill="#111a2c" stroke="${on?'#22d3ee':'#1e2a44'}" stroke-width="1.5"/>
    <line class="lead" x1="0" y1="32" x2="42" y2="32" stroke-width="3"/>
    <line class="lead" x1="68" y1="32" x2="110" y2="32" stroke-width="3"/>
    <path d="M42 18 L42 46 L67 32 Z" stroke="#e2e8f0" stroke-width="2.8" fill="${on?'rgba(34,211,238,.4)':'rgba(148,163,184,.1)'}"/>
    <line x1="68" y1="17" x2="68" y2="47" stroke="#38bdf8" stroke-width="4.5" stroke-linecap="round"/>
    <text x="24" y="18" fill="#ef4444" font-size="11" font-weight="800">АНОД (+)</text>
    <text x="68" y="18" fill="#38bdf8" font-size="11" font-weight="800">КАТОД (−)</text>
    <text class="prop-text" x="55" y="59" text-anchor="middle" font-size="10.5">${on?'ТОК ИДЁТ ✓':'ЗАПЕРТ'}</text>`;
  }
},

led:{
  name:'Светодиод (LED)',code:'VLED',cat:'radio',w:110,h:64,terms:[T0,T1],
  termsDesc:['Анод (+, длинная ножка)','Катод (−, короткая ножка со срезом)'],
  info:'Светодиод (VLED). Светится при прямом токе от АНОДА (+) к КАТОДУ (−). Со стороны катода на корпусе плоский срез.',
  draw(c,s){
    const on=s.diodesOn&&s.diodesOn.has(c.id);
    return `
    <rect x="2" y="4" width="106" height="56" rx="8" fill="#111a2c" stroke="${on?'#22c55e':'#1e2a44'}" stroke-width="1.5"/>
    ${on?`<circle cx="54" cy="32" r="24" fill="#22c55e" opacity=".4" filter="url(#blur6)"/>`:''}
    <line class="lead" x1="0" y1="32" x2="42" y2="32" stroke-width="3"/>
    <line class="lead" x1="68" y1="32" x2="110" y2="32" stroke-width="3"/>
    <path d="M42 18 L42 46 L67 32 Z" stroke="#e2e8f0" stroke-width="2.8" fill="${on?'#22c55e':'rgba(148,163,184,.1)'}"/>
    <line x1="68" y1="17" x2="68" y2="47" stroke="#22c55e" stroke-width="4" stroke-linecap="round"/>
    <path d="M62 14 l7 -8 M70 18 l7 -8" stroke="${on?'#22c55e':'#64748b'}" stroke-width="2.5" fill="none" stroke-linecap="round"/>
    <text x="24" y="18" fill="#ef4444" font-size="11" font-weight="800">АНОД (+)</text>
    <text x="70" y="18" fill="#22c55e" font-size="11" font-weight="800">КАТОД (−)</text>`;
  }
},

capacitor:{
  name:'Конденсатор',code:'C',cat:'radio',w:110,h:64,terms:[T0,T1],
  termsDesc:['Положительная обкладка (+)','Катод (−, светлая полоса)'],
  props:{C:100},fields:[['C','Ёмкость, мкФ',1,100000]],
  info:'Конденсатор (C). Накапливает электрический заряд. Светлая полоса с минусами отмечает Катод (−).',
  draw(c,s){return `
  <rect x="2" y="4" width="106" height="56" rx="8" fill="#111a2c" stroke="#1e2a44" stroke-width="1.5"/>
  <line class="lead" x1="0" y1="32" x2="48" y2="32" stroke-width="3"/>
  <line class="lead" x1="62" y1="32" x2="110" y2="32" stroke-width="3"/>
  <line x1="48" y1="12" x2="48" y2="52" stroke="#ef4444" stroke-width="4" stroke-linecap="round"/>
  <line x1="62" y1="12" x2="62" y2="52" stroke="#38bdf8" stroke-width="4" stroke-linecap="round"/>
  <text x="34" y="20" fill="#ef4444" font-size="12" font-weight="800">+</text>
  <text x="72" y="20" fill="#38bdf8" font-size="12" font-weight="800">− КАТОД</text>
  <text class="prop-text" x="55" y="60" text-anchor="middle">${c.props.C} мкФ</text>`;}
},

inductor:{
  name:'Катушка индуктивности',code:'L',cat:'radio',w:110,h:64,terms:[T0,T1],
  termsDesc:['Вывод 1','Вывод 2'],
  props:{L:100},fields:[['L','Индуктивность, мГн',1,10000]],
  info:'Катушка индуктивности (L). Медные витки накапливают энергию магнитного поля. В переменном токе: XL = 2πfL.',
  draw(c,s){return `
  <rect x="2" y="4" width="106" height="56" rx="8" fill="#111a2c" stroke="#1e2a44" stroke-width="1.5"/>
  <line class="lead" x1="0" y1="32" x2="30" y2="32" stroke-width="3"/>
  <line class="lead" x1="80" y1="32" x2="110" y2="32" stroke-width="3"/>
  <path d="M30 32 a6.25 9 0 0 1 12.5 0 a6.25 9 0 0 1 12.5 0 a6.25 9 0 0 1 12.5 0 a6.25 9 0 0 1 12.5 0" class="stroke-main" stroke-width="3.2"/>
  <text class="prop-text" x="55" y="60" text-anchor="middle">${c.props.L} мГн</text>`;}
}
};
"""
