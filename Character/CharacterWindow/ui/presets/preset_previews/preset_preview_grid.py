# ui/presets/preset_previews/preset_preview_grid.py
# Vertical scrollable list of preset previews (shopping catalog pattern)

import os
from pathlib import Path

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QGridLayout, QScrollArea, QLabel, QMenu, QAction, QInputDialog
from PyQt5.QtCore import Qt, pyqtSignal, QPropertyAnimation, QEasingCurve, QSize
from PyQt5.QtGui import QPixmap, QColor, QPainter, QPen


class PresetPreviewWidget(QWidget):
    """
    A single clickable preset preview with rounded rectangle.
    Shows thumbnail with no label (tooltip only).
    Enlarges slightly on hover.
    """

    clicked = pyqtSignal(str)  # Emits preset name
    rename_requested = pyqtSignal(str)  # Emits preset name to rename
    resize_requested = pyqtSignal(str)  # Emits preset name to resize

    def __init__(self, preset_name: str, thumbnail_path: Path, parent=None):
        super().__init__(parent)

        self.preset_name = preset_name
        self.thumbnail_path = thumbnail_path
        self.is_hovered = False

        # Fixed square/rectangular dimensions for grid layout
        # Thumbnail fills entire clickable area
        self.base_width = 150
        self.base_height = 180  # Slightly taller for vertical presets
        self.hover_scale = 1.05  # Slight scale on hover

        self.setFixedSize(self.base_width, self.base_height)

        # Tooltip shows preset name
        self.setToolTip(preset_name)
        self.setCursor(Qt.PointingHandCursor)

        # Load thumbnail
        if thumbnail_path.exists():
            self.pixmap = QPixmap(str(thumbnail_path))
        else:
            # Create placeholder
            self.pixmap = QPixmap(120, 120)
            self.pixmap.fill(QColor(60, 60, 60))
            painter = QPainter(self.pixmap)
            painter.setPen(QPen(QColor(100, 100, 100), 2))
            painter.drawRect(4, 4, 112, 112)
            painter.end()

    def enterEvent(self, event):
        """Handle mouse enter - show hover state."""
        self.is_hovered = True
        self.update()

    def leaveEvent(self, event):
        """Handle mouse leave - remove hover state."""
        self.is_hovered = False
        self.update()

    def mousePressEvent(self, event):
        """Handle click."""
        print(f"[PresetPreviewWidget] Mouse press on preset: {self.preset_name}")
        if event.button() == Qt.LeftButton:
            print(f"[PresetPreviewWidget] Emitting clicked signal for: {self.preset_name}")
            self.clicked.emit(self.preset_name)
        elif event.button() == Qt.RightButton:
            print(f"[PresetPreviewWidget] Right-click detected, showing context menu")
            self._show_context_menu(event.globalPos())

    def _show_context_menu(self, pos):
        """Show context menu with rename and resize options."""
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #2a2a2a;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 4px;
            }
            QMenu::item {
                color: #cccccc;
                padding: 6px 20px;
                border-radius: 3px;
            }
            QMenu::item:selected {
                background-color: #5a9fd4;
                color: white;
            }
        """)

        # Rename action
        rename_action = QAction("Rename", self)
        rename_action.triggered.connect(lambda: self.rename_requested.emit(self.preset_name))
        menu.addAction(rename_action)

        # Resize action
        resize_action = QAction("Resize", self)
        resize_action.triggered.connect(lambda: self.resize_requested.emit(self.preset_name))
        menu.addAction(resize_action)

        # Show menu
        menu.exec_(pos)

    def paintEvent(self, event):
        """Custom paint with thumbnail filling entire area."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Dark gray background (spec requirement)
        bg_color = QColor(42, 42, 42)  # Dark gray
        painter.fillRect(self.rect(), bg_color)

        # Draw thumbnail filling entire area
        if self.pixmap:
            # Scale thumbnail to fill entire widget while maintaining aspect ratio
            scaled_pixmap = self.pixmap.scaled(
                self.width(),
                self.height(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )

            # Center the pixmap
            x = (self.width() - scaled_pixmap.width()) // 2
            y = (self.height() - scaled_pixmap.height()) // 2

            painter.drawPixmap(x, y, scaled_pixmap)

        # Draw border (highlight on hover)
        if self.is_hovered:
            border_color = QColor(90, 159, 212)  # #5a9fd4
            border_width = 3
        else:
            border_color = QColor(58, 58, 58)
            border_width = 2

        painter.setPen(QPen(border_color, border_width))
        painter.setBrush(Qt.NoBrush)
        painter.drawRect(self.rect().adjusted(1, 1, -1, -1))


class PresetPreviewGrid(QWidget):
    """
    Scrollable vertical list of preset previews.
    Matches shopping/catalog preview list pattern.
    """

    # Emits (category_name, preset_name) when preview is clicked
    preview_clicked = pyqtSignal(str, str)
    rename_requested = pyqtSignal(str, str)  # (category_name, preset_name)
    resize_requested = pyqtSignal(str, str)  # (category_name, preset_name)

    def __init__(self, category_name: str, category_folder: Path,
                 card_clicked_callback=None, parent=None):
        super().__init__(parent)

        self.category_name = category_name
        self.category_folder = category_folder
        self.card_clicked_callback = card_clicked_callback

        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        self.setLayout(main_layout)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #1e1e1e;
            }
            QScrollBar:vertical {
                background-color: #2a2a2a;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #505050;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #606060;
            }
        """)

        # Container widget for grid layout (3 per row)
        self.container = QWidget()
        self.grid_layout = QGridLayout()
        self.grid_layout.setContentsMargins(8, 8, 8, 8)
        self.grid_layout.setSpacing(12)
        self.grid_layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.container.setLayout(self.grid_layout)
        self.container.setStyleSheet("background-color: #1e1e1e;")

        scroll.setWidget(self.container)
        main_layout.addWidget(scroll)

        # Load preset previews
        self._load_preset_previews()

    def _load_preset_previews(self):
        """Scan category folder and create preview widgets."""
        print(f"[PresetPreviewGrid] Loading previews for category: {self.category_name}")
        print(f"[PresetPreviewGrid] Category folder: {self.category_folder}")

        if not self.category_folder.exists():
            print(f"[PresetPreviewGrid] Category folder does not exist")
            self._show_empty_message()
            return

        # Find all preset folders
        preset_folders = sorted([
            f for f in os.listdir(self.category_folder)
            if (self.category_folder / f).is_dir()
        ])

        print(f"[PresetPreviewGrid] Found {len(preset_folders)} preset folders: {preset_folders}")

        if not preset_folders:
            print(f"[PresetPreviewGrid] No preset folders found")
            self._show_empty_message()
            return

        # Create preview widget for each preset (3 per row)
        row = 0
        col = 0
        for preset_name in preset_folders:
            preset_folder = self.category_folder / preset_name
            thumbnail_path = preset_folder / f"{preset_name}.png"

            print(f"[PresetPreviewGrid] Creating preview for: {preset_name}")
            print(f"[PresetPreviewGrid] Thumbnail path: {thumbnail_path}")

            # Create preview widget
            preview = PresetPreviewWidget(preset_name, thumbnail_path)
            preview.clicked.connect(
                lambda name=preset_name: self._handle_preview_clicked(name)
            )
            preview.rename_requested.connect(
                lambda name=preset_name: self._handle_rename_requested(name)
            )
            preview.resize_requested.connect(
                lambda name=preset_name: self._handle_resize_requested(name)
            )

            # Add to grid (3 columns)
            self.grid_layout.addWidget(preview, row, col)
            col += 1
            if col >= 3:  # 3 per row
                col = 0
                row += 1

        print(f"[PresetPreviewGrid] Finished loading {len(preset_folders)} previews")

    def _handle_preview_clicked(self, preset_name: str):
        """Handle preview click - emit signal and call callback if provided."""
        print(f"[PresetPreviewGrid] Preview clicked: {preset_name}")
        print(f"[PresetPreviewGrid] Category: {self.category_name}")
        print(f"[PresetPreviewGrid] Emitting signal with: ({self.category_name}, {preset_name})")

        # Emit signal
        self.preview_clicked.emit(self.category_name, preset_name)

        # Call callback if provided
        if callable(self.card_clicked_callback):
            print(f"[PresetPreviewGrid] Calling callback with: ({self.category_name}, {preset_name})")
            self.card_clicked_callback(self.category_name, preset_name)
        else:
            print(f"[PresetPreviewGrid] No callback registered")

    def _handle_rename_requested(self, preset_name: str):
        """Handle rename request - emit signal."""
        print(f"[PresetPreviewGrid] Rename requested for: {preset_name}")
        self.rename_requested.emit(self.category_name, preset_name)

    def _handle_resize_requested(self, preset_name: str):
        """Handle resize request - emit signal."""
        print(f"[PresetPreviewGrid] Resize requested for: {preset_name}")
        self.resize_requested.emit(self.category_name, preset_name)

    def _show_empty_message(self):
        """Display message when no presets are available."""
        empty_label = QLabel("No presets in this category yet")
        empty_label.setAlignment(Qt.AlignCenter)
        empty_label.setStyleSheet("""
            QLabel {
                color: #888888;
                font-size: 14px;
                padding: 40px;
            }
        """)
        self.grid_layout.addWidget(empty_label, 0, 0, 1, 3)  # Span all 3 columns
