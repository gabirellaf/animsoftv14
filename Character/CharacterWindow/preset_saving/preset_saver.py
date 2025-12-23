# preset_saver.py
# Handles saving preset parts and full presets for AnimSoft.

import os
import json
from pathlib import Path
from typing import Dict, Any, List

from PyQt5.QtGui import QPixmap, QColor, QPainter

# Import thumbnail generators
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from ui.presets.preset_thumbnail_generator import PresetThumbnailGenerator
from utils.preset_3d_thumbnail_generator import generate_preset_3d_thumbnail
from utils.silhouette_thumbnail_generator import generate_silhouette_thumbnail


class PresetSaver:
    """
    Responsible for saving:
        - preset parts (.preset + .mesh)
        - full presets (collection of parts)
    Uses a simple directory structure:
        presets/<preset_name>/<files>
    """

    def __init__(self, base_path="presets"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(exist_ok=True)

    # ----------------------------------------------------------------------
    # INTERNAL UTILITIES
    # ----------------------------------------------------------------------

    def _ensure_preset_folder(self, preset_name: str) -> Path:
        """
        Ensures the folder:
            presets/<preset_name>/
        exists before saving files into it.
        """
        folder = self.base_path / preset_name
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    def _write_json(self, filepath: Path, data: Dict[str, Any]):
        """Writes JSON metadata with indentation."""
        with open(filepath, "w") as f:
            json.dump(data, f, indent=4)

    def _save_placeholder_icon(self, filepath: Path, size=128):
        """
        Saves a simple placeholder square icon.
        (Will be replaced later with real mesh snapshots.)
        """
        pix = QPixmap(size, size)
        pix.fill(QColor(100, 100, 100))

        painter = QPainter(pix)
        painter.setPen(QColor(200, 200, 200))
        painter.drawRect(4, 4, size - 8, size - 8)
        painter.end()

        pix.save(str(filepath))

    # ----------------------------------------------------------------------
    # SAVE PART
    # ----------------------------------------------------------------------

    def save_preset_part(self, mesh_data: Dict[str, Any], part_name: str, preset_name: str) -> Dict[str, str]:
        """
        Saves:
            <part_name>.<preset_name>.preset
            <part_name>.<preset_name>.mesh
            <part_name>.<preset_name>.png (placeholder icon)

        mesh_data is a dictionary containing:
            - vertices: List[List[float]]
            - indices: List[int]
            - normals: List[List[float]]  (optional)
        """

        # Ensure folder exists
        folder = self._ensure_preset_folder(preset_name)

        # Construct file paths
        base_filename = f"{part_name}.{preset_name}"

        preset_path = folder / f"{base_filename}.preset"
        mesh_path = folder / f"{base_filename}.mesh"
        icon_path = folder / f"{base_filename}.png"

        # ------------------------------------------------------------------
        # Save mesh file (raw JSON mesh for now)
        # ------------------------------------------------------------------
        mesh_json = {
            "vertices": mesh_data.get("vertices", []),
            "indices": mesh_data.get("indices", []),
            "normals": mesh_data.get("normals", [])
        }

        self._write_json(mesh_path, mesh_json)

        # ------------------------------------------------------------------
        # Save placeholder icon
        # ------------------------------------------------------------------
        self._save_placeholder_icon(icon_path)

        # ------------------------------------------------------------------
        # Save preset part metadata
        # ------------------------------------------------------------------
        preset_metadata = {
            "part_name": part_name,
            "preset_name": preset_name,
            "mesh_file": mesh_path.name,
            "icon_file": icon_path.name,
            "version": 1
        }

        self._write_json(preset_path, preset_metadata)

        print(f"[PresetSaver] Saved preset part: {preset_path}")
        return {
            "preset_file": str(preset_path),
            "mesh_file": str(mesh_path),
            "icon_file": str(icon_path)
        }

    # ----------------------------------------------------------------------
    # SAVE STANDALONE PART (NEW SPEC - Self-contained mesh files)
    # ----------------------------------------------------------------------

    def save_standalone_part(self, part_data: Dict[str, Any]) -> Dict[str, str]:
        """
        Saves a standalone .mesh file with all data baked in (like primitives).

        Saves to: presets/custom/{part_name}.mesh
                  presets/custom/{part_name}.png (2D silhouette thumbnail)

        part_data contains:
            - mesh: {"vertices": [], "indices": [], "normals": []}
            - default_position: [x, y, z]
            - default_rotation: [x, y, z]
            - default_scale: [x, y, z]
            - color: [r, g, b, a]
            - part_name: str
        """

        part_name = part_data.get("part_name", "untitled")

        # Ensure custom folder exists
        custom_folder = self.base_path / "custom"
        custom_folder.mkdir(parents=True, exist_ok=True)

        # File paths
        mesh_path = custom_folder / f"{part_name}.mesh"
        thumbnail_path = custom_folder / f"{part_name}.png"

        # ------------------------------------------------------------------
        # Save mesh file with ALL data baked in
        # ------------------------------------------------------------------
        mesh_json = {
            "vertices": part_data.get("mesh", {}).get("vertices", []),
            "indices": part_data.get("mesh", {}).get("indices", []),
            "normals": part_data.get("mesh", {}).get("normals", []),
            "default_position": part_data.get("default_position", [0, 0, 0]),
            "default_rotation": part_data.get("default_rotation", [0, 0, 0]),
            "default_scale": part_data.get("default_scale", [1, 1, 1]),
            "color": part_data.get("color", [0.7, 0.7, 0.7, 1.0])
        }

        self._write_json(mesh_path, mesh_json)
        print(f"[PresetSaver] Saved standalone mesh: {mesh_path}")

        # ------------------------------------------------------------------
        # Generate 2D silhouette thumbnail
        # ------------------------------------------------------------------
        try:
            # Prepare mesh data for thumbnail generator
            mesh_data_list = [{
                "vertices": mesh_json["vertices"],
                "indices": mesh_json["indices"],
                "position": [0, 0, 0],  # Center for thumbnail
                "rotation": [0, 0, 0],
                "scale": [1, 1, 1],
                "color": mesh_json["color"]
            }]

            generate_silhouette_thumbnail(
                mesh_data_list=mesh_data_list,
                output_path=thumbnail_path,
                width=400,
                height=600
            )
            print(f"[PresetSaver] Generated silhouette thumbnail: {thumbnail_path}")
        except Exception as e:
            print(f"[PresetSaver] Error generating thumbnail: {e}")
            import traceback
            traceback.print_exc()
            # Fallback to placeholder
            self._save_placeholder_icon(thumbnail_path)

        return {
            "mesh_file": str(mesh_path),
            "thumbnail_file": str(thumbnail_path)
        }

    # ----------------------------------------------------------------------
    # SAVE FULL PRESET
    # ----------------------------------------------------------------------

    def save_full_preset(self, preset_name: str, parts: List[Dict[str, Any]], custom_base_path=None):
        """
        Saves the full preset file:
            <preset_name>.preset

        Each entry in parts[] should contain:
            - part_name
            - metadata filename
            - tile_position (optional)

        Also generates a composite thumbnail from all part icons.
        """

        # Use custom path if provided, otherwise use default
        if custom_base_path:
            folder = Path(custom_base_path) / preset_name
            folder.mkdir(parents=True, exist_ok=True)
        else:
            folder = self._ensure_preset_folder(preset_name)

        preset_path = folder / f"{preset_name}.preset"

        full_preset_data = {
            "preset_name": preset_name,
            "parts": parts,
            "version": 1
        }

        self._write_json(preset_path, full_preset_data)

        print(f"[PresetSaver] Saved full preset: {preset_path}")

        # Generate 3D thumbnail showing actual preset arrangement
        # This gives a much better preview than stacking 2D icons
        if parts:
            try:
                print(f"[PresetSaver] Generating 3D preset thumbnail...")
                thumbnail_path = generate_preset_3d_thumbnail(folder, full_preset_data)
                print(f"[PresetSaver] Generated 3D thumbnail: {thumbnail_path}")
            except Exception as e:
                print(f"[PresetSaver] Error generating 3D thumbnail: {e}")
                print(f"[PresetSaver] Falling back to 2D icon composite...")
                # Fallback to 2D icon stacking if 3D fails
                all_icons_exist = all(
                    (folder / part.get("icon_file", "")).exists()
                    for part in parts if part.get("icon_file")
                )
                if all_icons_exist:
                    generator = PresetThumbnailGenerator()
                    thumbnail_path = generator.generate_thumbnail(folder, full_preset_data)
                    print(f"[PresetSaver] Generated 2D thumbnail: {thumbnail_path}")
        else:
            print(f"[PresetSaver] Skipping thumbnail generation (no parts)")

        return str(preset_path)

