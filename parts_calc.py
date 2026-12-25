# -*- coding: utf-8 -*-
"""
Cable & breaker sizing calculator: load current, breaker rating, conductor
cross-section (ПУЭ table 1.3.4/1.3.5, practical margins), voltage drop,
step-by-step explanation and typical-mistake warnings.
"""

CALC_JS = r"""
/* ================= CABLE & BREAKER CALCULATOR ================= */
const CALC_SECTIONS=[1.5,2.5,4,6,10,16,25,35];
/* permissible continuous current, A (ПУЭ 1.3.4 copper / 1.3.5 aluminium, 2–3 conductors) */
const CALC_IDOP={
  cu:{hidden:{1.5:17,2.5:25,4:35,6:42,10:60,16:80,25:100,35:125},open:{1.5:23,2.5:30,4:41,6:50,10:80,16:100,25:140,35:170}},
  al:{hidden:{2.5:19,4:28,6:32,10:47,16:60,25:80,35:95},open:{2.5:24,4:32,6:39,10:60,16:75,25:105,35:130}}
};
const CALC_BREAKERS=[6,10,16,20,25,32,40,50,63,80,100,125];
const CALC_PRESETS=[
  {n:'Освещение квартиры',P:1.0,ph:1,cos:1},{n:'Розетки комнаты',P:3.5,ph:1,cos:1},{n:'Электроплита',P:7.5,ph:1,cos:1},
  {n:'Стиральная машина',P:2.2,ph:1,cos:0.95},{n:'Бойлер 80 л',P:2.0,ph:1,cos:1},{n:'Кондиционер',P:2.5,ph:1,cos:0.9},
  {n:'Двигатель 3 кВт (380 В)',P:3.0,ph:3,cos:0.85},{n:'Дом целиком 15 кВт (3 фазы)',P:15,ph:3,cos:0.95}
];
let calcState={P:3.5,ph:1,cos:1,mat:'cu',lay:'hidden',L:20};
function renderCalc(){
  const s=calcState;
  $('calcWrap').innerHTML=`
  <div class="calc-grid">
    <div class="calc-card">
      <h3>Нагрузка</h3>
      <div class="calc-presets">${CALC_PRESETS.map((p,i)=>`<button class="calc-chip" onclick="calcPreset(${i})">${p.n}</button>`).join('')}</div>
      <label>Мощность нагрузки, кВт<input type="number" step="0.1" min="0.05" max="200" value="${s.P}" oninput="calcSet('P',this.value)"></label>
      <div class="calc-f">Сеть
        <div class="calc-seg"><button class="${s.ph===1?'sel':''}" onclick="calcSet('ph',1)">1 фаза, 230 В</button><button class="${s.ph===3?'sel':''}" onclick="calcSet('ph',3)">3 фазы, 400 В</button></div></div>
      <label>cos φ: у нагревателей 1, у двигателей 0,8–0,9<input type="number" step="0.01" min="0.5" max="1" value="${s.cos}" oninput="calcSet('cos',this.value)"></label>
      <h3>Кабель</h3>
      <div class="calc-f">Материал жил
        <div class="calc-seg"><button class="${s.mat==='cu'?'sel':''}" onclick="calcSet('mat','cu')">Медь</button><button class="${s.mat==='al'?'sel':''}" onclick="calcSet('mat','al')">Алюминий</button></div></div>
      <div class="calc-f">Прокладка
        <div class="calc-seg"><button class="${s.lay==='hidden'?'sel':''}" onclick="calcSet('lay','hidden')">Скрыто или в трубе</button><button class="${s.lay==='open'?'sel':''}" onclick="calcSet('lay','open')">Открыто</button></div></div>
      <label>Длина линии от щита, м<input type="number" step="1" min="1" max="1000" value="${s.L}" oninput="calcSet('L',this.value)"></label>
    </div>
    <div class="calc-out" id="calcOut"></div>
  </div>`;
  calcCompute();
}
function calcPreset(i){const p=CALC_PRESETS[i];Object.assign(calcState,{P:p.P,ph:p.ph,cos:p.cos});renderCalc();}
function calcSet(k,v){
  if(k==='P'||k==='cos'||k==='L'){const n=parseFloat(String(v).replace(',','.'));if(!isFinite(n)||n<=0)return;calcState[k]=n;calcCompute();return;}
  calcState[k]=v;renderCalc();
}
function calcCompute(){
  const s=calcState,U=s.ph===3?400:230,P=s.P*1000,cos=Math.min(1,Math.max(0.5,s.cos));
  const I=s.ph===3?P/(Math.sqrt(3)*U*cos):P/(U*cos);
  const In=CALC_BREAKERS.find(b=>b>=I)||null;
  const tbl=CALC_IDOP[s.mat][s.lay],secs=CALC_SECTIONS.filter(x=>tbl[x]);
  const minHome=s.mat==='cu'?(s.ph===1&&s.P<=1.5?1.5:2.5):2.5;
  let S=In?secs.find(x=>tbl[x]>=In&&x>=minHome):null;
  const rho=s.mat==='cu'?0.0175:0.028;
  const dU=x=>{const r=rho*s.L/x;return s.ph===3?Math.sqrt(3)*I*r*cos/U*100:2*I*r*cos/U*100;};
  let dropFix=false;
  while(S&&dU(S)>5&&secs.indexOf(S)<secs.length-1){S=secs[secs.indexOf(S)+1];dropFix=true;}
  const f=(x,d)=>(+x).toFixed(d===undefined?1:d).replace('.',',');
  const warn=[];
  if(!In)warn.push('Ток больше 125 А — это уже вводной кабель или промышленная линия, нужен проект.');
  if(s.mat==='al')warn.push('ПУЭ 7.1.34: в жилых домах проводку выполняют медными проводами. Алюминий — только для вводов и сечений от 16 мм².');
  if(s.ph===1&&I>32)warn.push('Однофазная линия на ток больше 32 А — проверь разрешённую мощность. Такую нагрузку лучше делить на группы или переходить на 3 фазы.');
  if(dropFix)warn.push('Сечение увеличено из-за длины линии: при меньшем сечении потеря напряжения больше 5 %.');
  if(S&&In&&s.mat==='cu'&&s.ph===1){const typical={1.5:10,2.5:16,4:25,6:32,10:50}[S];if(typical&&In>typical)warn.push(`На практике для ${f(S,1)} мм² меди ставят автомат не больше ${typical} А — запас на нагрев в пучке и старение изоляции.`);}
  const IdopS=S?tbl[S]:0;
  $('calcOut').innerHTML=`
    <div class="tester"><div class="calc-results">
      <div class="calc-big"><span>Расчётный ток</span><b>${f(I,1)} А</b></div>
      <div class="calc-big accent"><span>Автомат</span><b>${In?'C'+In:'—'}</b></div>
      <div class="calc-big green"><span>Кабель ${s.mat==='cu'?'ВВГнг-LS':'АВВГ'}</span><b>${S?(s.ph===3?'5':'3')+'×'+f(S,1).replace(',0','')+' мм²':'—'}</b></div>
      <div class="calc-big ${S&&dU(S)>5?'red':''}"><span>Потеря напряжения</span><b>${S?f(dU(S),1)+' %':'—'}</b></div>
    </div></div>
    <div class="calc-sheet">
    ${warn.length?`<div class="calc-warn">${warn.join('<br>')}</div>`:''}
    <h3>Как посчитано</h3>
    <ol class="calc-steps">
      <li>Ток: ${s.ph===3?`<span class="fm">${frac('I = ','P','√3 · U · cos φ')}${frac(' = ',f(P,0),`1,73 · ${U} · ${f(cos,2)}`)} = ${f(I,1)} А</span>`:`<span class="fm">${frac('I = ','P','U · cos φ')}${frac(' = ',f(P,0),`${U} · ${f(cos,2)}`)} = ${f(I,1)} А</span>`}</li>
      <li>Автомат — ближайший стандартный номинал не меньше тока: <span class="fm">Iн = ${In||'—'} А ≥ ${f(I,1)} А</span>. Характеристика C — для бытовых линий, D — для двигателей с тяжёлым пуском.</li>
      <li>Сечение — такое, чтобы допустимый ток кабеля был не меньше номинала автомата: <span class="fm">Iдоп(${S?f(S,1):'—'} мм²) = ${IdopS||'—'} А ≥ Iн = ${In||'—'} А</span> (ПУЭ табл. ${s.mat==='cu'?'1.3.4':'1.3.5'}, ${s.lay==='hidden'?'скрыто/в трубе':'открыто'}). Автомат защищает КАБЕЛЬ, поэтому кабель не может быть слабее автомата.</li>
      <li>Потеря напряжения на ${s.L} м: <span class="fm">${frac('ΔU = ',(s.ph===3?'√3':'2')+' · I · ρ · L · cos φ','S · U')} · 100 % = ${S?f(dU(S),2):'—'} %</span> (допускается до 5 %).</li>
      ${s.ph===1?'<li>Розетки, ванная, кухня — через УЗО 30 мА или дифавтомат. Номинал УЗО — на ступень выше автомата.</li>':'<li>Для двигателя: после автомата — пускатель и тепловое реле с уставкой по току двигателя ('+f(I,1)+' А).</li>'}
    </ol>
    <button class="lb primary" onclick="goPage('labs');pickTask('f1')">К заданиям «Найди ошибку»</button></div>`;
}
try{renderCalc();}catch(e){console.error('calc',e);}
"""
