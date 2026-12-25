# -*- coding: utf-8 -*-
"""
HTML structure for Labenergy: profile and sections, the workshop (wall, task, inventory),
3D anatomy, board, theory, calc, tasks, quiz.
"""

HTML_BODY = r"""
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <defs>
    <symbol id="i-select" viewBox="0 0 24 24"><path d="M5.5 3.5l13 7.6-5.7 1.5-2.9 5.9z"/></symbol>
    <symbol id="i-wire" viewBox="0 0 24 24"><circle cx="5" cy="17" r="2"/><circle cx="19" cy="7" r="2"/><path d="M7 17h5V7h5"/></symbol>
    <symbol id="i-trash" viewBox="0 0 24 24"><path d="M4 7h16M9.5 7V4.5h5V7M6.5 7l1 12.5h9l1-12.5"/></symbol>
    <symbol id="i-rotate" viewBox="0 0 24 24"><path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3"/><path d="M19.5 4v4.5H15"/></symbol>
    <symbol id="i-power" viewBox="0 0 24 24"><path d="M12 3.5v8"/><path d="M6.6 7.2a7.5 7.5 0 1 0 10.8 0"/></symbol>
    <symbol id="i-stop" viewBox="0 0 24 24"><rect x="6.5" y="6.5" width="11" height="11"/></symbol>
    <symbol id="i-folder" viewBox="0 0 24 24"><path d="M3.5 6.5h6l2 2h9v10h-17z"/></symbol>
    <symbol id="i-clear" viewBox="0 0 24 24"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></symbol>
    <symbol id="i-download" viewBox="0 0 24 24"><path d="M12 4v10.5M7.5 10.5L12 15l4.5-4.5M5 19.5h14"/></symbol>
    <symbol id="i-expand" viewBox="0 0 24 24"><path d="M4.5 9V4.5H9M19.5 9V4.5H15M4.5 15v4.5H9M19.5 15v4.5H15"/></symbol>
    <symbol id="i-chev" viewBox="0 0 24 24"><path d="M7 10l5 5 5-5"/></symbol>
    <symbol id="i-undo" viewBox="0 0 24 24"><path d="M9 5L4.5 9.5L9 14"/><path d="M5 9.5h8.5a5 5 0 0 1 0 10H10"/></symbol>
    <symbol id="i-redo" viewBox="0 0 24 24"><path d="M15 5l4.5 4.5L15 14"/><path d="M19 9.5h-8.5a5 5 0 0 0 0 10H14"/></symbol>
    <symbol id="i-home" viewBox="0 0 24 24"><path d="M4 11.5L12 4.5l8 7M6.5 10v9h11v-9"/></symbol>
    <symbol id="i-left" viewBox="0 0 24 24"><path d="M14.5 6l-6 6 6 6"/></symbol>
    <symbol id="i-right" viewBox="0 0 24 24"><path d="M9.5 6l6 6-6 6"/></symbol>
    <symbol id="i-offline" viewBox="0 0 24 24"><path d="M4 10.5a12 12 0 0 1 4.5-2.7M12.5 7a12 12 0 0 1 7.5 3.5M7.5 14a7 7 0 0 1 3-1.7M12 18.5v.01M4.5 4.5l15 15"/></symbol>
    <symbol id="i-lock" viewBox="0 0 24 24"><path d="M6 11h12v9H6zM8.5 11V8a3.5 3.5 0 0 1 7 0v3"/></symbol>
  </defs>
</svg>

<header class="header">
  <a class="hud profile" href="./" onclick="goPage('labs');return false" title="Все задания">
    <span class="ava"><img id="ava" alt=""></span>
    <span class="who"><b id="rankText">Ученик, уровень 1</b><span class="xp"><i id="xpFill"></i></span></span>
  </a>
  <span class="sign" id="logoSub">Labenergy</span>
  <span class="hud net-chip" id="netChip" hidden title="Сети нет, сайт открыт из памяти браузера"><svg class="i"><use href="#i-offline"/></svg><span>Без интернета</span></span>
  <button class="key install-btn" id="installBtn" hidden title="Поставить Labenergy как приложение: откроется с главного экрана и без интернета" aria-label="Установить как приложение"><svg class="i"><use href="#i-download"/></svg><span>Установить</span></button>
  <nav class="hud tabs" aria-label="Разделы">
    <button class="tab-main active" data-p="builder" onclick="goPage('builder')">Мастерская</button>
    <button class="tab-main" data-p="board" onclick="goPage('board')">Щиток</button>
    <button class="tab-main" data-p="labs" onclick="goPage('labs')">Задания</button>
    <button class="tab-main" data-p="theory" onclick="goPage('theory')">Теория</button>
    <button class="tab-main" data-p="anatomy3d" onclick="goPage('anatomy3d')">Анатомия</button>
    <button class="tab-main" data-p="calc" onclick="goPage('calc')">Расчёт</button>
    <button class="tab-main" data-p="quiz" onclick="goPage('quiz')">Тест</button>
  </nav>
</header>
<main class="container">

<!-- 1. WORKSHOP -->
<section class="page active" id="page-builder">
  <div class="canvas-wrap" id="canvasWrap">
    <svg id="canvas" viewBox="0 0 1400 760" preserveAspectRatio="xMidYMid meet">
      <defs>
        <filter id="blur6" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="7"/></filter>
        <pattern id="tiles" width="104" height="52" patternUnits="userSpaceOnUse"><path d="M104 0V52M0 52H104" class="tile-line"/></pattern>
      </defs>
      <defs id="picDefs"></defs>
      <g id="roomG">
        <rect class="r-wall" x="-6000" y="-6000" width="13400" height="6600"/>
        <rect x="-6032" y="-5996" width="13400" height="6596" fill="url(#tiles)"/>
        <rect class="r-edge" x="-6000" y="600" width="13400" height="13"/>
        <rect class="r-bench" x="-6000" y="613" width="13400" height="6000"/>
      </g>
      <g id="paperG"></g>
      <g id="wiresG"></g><g id="compsG"></g><g id="ghostG"></g>
      <text id="canvasHint" class="cv-hint" x="700" y="470" text-anchor="middle">Возьми деталь из ящика и поставь на стену</text>
    </svg>

    <!-- 3D Interactive Workbench Container -->
    <div id="container3D" style="display:none;">
      <canvas id="canvas3d"></canvas><div id="free3D"></div>
      <div class="overlay-3d-bar">
        <div class="ov-group">
          <button class="ov-btn" onclick="set3DFlowMode('current')" id="btnFlowI" title="Технический ток: от «+» к «−»">Ток</button>
          <button class="ov-btn" onclick="set3DFlowMode('electrons')" id="btnFlowE" title="Электроны: от «−» к «+»">e⁻</button>
          <button class="ov-btn active" onclick="set3DFlowMode('both')" id="btnFlowBoth" title="Показать оба потока">Оба</button>
          <span class="ov-sep"></span>
          <button class="ov-btn active" onclick="toggle3DBadges()" id="btnBadges" title="Метки катод / анод / PE">Метки</button>
          <button class="ov-btn" onclick="inspectSelectedIn3D()" title="Открыть выбранный элемент в 3D-анатомии">Анатомия</button>
        </div>
        <div class="ov-group">
          <button class="ov-btn" onclick="set3DCamera('top')" title="Вид сверху">Сверху</button>
          <button class="ov-btn" onclick="set3DCamera('front')" title="Вид спереди">Спереди</button>
          <button class="ov-btn" onclick="set3DCamera('iso')" title="Перспектива">3D</button>
          <button class="ov-btn" onclick="reset3DCamera()" title="Сбросить камеру">Сброс</button>
          <button class="ov-btn" onclick="toggleLegend3D()" id="btnLegend" title="Легенда: полярность и движение зарядов">Легенда</button>
        </div>
      </div>
      <div class="overlay-3d-legend hidden" id="legend3D">
        <div class="leg-title">Полярность и движение зарядов <button class="leg-close" onclick="toggleLegend3D()" aria-label="Закрыть">✕</button></div>
        <div class="leg-item"><span class="leg-dot red"></span><b>Анод (+):</b> приток тока в диодах, отдача e⁻ в батарее</div>
        <div class="leg-item"><span class="leg-dot blue"></span><b>Катод (−):</b> полоса на диоде, вылет e⁻</div>
        <div class="leg-item"><span class="leg-dot green"></span><b>Заземление (PE, 0 В):</b> шина и контур в грунте</div>
        <div class="leg-item"><b>Провода:</b> L1 коричневый, L2 чёрный, L3 серый, N синий, PE жёлто-зелёный; у батареи «+» красный, «−» синий</div>
        <div class="leg-item"><span class="leg-dot gold"></span><b>Частицы:</b> скорость пропорциональна току I</div>
      </div>
    </div>
  </div>

  <aside class="hud quest" id="quest">
    <button class="quest-head" onclick="foldQuest()" aria-controls="questBody"><h2 id="questTitle">Мастерская</h2><b id="questNum"></b><svg class="i i-chev"><use href="#i-chev"/></svg></button>
    <div class="quest-body" id="questBody">
      <ol class="steps" id="questSteps"></ol>
      <div class="statusbar" id="statusbar"></div>
      <div class="quest-keys" id="questKeys"></div>
    </div>
  </aside>

  <div class="toolbar">
    <div class="view-switch hud" role="group" aria-label="Вид схемы">
      <button class="view-btn" id="btn-view-parts" onclick="setView('parts')">Детали</button>
      <button class="view-btn" id="btn-view-2d" onclick="setView('scheme')">Схема</button>
      <button class="view-btn" id="btn-view-3d" onclick="setView('3d')">3D</button>
    </div>
    <div class="export-wrap">
      <button class="tb" onclick="toggleMenu(event,'exampleMenu')">Схемы<svg class="i i-chev"><use href="#i-chev"/></svg></button>
      <div class="export-dropdown" id="exampleMenu">
        <button onclick="ownScheme()">Своя схема <small>собирай что хочешь</small></button>
        <div class="dd-cap">Основы</div>
        <button onclick="loadExample(1)">Свет <small>батарея, выключатель, лампа</small></button>
        <button onclick="loadExample(2)">Реле <small>управление нагрузкой</small></button>
        <button onclick="loadExample(3)">Мотор и защита <small>автомат и приборы</small></button>
        <button onclick="loadExample(4)">Переменный ток <small>генератор и осциллограф</small></button>
        <button onclick="loadExample(5)">Диодный выпрямитель</button>
        <div class="dd-cap">Защита и полярность</div>
        <button onclick="loadExample(6)">Заземление PE <small>пробой на корпус</small></button>
        <button onclick="loadExample(7)">Катод и анод <small>диод и светодиод</small></button>
        <button onclick="loadExample(9)">УЗО и розетка <small>счётчик, автомат, УЗО, PE</small></button>
        <button onclick="loadExample(10)">Касание фазы <small>человек и УЗО</small></button>
        <div class="dd-cap">Электроустановки</div>
        <button onclick="loadExample(12)">Свет из двух мест <small>проходные выключатели</small></button>
        <button onclick="loadExample(8)">Пуск двигателя <small>пускатель, самоподхват, тепловое реле</small></button>
        <div class="dd-cap">Три фазы 400/230 В</div>
        <button onclick="loadExample(13)">Пуск двигателя 3 фазы <small>автомат 3P, пускатель, тепловое реле</small></button>
        <button onclick="loadExample(11)">Реверс двигателя <small>два пускателя, блокировка 21–22</small></button>
        <button onclick="loadExample(14)">Обрыв нуля <small>три лампы звездой</small></button>
      </div>
    </div>
    <div class="export-wrap">
      <button class="tb" onclick="toggleExportMenu(event)">Файл<svg class="i i-chev"><use href="#i-chev"/></svg></button>
      <div class="export-dropdown" id="exportMenu">
        <button class="phone-only" onclick="clearAll()">Очистить стену</button>
        <button onclick="exportJSON()">Сохранить проект <small>.json</small></button>
        <button onclick="document.getElementById('importFile').click()">Открыть проект <small>.json</small></button>
        <div class="sep"></div>
        <button onclick="exportSPICE()">Для Multisim / LTspice <small>.cir (SPICE)</small></button>
        <div class="sep"></div>
        <button onclick="exportPDFPrint()">PDF через печать <small>лучшее качество</small></button>
        <button onclick="exportPDFFile()">Скачать PDF <small>автоматически</small></button>
        <div class="sep"></div>
        <button onclick="exportPNG()">Картинка <small>.png</small></button>
        <button onclick="exportSVG()">Вектор <small>.svg</small></button>
      </div>
      <input type="file" id="importFile" accept=".json" style="display:none" onchange="importProject(this)">
    </div>
    <button class="tb tb-clear" onclick="clearAll()" title="Снять всё со стены">Очистить</button>
    <button class="tb tb-focus" id="tbFocus" onclick="toggleFocusMode()" title="Спрятать задание и ящик (Esc вернёт)"><span>Больше места</span></button>
  </div>

  <div class="sheet" id="mathSheet"><button class="sheet-x" onclick="showMath(false)" aria-label="Закрыть">✕</button><div id="formulaBar"></div></div>

  <div class="dock">
    <div class="hud bag">
      <div class="tools" role="group" aria-label="Инструменты">
        <button class="tool active" id="tb-select" title="Брать и двигать детали (V)" onclick="setMode('select')"><svg class="i"><use href="#i-select"/></svg>Рука</button>
        <button class="tool" id="tb-wire" title="Тянуть провод от клеммы к клемме (W)" onclick="setMode('wire')"><svg class="i"><use href="#i-wire"/></svg>Провод</button>
        <button class="tool" id="tb-delete" title="Снимать детали и провода" onclick="setMode('delete')"><svg class="i"><use href="#i-trash"/></svg>Убрать</button>
        <button class="tool" title="Повернуть выбранную деталь (R)" onclick="rotateSel()"><svg class="i"><use href="#i-rotate"/></svg>Поворот</button>
      </div>
      <aside class="lib" id="lib"></aside>
      <aside class="inspector" id="inspector"></aside>
    </div>
    <div class="go"><button class="big" id="bigKey" onclick="bigKey()">Включить</button><button class="key off" id="offKey" onclick="powerOff()" hidden>Выключить</button></div>
  </div>
</section>

<!-- 2. DEDICATED 3D ANATOMY PAGE -->
<section class="page" id="page-anatomy3d">
  <div class="an-page">
    <div class="an-header">
      <div class="an-app-wrap">
        <button class="an-app-btn" id="anAppBtn" onclick="anTogglePicker(event)" title="Выбрать аппарат"><b id="anAppName">Аппарат</b><svg class="i i-chev"><use href="#i-chev"/></svg></button>
        <div class="an-picker-pop" id="anPickerBar"></div>
      </div>
      <div class="an-title-wrap">
        <span class="an-step" id="anStep">3D-анатомия</span>
        <h2 class="an-title" id="anTitle">Загрузка…</h2>
      </div>
      <div class="an-metric-badge" id="anMetric"></div>
    </div>

    <div class="an-body">
      <div class="an-viewport" id="anViewport">
        <canvas id="anatomyCanvas3d"></canvas><div class="free-place" id="anFree"></div>
        <svg class="an-callout-overlay" id="anCalloutSvg"></svg>
        <div class="an-layers" id="anLayers"></div>
        <button class="an-side-open" onclick="anToggleSide()" title="Показать панель с описанием">Описание</button>
        <div class="drag-hint" id="dragHint">
          <svg width="30" height="30" viewBox="0 0 44 44" aria-hidden="true">
            <path class="dh-arc" d="M 6 18 A 16 16 0 0 1 38 18" fill="none" stroke="currentColor" stroke-width="2.5" stroke-dasharray="3 3"/>
            <path class="dh-arw" d="M 5 22 L 6 16 L 12 18 Z" fill="currentColor"/>
            <path class="dh-arw" d="M 39 22 L 38 16 L 32 18 Z" fill="currentColor"/>
            <path class="dh-hand" d="M 22 17 L 22 25 C 22 27 20 28 18 26 L 16 24 L 14 26 L 19 32 C 21 34 24 34 27 33 L 30 29 C 31 27 31 25 31 22 L 31 17 C 31 15.5 29.5 15.5 29.5 17 L 29.5 20 L 28 20 L 28 15 C 28 13.5 26.5 13.5 26.5 15 L 26.5 20 L 25 20 L 25 14 C 25 12.5 23.5 12.5 23.5 14 L 23.5 20 L 22 20 Z" fill="#ffffff" stroke="#0b1220" stroke-width="1.2"/>
          </svg>
          <span>Потяни, чтобы повернуть</span>
        </div>
      </div>

      <aside class="an-side" id="anSide">
        <div class="an-side-head">
          <span id="anSideTitle">Детали</span>
          <button class="an-side-close" onclick="anToggleSide()" title="Свернуть панель: модель займёт всё место">⟩</button>
        </div>
        <div class="an-side-scroll">
          <div class="an-detail-strip" id="anDetailStrip"></div>
          <div class="an-cards-layer" id="anCardsLayer"></div>
          <div class="an-pr-status" id="anPrStatus"></div>
          <div class="an-pr-bar" id="anPrBar"></div>
        </div>
      </aside>
    </div>

    <div class="an-bottom-bar">
      <div class="an-stepper">
        <button class="an-step-btn" id="anPrevBtn" onclick="anPrevStep()">Назад</button>
        <div class="an-step-dots" id="anDots"></div>
        <button class="an-step-btn" id="anNextBtn" onclick="anNextStep()">Далее</button>
      </div>
      <div class="an-flow-toggles">
        <button class="an-btn" id="anTourBtn" onclick="anToggleAutoTour()" title="Детали переключаются сами">Автопросмотр</button>
        <button class="an-btn danger" id="anHazardBtn" onclick="anTriggerHazardDemo()">Что сгорит</button>
        <button class="an-btn" id="anFlowBtn" onclick="anToggleFlow()">Пустить ток</button>
        <button class="an-btn" id="anDirBtn" onclick="anToggleDirection()">e⁻ (от − к +)</button>
        <button class="an-btn" id="anHintsBtn" onclick="anToggleHints()" title="Показать / скрыть подсказки на стенде">Подсказки</button>
        <button class="an-btn primary" onclick="anInsertToBuilder()">В мастерскую</button>
      </div>
    </div>
  </div>

  <!-- Real-life Hazard & Failure Scenario Modal -->
  <div class="an-hazard-modal" id="anHazardModal" onclick="anCloseHazardModal(event)">
    <div class="an-hazard-box" onclick="event.stopPropagation()">
      <div class="an-hazard-head" id="anHazardHead">Симуляция аварии и ошибки подключения</div>
      <div class="an-hazard-body" id="anHazardBody"></div>
      <div style="display:flex;justify-content:flex-end">
        <button class="an-card-btn primary" onclick="anCloseHazardModal()">Понятно, закрыть</button>
      </div>
    </div>
  </div>
</section>

<!-- 3. THEORY PAGE -->
<section class="page" id="page-theory">
  <div class="page-head"><h1>Теория</h1><p>Закон Ома, полярность, защитное заземление, переменный ток и другие формулы, без которых не собрать схему.</p></div>
  <div id="theoryWrap"></div>
</section>

<!-- APARTMENT BOARD PAGE -->
<section class="page" id="page-board">
  <div class="an-page bd-page">
    <div class="an-header">
      <div class="an-title-wrap"><h2 class="an-title" id="bdTitle">Щиток квартиры</h2></div>
      <div class="bd-modes" id="bdModes" role="group" aria-label="Версия щитка"><button data-m="base" onclick="bdSetMode('base')">Базовый</button><button data-m="modern" onclick="bdSetMode('modern')">Современный</button><button data-m="three" onclick="bdSetMode('three')">Три фазы</button><button data-m="fault" onclick="bdSetMode('fault')">Неисправности</button></div>
      <div class="an-metric-badge bd-task" id="bdTask"></div>
    </div>
    <div class="an-body">
      <div class="an-viewport" id="bdViewport"><canvas id="bdCanvas"></canvas><div class="free-place" id="bdFree"></div><div class="an-tip" id="bdTip"></div>
        <div class="bd-tools"><button id="bdUndoBtn" onclick="bdUndoLast()" title="Отменить (Ctrl+Z)" aria-label="Отменить" disabled><svg class="i"><use href="#i-undo"/></svg></button><button id="bdRedoBtn" onclick="bdRedo()" title="Вернуть (Ctrl+Y)" aria-label="Вернуть" disabled><svg class="i"><use href="#i-redo"/></svg></button><button onclick="bdHome()" title="Вернуть исходный вид"><svg class="i"><use href="#i-home"/></svg><span>Вид</span></button></div>
        <div class="bd-mm" id="bdMM"></div>
        <div class="bd-hint" id="bdHint"></div>
      </div>
      <aside class="an-side"><div class="an-side-head"><span id="bdSideHead">Сборка щитка</span></div><div class="bd-ptabs" id="bdPTabs"></div><div class="an-side-scroll" id="bdSide"></div><div class="bd-dock" id="bdDock"></div></aside>
    </div>
  </div>
</section>

<!-- CALCULATOR PAGE -->
<section class="page" id="page-calc">
  <div class="page-head"><h1>Подбор кабеля и автомата</h1><p>Введи мощность: тестер покажет ток, номинал автомата, сечение кабеля и потерю напряжения, а на листе будет решение по шагам.</p></div>
  <div id="calcWrap"></div>
</section>

<!-- 4. LABS PAGE -->
<section class="page" id="page-labs">
  <div class="page-head"><h1>Задания</h1><p>За каждой деталью на полке стоит задание. Собери схему на стене: шаги отметятся сами, а готовые задания поднимут твой уровень.</p></div>
  <div id="labsWrap"></div>
</section>

<!-- 5. QUIZ PAGE -->
<section class="page" id="page-quiz">
  <div class="page-head"><h1>Тест</h1><p>Законы и расчёты, защита, коммутация, измерения, компоненты, двигатели и электробезопасность.</p></div>
  <div id="quizWrap"></div>
</section>

</main>
<div class="toast" id="toast"></div>
"""
