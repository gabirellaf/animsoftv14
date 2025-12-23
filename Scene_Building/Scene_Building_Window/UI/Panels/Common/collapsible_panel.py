"""
AnimSoft v14 – Scene Building
Collapsible Panel (Common)

Purpose:
- Reusable base class for any collapsible panel
- Handles width changes and collapsed state
- Does NOT define UI content
"""

from __future__ import annotations

from PyQt5.QtWidgets import QFrame, QSizePolicy


class CollapsiblePanel(QFrame):
    """
    Base class for collapsible panels.

    This class only manages:
    - collapsed vs expanded state
    - width changes

    Animation, headers, and content are handled elsewhere.
    """

    def __init__(
        self,
        expanded_width: int = 300,
        collapsed_width: int = 40,
        parent=None,
    ) -> None:
        super().__init__(parent)

        self._expanded_width = expanded_width
        self._collapsed_width = collapsed_width
        self._collapsed = False

        self.setFixedWidth(self._expanded_width)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)

    # ------------------------------------------------------
    # State
    # ------------------------------------------------------

    def is_collapsed(self) -> bool:
        return self._collapsed

    # ------------------------------------------------------
    # Actions
    # ------------------------------------------------------

    def collapse(self) -> None:
        if self._collapsed:
            return
        self._collapsed = True
        self.setFixedWidth(self._collapsed_width)

    def expand(self) -> None:
        if not self._collapsed:
            return
        self._collapsed = False
        self.setFixedWidth(self._expanded_width)

    def toggle(self) -> None:
        if self._collapsed:
            self.expand()
        else:
            self.collapse()

