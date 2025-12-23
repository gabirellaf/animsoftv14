"""
AnimSoft v14 – Scene Building
Toolbar Actions Registry

Purpose:
- Central place to define toolbar actions
- Keeps logic OUT of UI widgets
- Allows reuse across windows, shortcuts, menus, and toolbars
- No behavior implemented yet
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Optional


@dataclass
class ToolbarAction:
    """
    Represents a single toolbar action.

    This is intentionally minimal for now.
    Behavior, shortcuts, icons, and enable/disable logic
    will be layered in later.
    """
    action_id: str
    callback: Optional[Callable[[], None]] = None


class ToolbarActionRegistry:
    """
    Stores and manages toolbar actions for Scene Building.
    """

    def __init__(self) -> None:
        self._actions: dict[str, ToolbarAction] = {}

    def register(self, action: ToolbarAction) -> None:
        self._actions[action.action_id] = action

    def get(self, action_id: str) -> Optional[ToolbarAction]:
        return self._actions.get(action_id)

    def clear(self) -> None:
        self._actions.clear()

