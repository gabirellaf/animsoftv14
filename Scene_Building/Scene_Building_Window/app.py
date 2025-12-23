"""
AnimSoft v14 – Scene Building
Standalone runner for the Scene Building window.

This file:
- Fixes sys.path so imports work from anywhere
- Loads the global QSS theme
- Launches the Scene Building window
"""

from __future__ import annotations

import os
import sys
from pathlib import Path


def _ensure_repo_root_on_syspath() -> None:
    """
    Ensure the repository root is on sys.path so that
    `animsoftv14.*` imports resolve correctly.

    This allows running the file directly.
    """
    this_file = Path(__file__).resolve()

    # app.py
    # └─ Scene_Building_Window
    #    └─ Scene_Building
    #       └─ animsoftv14
    #          └─ REPO ROOT
    repo_root = this_file.parents[3]

    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))


def _load_qss() -> str:
    """
    Load the Scene Building QSS stylesheet if it exists.
    """
    this_file = Path(__file__).resolve()
    qss_path = this_file.parent / "UI" / "Theme" / "styles.qss"

    if qss_path.exists():
        return qss_path.read_text(encoding="utf-8")

    return ""


def main() -> int:
    _ensure_repo_root_on_syspath()

    # High-DPI safety
    os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")

    from PyQt5.QtWidgets import QApplication
    from animsoftv14.Scene_Building.Scene_Building_Window.scene_building_window import (
        SceneBuildingWindow,
    )

    app = QApplication(sys.argv)
    app.setStyleSheet(_load_qss())

    window = SceneBuildingWindow()
    window.show()

    return app.exec_()


if __name__ == "__main__":
    raise SystemExit(main())

