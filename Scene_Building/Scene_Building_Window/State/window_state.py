"""
AnimSoft v14 – Scene Building
Window State

Purpose:
- Centralized storage for window UI state
- Keeps widgets stateless and reusable
- Prepares for save/restore of layouts later
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SceneBuildingWindowState:
    """
    Stores the mutable UI state for the Scene Building window.
    """

    # Panels
    left_panel_collapsed: bool = False
    left_panel_active_tab: int = 0

    # View / layout
    viewport_zoom: float = 1.0
    viewport_pan_x: float = 0.0
    viewport_pan_y: float = 0.0

    # Future flags
    show_grid: bool = True
    show_helpers: bool = True

