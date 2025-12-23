# ui/presets/preset_cards/preset_card_panel.py
# Expanded preset card view (shopping site product page pattern)

from pathlib import Path

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QMenu
)
from PyQt5.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtSignal
from PyQt5.QtGui import QPixmap, QColor, QPainter, QPen


class PartIconWidget(QWidget):
    """
    A single clickable part icon with hover effect.
    Shows thumbnail with tooltip only (no label).
    """

    def __init__(self, part_entry: dict, icon_path: Path,
                 click_callback=None, parent=None):
        super().__init__(parent)

        self.part_entry = part_entry
        self.part_name = part_entry.get("part_name", "Unknown")
        self.click_callback = click_callback
        self.is_hovered = False

        # Icon size
        self.base_size = 150
        self.setFixedSize(self.base_size, self.base_size)

        # Tooltip shows part name
        self.setToolTip(self.part_name)
        self.setCursor(Qt.PointingHandCursor)

        # Load icon/thumbnail
        if icon_path and icon_path.exists():
            self.pixmap = QPixmap(str(icon_path))
        else:
            # Create placeholder
            self.pixmap = QPixmap(120, 120)
            self.pixmap.fill(QColor(60, 60, 60))
            painter = QPainter(self.pixmap)
            painter.setPen(QPen(QColor(100, 100, 100), 2))
            painter.drawRect(4, 4, 112, 112)
            painter.end()

    def enterEvent(self, event):
        """Handle mouse enter - show hover effect."""
        self.is_hovered = True
        self.update()

    def leaveEvent(self, event):
        """Handle mouse leave - remove hover effect."""
        self.is_hovered = False
        self.update()

    def mousePressEvent(self, event):
        """Handle click."""
        if event.button() == Qt.LeftButton and callable(self.click_callback):
            self.click_callback(self.part_entry)

    def paintEvent(self, event):
        """Custom paint with square border and hover effect."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Draw background square
        if self.is_hovered:
            bg_color = QColor(42, 42, 42)
            border_color = QColor(90, 159, 212)  # #5a9fd4
            border_width = 3
        else:
            bg_color = QColor(37, 37, 37)  # #252525
            border_color = QColor(58, 58, 58)
            border_width = 2

        painter.setBrush(bg_color)
        painter.setPen(QPen(border_color, border_width))
        painter.drawRect(self.rect().adjusted(2, 2, -2, -2))

        # Draw thumbnail centered
        if self.pixmap:
            scaled_pixmap = self.pixmap.scaled(
                self.width() - 20,
                self.height() - 20,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )

            x = (self.width() - scaled_pixmap.width()) // 2
            y = (self.height() - scaled_pixmap.height()) // 2

            painter.drawPixmap(x, y, scaled_pixmap)


class PresetCardPanel(QWidget):
    """
    Expanded card view showing all parts of a preset.
    Product-page-like view with back navigation.

    Layout:
    - Top bar: back arrow + category/preset name + 3-dot menu
    - Scrollable area: vertically auto-spaced part icons
    - Bottom: "Add Preset to Viewport" button
    """

    # Signals
    back_clicked = pyqtSignal()
    part_clicked = pyqtSignal(str, dict)  # (preset_name, part_entry)
    add_preset_clicked = pyqtSignal(str, dict)  # (preset_name, preset_data)
    edit_clicked = pyqtSignal(str, dict)  # (preset_name, preset_data)
    delete_clicked = pyqtSignal(str)  # (preset_name)

    def __init__(self,
                 category_name: str,
                 preset_name: str,
                 preset_data: dict,
                 preset_folder=None,
                 parent=None):
        super().__init__(parent)

        self.category_name = category_name
        self.preset_name = preset_name
        self.preset_data = preset_data
        self.preset_folder = preset_folder
        self.parts = preset_data.get("parts", [])

        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(12)
        self.setLayout(main_layout)
        self.setStyleSheet("background-color: #252525;")

        # ===============================================================
        # TOP BAR: Back arrow + Category/Preset name + 3-dot menu
        # ===============================================================
        top_bar = QHBoxLayout()
        top_bar.setSpacing(12)

        # Back button
        back_btn = QPushButton("←")
        back_btn.setFixedSize(36, 36)
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #404040;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #505050;
            }
        """)
        back_btn.clicked.connect(self._handle_back)
        top_bar.addWidget(back_btn)

        # Breadcrumb: Category and Preset name
        breadcrumb_label = QLabel(f"{category_name.capitalize()}  •  {preset_name}")
        breadcrumb_label.setStyleSheet("""
            color: white;
            font-size: 16px;
            font-weight: bold;
        """)
        top_bar.addWidget(breadcrumb_label)

        top_bar.addStretch()

        # 3-dot menu button (only for custom presets)
        if category_name == "custom":
            self.menu_btn = QPushButton("⋮")
            self.menu_btn.setFixedSize(36, 36)
            self.menu_btn.setStyleSheet("""
                QPushButton {
                    background-color: #404040;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    font-size: 20px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #505050;
                }
            """)
            self.menu_btn.clicked.connect(self._show_context_menu)
            top_bar.addWidget(self.menu_btn)

        main_layout.addLayout(top_bar)

        # ===============================================================
        # MIDDLE: Scrollable vertically stacked part icons
        # ===============================================================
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

        # Container for parts
        parts_container = QWidget()
        parts_layout = QVBoxLayout()
        parts_layout.setContentsMargins(16, 16, 16, 16)
        parts_layout.setSpacing(24)  # Auto-spacing between parts
        parts_layout.setAlignment(Qt.AlignTop | Qt.AlignHCenter)
        parts_container.setLayout(parts_layout)
        parts_container.setStyleSheet("background-color: #1e1e1e;")

        # Add part icons
        # Use provided absolute path, or fall back to relative path
        if self.preset_folder:
            preset_folder = self.preset_folder
        else:
            preset_folder = Path("presets") / category_name / preset_name

        for part in self.parts:
            part_name = part.get("part_name", "Unknown")
            icon_file = part.get("icon_file", "")
            icon_path = preset_folder / icon_file if icon_file else None

            # Create part icon widget
            part_icon = PartIconWidget(
                part_entry=part,
                icon_path=icon_path,
                click_callback=lambda p=part: self._handle_part_click(p)
            )

            parts_layout.addWidget(part_icon, alignment=Qt.AlignCenter)

        scroll.setWidget(parts_container)
        main_layout.addWidget(scroll, stretch=1)

        # ===============================================================
        # BOTTOM: Add Preset to Viewport button
        # ===============================================================
        add_btn = QPushButton("Add Preset to Viewport")
        add_btn.setFixedHeight(44)
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #5a9fd4;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #6aafea;
            }
            QPushButton:pressed {
                background-color: #4a8fc4;
            }
        """)
        add_btn.clicked.connect(self._handle_add_preset)
        main_layout.addWidget(add_btn)

    # ===================================================================
    # CALLBACK HANDLERS
    # ===================================================================

    def _handle_back(self):
        """Handle back arrow click."""
        self.back_clicked.emit()

    def _handle_part_click(self, part_entry: dict):
        """Handle clicking a part icon - load single part."""
        self.part_clicked.emit(self.preset_name, part_entry)

    def _handle_add_preset(self):
        """Handle Add Preset button - load full preset."""
        self.add_preset_clicked.emit(self.preset_name, self.preset_data)

    def _show_context_menu(self):
        """Show context menu with Edit/Delete options."""
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #2a2a2a;
                color: white;
                border: 1px solid #404040;
                padding: 4px;
            }
            QMenu::item {
                padding: 8px 24px;
                background-color: transparent;
            }
            QMenu::item:selected {
                background-color: #5a9fd4;
            }
        """)

        edit_action = menu.addAction("Edit Preset")
        delete_action = menu.addAction("Delete Preset")

        # Show menu at button position
        action = menu.exec_(self.menu_btn.mapToGlobal(self.menu_btn.rect().bottomLeft()))

        if action == edit_action:
            self._handle_edit()
        elif action == delete_action:
            self._handle_delete()

    def _handle_edit(self):
        """Handle edit preset - open preset for editing."""
        self.edit_clicked.emit(self.preset_name, self.preset_data)

    def _handle_delete(self):
        """Handle delete preset."""
        self.delete_clicked.emit(self.preset_name)
