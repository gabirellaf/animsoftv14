"""
AnimSoft v14 – Scene Building
Icon Registry

Purpose:
- Central registry for UI icon paths
- Prevents hardcoded paths inside widgets
- Enables easy theming and icon replacement later
"""

from __future__ import annotations

from pathlib import Path


class IconPaths:
    """
    Base icon path definitions.
    """

    # Root icons directory (relative to this file)
    ROOT = Path(__file__).resolve().parent / "icons"

    # ------------------------------------------------------------------
    # Toolbar icons (future)
    # ------------------------------------------------------------------
    SAVE = ROOT / "save.svg"
    UNDO = ROOT / "undo.svg"
    REDO = ROOT / "redo.svg"
    IMPORT = ROOT / "import.svg"
    EXPORT = ROOT / "export.svg"

    # ------------------------------------------------------------------
    # Panel / navigation icons (future)
    # ------------------------------------------------------------------
    COLLAPSE_LEFT = ROOT / "collapse_left.svg"
    COLLAPSE_RIGHT = ROOT / "collapse_right.svg"

    TAB_GENERIC = ROOT / "tab_generic.svg"

    # ------------------------------------------------------------------
    # Viewport / scene icons (future)
    # ------------------------------------------------------------------
    GRID = ROOT / "grid.svg"
    CAMERA = ROOT / "camera.svg"
    LIGHT = ROOT / "light.svg"
    WATER = ROOT / "water.svg"
    TERRAIN = ROOT / "terrain.svg"

