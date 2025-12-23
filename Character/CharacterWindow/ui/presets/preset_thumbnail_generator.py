# ui/presets/preset_thumbnail_generator.py
# Generates composite preset thumbnails from part icons

from pathlib import Path
from PyQt5.QtGui import QPixmap, QPainter, QColor, QPen
from PyQt5.QtCore import Qt


class PresetThumbnailGenerator:
    """
    Generates a composite thumbnail for a preset by vertically stacking
    all part icons with auto-spacing.

    This creates a clean 2D collage of the preset parts, matching the
    vertical layout shown in the preset creator.
    """

    def __init__(self, thumbnail_width=400, thumbnail_height=800):
        """
        Initialize generator with thumbnail dimensions.

        Args:
            thumbnail_width: Width of generated thumbnail (default 400)
            thumbnail_height: Height of generated thumbnail (default 800)
        """
        self.thumbnail_width = thumbnail_width
        self.thumbnail_height = thumbnail_height
        self.max_icon_width = 120  # Max width for individual part icons
        self.background_color = QColor(42, 42, 42)  # #2a2a2a

    def generate_thumbnail(self, preset_folder: Path, preset_data: dict) -> Path:
        """
        Generate a composite thumbnail from all part icons in the preset.

        Args:
            preset_folder: Path to the preset folder containing part icons
            preset_data: Preset metadata dict containing:
                {
                    "preset_name": str,
                    "parts": [
                        {
                            "part_name": str,
                            "icon_file": str,
                            ...
                        },
                        ...
                    ]
                }

        Returns:
            Path to the saved thumbnail image
        """
        preset_name = preset_data.get("preset_name", "unknown")
        parts = preset_data.get("parts", [])

        # Create blank canvas
        thumbnail = QPixmap(self.thumbnail_width, self.thumbnail_height)
        thumbnail.fill(self.background_color)

        if not parts:
            # If no parts, save empty thumbnail
            thumbnail_path = preset_folder / f"{preset_name}.png"
            thumbnail.save(str(thumbnail_path))
            return thumbnail_path

        # Load all part icons
        part_pixmaps = []
        for part in parts:
            icon_file = part.get("icon_file", "")
            if icon_file:
                icon_path = preset_folder / icon_file
                if icon_path.exists():
                    pixmap = QPixmap(str(icon_path))
                    if not pixmap.isNull():
                        part_pixmaps.append(pixmap)

        if not part_pixmaps:
            # If no valid icons found, save empty thumbnail
            thumbnail_path = preset_folder / f"{preset_name}.png"
            thumbnail.save(str(thumbnail_path))
            return thumbnail_path

        # Scale icons to max width while preserving aspect ratio
        scaled_pixmaps = []
        for pixmap in part_pixmaps:
            if pixmap.width() > self.max_icon_width:
                scaled = pixmap.scaledToWidth(
                    self.max_icon_width,
                    Qt.SmoothTransformation
                )
            else:
                scaled = pixmap
            scaled_pixmaps.append(scaled)

        # Calculate total height needed and spacing
        total_icon_height = sum(p.height() for p in scaled_pixmaps)
        num_icons = len(scaled_pixmaps)

        # Calculate spacing to distribute icons evenly
        if num_icons > 1:
            available_space = self.thumbnail_height - total_icon_height
            spacing = available_space / (num_icons + 1)  # +1 for top and bottom margins
        else:
            spacing = (self.thumbnail_height - total_icon_height) / 2

        # Draw icons on canvas
        painter = QPainter(thumbnail)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)

        current_y = spacing

        for pixmap in scaled_pixmaps:
            # Center horizontally
            x = (self.thumbnail_width - pixmap.width()) // 2

            # Draw the icon
            painter.drawPixmap(int(x), int(current_y), pixmap)

            # Move to next position
            current_y += pixmap.height() + spacing

        painter.end()

        # Save thumbnail
        thumbnail_path = preset_folder / f"{preset_name}.png"
        thumbnail.save(str(thumbnail_path))

        print(f"[PresetThumbnailGenerator] Generated thumbnail: {thumbnail_path}")
        print(f"  - Size: {self.thumbnail_width}x{self.thumbnail_height}")
        print(f"  - Parts: {len(scaled_pixmaps)}")

        return thumbnail_path

    def generate_placeholder_thumbnail(self, preset_folder: Path, preset_name: str) -> Path:
        """
        Generate a simple placeholder thumbnail when no parts are available.

        Args:
            preset_folder: Path to the preset folder
            preset_name: Name of the preset

        Returns:
            Path to the saved thumbnail image
        """
        thumbnail = QPixmap(self.thumbnail_width, self.thumbnail_height)
        thumbnail.fill(self.background_color)

        painter = QPainter(thumbnail)
        painter.setPen(QPen(QColor(100, 100, 100), 2))

        # Draw border
        margin = 20
        painter.drawRect(
            margin,
            margin,
            self.thumbnail_width - 2 * margin,
            self.thumbnail_height - 2 * margin
        )

        # Draw text
        painter.setPen(QColor(150, 150, 150))
        painter.drawText(
            thumbnail.rect(),
            Qt.AlignCenter,
            f"{preset_name}\n(Empty Preset)"
        )

        painter.end()

        # Save thumbnail
        thumbnail_path = preset_folder / f"{preset_name}.png"
        thumbnail.save(str(thumbnail_path))

        return thumbnail_path
