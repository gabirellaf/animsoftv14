"""
AnimSoft v14 – Scene Building
Path Utilities

Purpose:
- Centralized path resolution
- Prevent fragile relative paths
- Prepare for project-based asset and scene storage
"""

from __future__ import annotations

from pathlib import Path


def _find_animsoft_root(start: Path) -> Path:
    """
    Walks upward from a starting path to find the animsoftv14 root.
    """
    current = start.resolve()
    for parent in [current, *current.parents]:
        if parent.name == "animsoftv14":
            return parent
    raise RuntimeError("Could not locate animsoftv14 root directory.")


# ------------------------------------------------------------------
# Roots
# ------------------------------------------------------------------

THIS_FILE = Path(__file__).resolve()
SCENE_BUILDING_ROOT = THIS_FILE.parents[2]
ANIMSOFT_ROOT = _find_animsoft_root(THIS_FILE)

# ------------------------------------------------------------------
# Scene Building paths
# ------------------------------------------------------------------

SCENE_BUILDING_WINDOW = SCENE_BUILDING_ROOT / "Scene_Building_Window"
UI_ROOT = SCENE_BUILDING_WINDOW / "UI"
VIEWPORT_ROOT = SCENE_BUILDING_WINDOW / "Viewport_Engine"
STATE_ROOT = SCENE_BUILDING_WINDOW / "State"

# ------------------------------------------------------------------
# Assets & saves (future)
# ------------------------------------------------------------------

PROJECTS_ROOT = ANIMSOFT_ROOT / "Projects"
SCENES_ROOT = PROJECTS_ROOT / "Scenes"
ASSETS_ROOT = PROJECTS_ROOT / "Assets"

# Ensure directories exist (safe no-op if they already do)
for p in (PROJECTS_ROOT, SCENES_ROOT, ASSETS_ROOT):
    p.mkdir(parents=True, exist_ok=True)

