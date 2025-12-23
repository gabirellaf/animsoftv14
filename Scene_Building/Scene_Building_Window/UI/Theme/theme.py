"""
AnimSoft v14 – Scene Building
Theme System

Purpose:
- Central source of truth for colors, spacing, and sizing
- Keeps UI consistent across windows and panels
- Decouples visual language from widget implementation
"""

from __future__ import annotations


class Colors:
    """
    Core color palette.
    Soft, modern, readable, and calm.
    """

    # Backgrounds
    WINDOW_BG = "#ffffff"
    PANEL_BG = "#ffffff"
    SUBPANEL_BG = "#f7f9fc"
    VIEWPORT_SKY = "#cfe9ff"

    # Borders / dividers
    BORDER_LIGHT = "#d6dde8"
    BORDER_SOFT = "#e6ebf2"

    # Buttons
    BUTTON_BG = "#eef2f8"
    BUTTON_HOVER = "#e2e8f3"
    BUTTON_ACTIVE = "#d6deea"

    # Accents (used sparingly later)
    ACCENT_PRIMARY = "#5aa9ff"
    ACCENT_SECONDARY = "#9fc7ff"

    # Text (future)
    TEXT_PRIMARY = "#1f2933"
    TEXT_SECONDARY = "#4b5563"
    TEXT_MUTED = "#9aa5b1"


class Spacing:
    """
    Standard spacing units.
    """

    XS = 4
    SM = 8
    MD = 12
    LG = 16
    XL = 24


class Radius:
    """
    Corner radius values.
    """

    SM = 6
    MD = 8
    LG = 10
    XL = 14


class Sizes:
    """
    Standard UI element sizes.
    """

    MINI_TOOLBAR_HEIGHT = 36
    MAIN_TOOLBAR_HEIGHT = 64
    PANEL_HEADER_HEIGHT = 40
    TAB_STRIP_HEIGHT = 44

    LEFT_PANEL_WIDTH = 300
    LEFT_PANEL_COLLAPSED_WIDTH = 40

    SPLITTER_WIDTH = 6

