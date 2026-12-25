# -*- coding: utf-8 -*-
"""
HTML structure for EnergoLab with 3D Workbench, 3D Anatomy Mode, and Grounding.
"""

HTML_BODY = r"""
<header class="header">
  <div class="hwrap">
    <div class="logo"><div class="logo-badge">⚡</div><div><b>Labenergy</b><small id="logoSub">интерактивный тренажёр электрика</small><small class="net-chip" id="netChip" hidden title="Сети нет, сайт открыт из памяти браузера">● без интернета</small></div></div>
    <div class="hbtns"><button class="install-btn" id="installBtn" hidden title="Поставить Labenergy как приложение: откроется с главного экрана и без интернета" aria-label="Установить приложение">📲<span> Установить</span></button></div>
    <nav class="tabs">
      <button class="tab-main active" data-p="builder" onclick="goPage('builder')">🛠 Конструктор</button>
      <button class="tab-main special" data-p="anatomy3d" onclick="goPage('anatomy3d')">🔬 3D Анатомия аппаратов</button>
      <button class="tab-main special" data-p="board" onclick="goPage('board')">🧰 Щиток</button>
      <button class="tab-main" data-p="theory" onclick="goPage('theory')">⚡ Законы и формулы</button>
      <button class="tab-main" data-p="labs" onclick="goPage('labs')">🎓 Задания</button>
      <button class="tab-main" data-p="calc" onclick="goPage('calc')">🧮 Расчёт</button>
      <button class="tab-main" data-p="quiz" onclick="goPage('quiz')">📝 Тест</button>
    </nav>
  </div>
</header>
<main class="container">

<!-- 1. BUILDER PAGE -->
<section class="page active" id="page-builder">
  <div class="builder">
    <aside class="lib" id="lib"></aside>
    <div class="canvas-col">
      <div class="toolbar">
        <button class="tb active" id="tb-select" onclick="setMode('select')">🖱 Выбор</button>
        <button class="tb" id="tb-wire" onclick="setMode('wire')">🔗 Провод</button>
        <button class="tb" id="tb-delete" onclick="setMode('delete')">🗑 Удалить</button>
        <div class="tb-sep"></div>
        <div class="view-switch">
          <button class="view-btn active" id="btn-view-2d" onclick="switchView('2d')">📐 2D Схема</button>
          <button class="view-btn" id="btn-view-3d" onclick="switchView('3d')">🧊 3D Стенд</button>
        </div>
        <div class="tb-sep"></div>
        <button class="tb" onclick="rotateSel()" title="Повернуть выбранный элемент">⟳ Повернуть</button>
        <button class="tb power" onclick="powerOn()">⚡ Питание</button>
        <button class="tb stop" onclick="powerOff()">⏹ Стоп</button>
        <div class="tb-sep"></div>
        <div class="export-wrap">
          <button class="tb" onclick="toggleMenu(event,'exampleMenu')">📂 Примеры ▾</button>
          <div class="export-dropdown" id="exampleMenu">
            <button onclick="loadExample(1)">💡 Свет <small>батарея + выключатель + лампа</small></button>
            <button onclick="loadExample(2)">🧲 Реле <small>управление нагрузкой</small></button>
            <button onclick="loadExample(3)">⚙️ Мотор</button>
            <button onclick="loadExample(4)">〰 Переменный ток</button>
            <button onclick="loadExample(5)">▶| Диод</button>
            <div class="sep"></div>
            <button onclick="loadExample(6)" style="color:#6ee7b7">⏚ Заземление PE</button>
            <button onclick="loadExample(7)" style="color:#fcd34d">± Катод и анод</button>
            <div class="sep"></div>
            <button onclick="loadExample(8)" style="color:#fde68a">🔁 Пуск двигателя <small>пускатель, самоподхват, тепловое реле</small></button>
            <button onclick="loadExample(9)" style="color:#c4b5fd">🛡 УЗО и розетка <small>счётчик, автомат, УЗО, PE</small></button>
            <button onclick="loadExample(10)" style="color:#fca5a5">🧍 Касание фазы <small>человек и УЗО</small></button>
            <button onclick="loadExample(11)" style="color:#fde68a">🔄 Реверс двигателя <small>3 фазы, два пускателя, блокировка 21–22</small></button>
            <button onclick="loadExample(12)" style="color:#a5f3fc">💡 Свет из двух мест <small>проходные выключатели</small></button>
            <div class="sep"></div>
            <button onclick="loadExample(13)" style="color:#fdba74">🔺 Пуск двигателя 3 фазы <small>автомат 3P, пускатель, тепловое реле</small></button>
            <button onclick="loadExample(14)" style="color:#fdba74">🔌 Обрыв нуля <small>три лампы звездой, 400/230 В</small></button>
          </div>
        </div>
        <button class="tb" onclick="clearAll()" style="color:var(--red)">✖ Очистить</button>
        <div class="export-wrap">
          <button class="tb export" onclick="toggleExportMenu(event)">📥 Экспорт ▾</button>
          <div class="export-dropdown" id="exportMenu">
            <button onclick="exportJSON()">💾 Сохранить проект <small>.json</small></button>
            <button onclick="document.getElementById('importFile').click()">📂 Открыть проект <small>.json</small></button>
            <div class="sep"></div>
            <button onclick="exportSPICE()">⚙️ Для Multisim / LTspice <small>.cir (SPICE)</small></button>
            <div class="sep"></div>
            <button onclick="exportPDFPrint()">📄 PDF через печать <small>лучшее качество</small></button>
            <button onclick="exportPDFFile()">📥 Скачать PDF <small>автоматически</small></button>
            <div class="sep"></div>
            <button onclick="exportPNG()">🖼 Картинка <small>.png</small></button>
            <button onclick="exportSVG()">🎨 Вектор <small>.svg</small></button>
          </div>
          <input type="file" id="importFile" accept=".json" style="display:none" onchange="importProject(this)">
        </div>
        <button class="tb tb-focus" id="tbFocus" onclick="toggleFocusMode()" title="Спрятать библиотеку и инспектор — больше места для схемы (Esc — вернуть)">⛶ Больше места</button>
      </div>
      <div class="canvas-wrap" id="canvasWrap">
        <!-- 2D SVG Canvas -->
        <svg id="canvas" viewBox="0 0 1400 760" preserveAspectRatio="xMidYMid meet">
          <defs>
            <filter id="blur6" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="7"/></filter>
            <pattern id="grid" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#1c2942"/></pattern>
          </defs>
          <rect width="1400" height="760" fill="#0d1526"/>
          <rect width="1400" height="760" fill="url(#grid)"/>
          <g id="wiresG"></g><g id="ghostG"></g><g id="compsG"></g>
          <text id="canvasHint" x="700" y="380" text-anchor="middle" fill="#33415e" font-size="17" font-weight="600">Кликни элемент в библиотеке слева, затем кликни сюда — и собирай схему</text>
        </svg>

        <!-- 3D Interactive Workbench Container -->
        <div id="container3D" style="display:none;">
          <canvas id="canvas3d"></canvas>
          <div class="overlay-3d-bar">
            <div class="ov-group">
              <button class="ov-btn" onclick="set3DFlowMode('current')" id="btnFlowI" title="Технический ток: от «+» к «−»">⚡ Ток</button>
              <button class="ov-btn" onclick="set3DFlowMode('electrons')" id="btnFlowE" title="Электроны: от «−» к «+»">🔵 e⁻</button>
              <button class="ov-btn active" onclick="set3DFlowMode('both')" id="btnFlowBoth" title="Показать оба потока">✨ Оба</button>
              <span class="ov-sep"></span>
              <button class="ov-btn active" onclick="toggle3DBadges()" id="btnBadges" title="Метки катод / анод / PE">🏷 Метки</button>
              <button class="ov-btn" onclick="inspectSelectedIn3D()" title="Открыть выбранный элемент в 3D-анатомии">🔬 Анатомия</button>
            </div>
            <div class="ov-group">
              <button class="ov-btn" onclick="set3DCamera('top')" title="Вид сверху">⬒ Сверху</button>
              <button class="ov-btn" onclick="set3DCamera('front')" title="Вид спереди">◼ Спереди</button>
              <button class="ov-btn" onclick="set3DCamera('iso')" title="Перспектива">◈ 3D</button>
              <button class="ov-btn" onclick="reset3DCamera()" title="Сбросить камеру">⟲</button>
              <button class="ov-btn" onclick="toggleLegend3D()" id="btnLegend" title="Легенда: полярность и движение зарядов">ⓘ</button>
            </div>
          </div>
          <div class="overlay-3d-legend hidden" id="legend3D">
            <div class="leg-title">⚡ Полярность и движение зарядов <button class="leg-close" onclick="toggleLegend3D()">✕</button></div>
            <div class="leg-item"><span class="leg-dot red"></span><b>Анод (+):</b> приток тока в диодах, отдача e⁻ в батарее</div>
            <div class="leg-item"><span class="leg-dot blue"></span><b>Катод (−):</b> полоса на диоде, вылет e⁻</div>
            <div class="leg-item"><span class="leg-dot green"></span><b>Заземление (PE, 0 В):</b> шина и контур в грунте</div>
            <div class="leg-item"><b>Провода:</b> L1 коричневый, L2 чёрный, L3 серый, N синий, PE жёлто-зелёный; у батареи «+» красный, «−» синий</div>
            <div class="leg-item"><span class="leg-dot gold"></span><b>Частицы:</b> скорость пропорциональна току I</div>
          </div>
        </div>
      </div>
      <div class="statusbar" id="statusbar"><div class="msg info">👋 Собери цепь, соедини клеммы проводами и нажми «⚡ Питание». Режим «🧊 3D Стенд» показывает ту же схему в объёме.</div></div>
      <div id="formulaBar"></div>
    </div>
    <aside class="inspector" id="inspector"></aside>
  </div>
</section>

<!-- 2. DEDICATED 3D ANATOMY PAGE -->
<section class="page" id="page-anatomy3d">
  <div class="an-page">
    <div class="an-header">
      <div class="an-app-wrap">
        <button class="an-app-btn" id="anAppBtn" onclick="anTogglePicker(event)" title="Выбрать аппарат">🔬 <b id="anAppName">Аппарат</b> <span>▾</span></button>
        <div class="an-picker-pop" id="anPickerBar"></div>
      </div>
      <div class="an-title-wrap">
        <span class="an-step" id="anStep">3D АНАТОМИЯ</span>
        <h2 class="an-title" id="anTitle">Загрузка…</h2>
      </div>
      <div class="an-metric-badge" id="anMetric"></div>
    </div>

    <div class="an-body">
      <div class="an-viewport" id="anViewport">
        <canvas id="anatomyCanvas3d"></canvas>
        <svg class="an-callout-overlay" id="anCalloutSvg"></svg>
        <div class="an-layers" id="anLayers"></div>
        <button class="an-side-open" onclick="anToggleSide()" title="Показать панель с описанием">◧ Описание</button>
        <div class="drag-hint" id="dragHint">
          <svg width="30" height="30" viewBox="0 0 44 44">
            <path d="M 6 18 A 16 16 0 0 1 38 18" fill="none" stroke="#22d3ee" stroke-width="2.5" stroke-dasharray="3 3"/>
            <path d="M 5 22 L 6 16 L 12 18 Z" fill="#22d3ee"/>
            <path d="M 39 22 L 38 16 L 32 18 Z" fill="#22d3ee"/>
            <path d="M 22 17 L 22 25 C 22 27 20 28 18 26 L 16 24 L 14 26 L 19 32 C 21 34 24 34 27 33 L 30 29 C 31 27 31 25 31 22 L 31 17 C 31 15.5 29.5 15.5 29.5 17 L 29.5 20 L 28 20 L 28 15 C 28 13.5 26.5 13.5 26.5 15 L 26.5 20 L 25 20 L 25 14 C 25 12.5 23.5 12.5 23.5 14 L 23.5 20 L 22 20 Z" fill="#ffffff" stroke="#0b1220" stroke-width="1.2"/>
          </svg>
          <span>Потяни — вращать · колесо — приблизить · клик по детали — описание</span>
        </div>
      </div>

      <aside class="an-side" id="anSide">
        <div class="an-side-head">
          <span id="anSideTitle">Детали</span>
          <button class="an-side-close" onclick="anToggleSide()" title="Свернуть панель — модель займёт всё место">⟩</button>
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
        <button class="an-step-btn" id="anPrevBtn" onclick="anPrevStep()">← Назад</button>
        <div class="an-step-dots" id="anDots"></div>
        <button class="an-step-btn" id="anNextBtn" onclick="anNextStep()">Далее →</button>
      </div>
      <div class="an-flow-toggles">
        <button class="an-btn" id="anTourBtn" onclick="anToggleAutoTour()" title="Детали переключаются сами">▶ Автопросмотр</button>
        <button class="an-btn danger" id="anHazardBtn" onclick="anTriggerHazardDemo()">⚠️ Что сгорит</button>
        <button class="an-btn" id="anFlowBtn" onclick="anToggleFlow()">⚡ Пустить ток</button>
        <button class="an-btn" id="anDirBtn" onclick="anToggleDirection()">🔵 e⁻ (от − к +)</button>
        <button class="an-btn" id="anHintsBtn" onclick="anToggleHints()" title="Показать / скрыть подсказки на стенде">💬 Подсказки</button>
        <button class="an-btn primary" onclick="anInsertToBuilder()">🛠 В конструктор</button>
      </div>
    </div>
  </div>

  <!-- Real-life Hazard & Failure Scenario Modal -->
  <div class="an-hazard-modal" id="anHazardModal" onclick="anCloseHazardModal(event)">
    <div class="an-hazard-box" onclick="event.stopPropagation()">
      <div class="an-hazard-head" id="anHazardHead">⚠️ Симуляция аварии и ошибки подключения</div>
      <div class="an-hazard-body" id="anHazardBody"></div>
      <div style="display:flex;justify-content:flex-end">
        <button class="an-card-btn primary" onclick="anCloseHazardModal()">Понятно, закрыть</button>
      </div>
    </div>
  </div>
</section>

<!-- 3. THEORY PAGE -->
<section class="page" id="page-theory">
  <div class="page-head"><h1>⚡ Законы, формулы и электробезопасность</h1><p>Фундамент электротехники: Закон Ома, полярность (Катод/Анод), защитное заземление PE и переменный ток</p></div>
  <div id="theoryWrap"></div>
</section>

<!-- APARTMENT BOARD PAGE -->
<section class="page" id="page-board">
  <div class="an-page bd-page">
    <div class="an-header">
      <div class="an-title-wrap"><span class="an-step">ПРАКТИКА · КВАРТИРНЫЙ ЩИТОК</span><h2 class="an-title" id="bdTitle">Собери щиток квартиры</h2></div>
      <div class="bd-modes" id="bdModes" role="group" aria-label="Версия щитка"><button data-m="base" onclick="bdSetMode('base')">Базовый</button><button data-m="modern" onclick="bdSetMode('modern')">Современный</button><button data-m="three" onclick="bdSetMode('three')">Три фазы</button><button data-m="fault" onclick="bdSetMode('fault')"><span class="bd-mi">🔎 </span>Неисправности</button></div>
      <div class="an-metric-badge bd-task" id="bdTask">Ввод ~230 В → вводной автомат → счётчик → УЗО 30 мА → группы: свет 3×1,5 · розетки 3×2,5 · плита 3×6</div>
    </div>
    <div class="an-body">
      <div class="an-viewport" id="bdViewport"><canvas id="bdCanvas"></canvas><div class="an-tip" id="bdTip"></div>
        <div class="bd-tools"><button id="bdUndoBtn" onclick="bdUndoLast()" title="Отменить (Ctrl+Z)" disabled>↶</button><button id="bdRedoBtn" onclick="bdRedo()" title="Вернуть (Ctrl+Y)" disabled>↷</button><button onclick="bdHome()" title="Вернуть исходный вид">⌂<span>Вид</span></button></div>
        <div class="bd-mm" id="bdMM"></div>
        <div class="bd-hint" id="bdHint"></div>
      </div>
      <aside class="an-side"><div class="an-side-head"><span id="bdSideHead">🧰 Сборка щитка</span></div><div class="bd-ptabs" id="bdPTabs"></div><div class="an-side-scroll" id="bdSide"></div><div class="bd-dock" id="bdDock"></div></aside>
    </div>
  </div>
</section>

<!-- CALCULATOR PAGE -->
<section class="page" id="page-calc">
  <div class="page-head"><h1>🧮 Подбор кабеля и автомата</h1><p>Введи мощность — получишь ток, номинал автомата, сечение кабеля и потерю напряжения с объяснением каждого шага</p></div>
  <div id="calcWrap"></div>
</section>

<!-- 4. LABS PAGE -->
<section class="page" id="page-labs">
  <div class="page-head"><h1>🎓 Лабораторные задания</h1><p>Найди ошибки монтажа и собери схемы — от лампы до пуска двигателя и УЗО. «Проверить» запускает симуляцию твоей схемы.</p></div>
  <div id="labsWrap"></div>
</section>

<!-- 5. QUIZ PAGE -->
<section class="page" id="page-quiz">
  <div class="page-head"><h1>📝 Тест знаний</h1><p>Законы и расчёты, защита, коммутация (автомат, реле, пускатель), измерения, компоненты, двигатели и электробезопасность</p></div>
  <div id="quizWrap"></div>
</section>

</main>
<div class="toast" id="toast"></div>
"""
