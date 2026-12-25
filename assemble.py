# -*- coding: utf-8 -*-
"""
Assembler script for EnergoLab HTML.
Writes index.html, sw.js and manifest.webmanifest (work without the internet) and the legacy
Qwen_html_20260915_wj1y57rwg.html next to this script.
"""
import os

from parts_css import CSS_CONTENT
from parts_game_css import GAME_CSS, FONTS_HEAD
from parts_html import HTML_BODY
from parts_defs import DEFS_JS
from parts_defs2 import DEFS2_JS
from parts_sim import SIM_JS
from parts_3d_models import MODELS_JS
from parts_3d_models2 import MODELS2_JS
from parts_3d_models3 import MODELS3_JS
from parts_3d_workbench import WORKBENCH_JS
from parts_3d_anatomy import ANATOMY_JS
from parts_3d_practice import PRACTICE_JS
from parts_3d_anatomy2 import ANATOMY2_JS
from parts_3d_engine import ENGINE_JS
from parts_ui import UI_JS
from parts_ui2 import UI2_JS
from parts_layout import LAYOUT_JS
from parts_pics import PICS_JS
from parts_game import GAME_JS
from parts_quest import QUEST_JS
from parts_quiz import QUIZ_JS
from parts_calc import CALC_JS
from parts_board import BOARD_JS
from parts_3phase import PHASE3_JS
from parts_board2 import BOARD2_JS
from parts_board3 import BOARD3_JS
from parts_board4 import BOARD4_JS
from parts_board_touch import BOARD_TOUCH_JS
from parts_offline import HEAD_OFFLINE, OFFLINE_JS, offline_files
from parts_utils_export import UTILS_EXPORT_JS


def main():
    print("Assembling Labenergy HTML application...")

    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>Labenergy — 3D лаборатория и тренажёр электрика</title>
<meta name="description" content="Labenergy — интерактивный 3D-тренажёр электрика: конструктор схем с симуляцией, 3D-анатомия аппаратов, опыты в цепи, задания «найди ошибку», расчёт кабеля и тест.">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Crect x='4' y='4' width='92' height='92' rx='22' fill='%233aa6a0' stroke='%23142a30' stroke-width='8'/%3E%3Cpath d='M50 15a23 23 0 0 0-13 42v10h26V57a23 23 0 0 0-13-42z' fill='%23ffc52e' stroke='%23142a30' stroke-width='7' stroke-linejoin='round'/%3E%3Cpath d='M38 68h24v15H38z' fill='%23fff' stroke='%23142a30' stroke-width='7' stroke-linejoin='round'/%3E%3C/svg%3E">
{FONTS_HEAD}
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.css">
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.js"></script>
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/contrib/auto-render.min.js" onload="window.renderMath&&renderMath()"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js" onerror="var s=document.createElement('script');s.src='https://unpkg.com/three@0.128.0/examples/js/controls/OrbitControls.js';document.head.appendChild(s)"></script>
{HEAD_OFFLINE}
<style>
{CSS_CONTENT}
{GAME_CSS}
</style>
</head>
<body>
{HTML_BODY}

<script>
{UTILS_EXPORT_JS}

{DEFS_JS}

{DEFS2_JS}

{SIM_JS}

{MODELS_JS}

{MODELS2_JS}

{MODELS3_JS}

{WORKBENCH_JS}

{ANATOMY_JS}

{PRACTICE_JS}

{ANATOMY2_JS}

{ENGINE_JS}

{UI_JS}

{UI2_JS}

{QUIZ_JS}

{CALC_JS}

{BOARD_JS}

{PHASE3_JS}

{BOARD2_JS}

{BOARD3_JS}

{BOARD4_JS}

{PICS_JS}

{GAME_JS}

{QUEST_JS}

{LAYOUT_JS}

{BOARD_TOUCH_JS}

// Run application
initApp();
{OFFLINE_JS}</script>
</body>
</html>
"""

    here = os.path.dirname(os.path.abspath(__file__))
    for name in ("index.html", "Qwen_html_20260915_wj1y57rwg.html"):
        out_path = os.path.join(here, name)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"Successfully generated: {out_path} ({os.path.getsize(out_path)} bytes)")
    for name, text in offline_files(html).items():
        with open(os.path.join(here, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print(f"Successfully generated: {name}")


if __name__ == "__main__":
    main()
