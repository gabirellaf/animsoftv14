# Sculpt Brush Test Environment

A fully-functional testing playground for prototyping and demonstrating sculpt brushes with interactive 3D primitives.

## Features

### Core Functionality
- **Three Primitives**: Cube, Cylinder, and Pyramid positioned in the viewport
- **Raycasting Selection**: Click directly on any primitive to select it
- **Bright Outline**: Selected objects display a bright yellow wireframe outline
- **Arrow Key Rotation**: Rotate selected objects with arrow keys (15° per press)
  - Left/Right: Rotate around Y-axis
  - Up/Down: Rotate around X-axis

### Sculpting Tools
- **Three Brush Types**:
  - **Inflate**: Pushes vertices outward along their normals (balloon effect)
  - **Push**: Pushes vertices inward along their normals
  - **Pull**: Pulls vertices toward the cursor position
- **Brush Cursor**: Cyan circle showing brush area on mesh surface
- **Click-and-Drag Sculpting**: Real-time mesh deformation
- **Live Preview**: See deformations as you sculpt

### Brush Settings
- **Radius Slider**: Control brush size (0.10 - 2.00)
- **Strength Slider**: Adjust deformation intensity (0.01 - 1.00)
- **Falloff Slider**: Control how strength decreases from center to edge (0.01 - 1.00)

### Mesh Tools
- **Subdivision Dialog**: Add geometry for detailed sculpting
  - Adjustable subdivision levels (0-3)
  - Real-time vertex/triangle count display
  - Live preview of subdivided mesh
  - Cancel to restore original mesh

## Running the Test

```bash
python run.py
```

Or directly:
```bash
../../venv/bin/python brush_test_window.py
```

## Controls

### Selection & Navigation
- **Left Click on Object**: Select a primitive using raycasting
- **Arrow Keys**: Rotate selected object (15° increments)

### Sculpting Workflow
1. **Select an Object**: Click on a primitive shape
2. **(Optional) Subdivide**: Click "Subdivide..." to add more geometry
3. **Select a Brush**: Click Inflate, Push, or Pull
4. **Adjust Settings**: Use sliders to customize brush behavior
5. **Sculpt**: Click and drag on the mesh surface to deform

### Brush Cursor
- **Cyan Circle**: Shows brush radius and position on surface
- **Follows Mouse**: Updates in real-time when a brush is selected

## Technical Implementation

### Raycasting
- Möller-Trumbore ray-triangle intersection algorithm
- Precise selection and brush application
- Accounts for object transformations (position, rotation, scale)

### Mesh Subdivision
- Simple edge-split subdivision (1:4 triangle ratio)
- Preserves mesh topology
- Smooth normal recalculation

### Brush Mathematics
- **Radial Falloff**: Smooth strength gradient from center to edge
- **Vertex Normals**: Calculated per-vertex for smooth deformation
- **Local/World Space**: Proper coordinate transformation

## File Structure

```
brushes/
├── brush_test_window.py    # Main application window and viewport
├── run.py                   # Python launcher script
├── README.md                # This file
├── primitives/              # Primitive mesh definitions
│   ├── __init__.py
│   ├── cube_primitive.py
│   ├── cylinder_primitive.py
│   └── pyramid_primitive.py
├── inflate/                 # Inflate brush module
│   └── __init__.py          # Inflate brush implementation
├── push/                    # Push brush module
│   └── __init__.py          # Push brush implementation
└── pull/                    # Pull brush module
    └── __init__.py          # Pull brush implementation
```

## Architecture

The application follows a modular architecture:

**Main Window** (`brush_test_window.py`):
- Viewport rendering and OpenGL management
- User input handling (mouse, keyboard)
- Raycasting for selection and brush hits
- Camera and view management
- UI panels and controls

**Brush Modules** (`inflate/`, `push/`, `pull/`):
- Each brush is a separate Python module
- `apply()` function signature: `apply(obj, hit_pos, hit_normal, transform, radius, strength, falloff)`
- Brush logic is completely isolated and reusable
- Easy to add new brushes by creating new modules

**Primitives** (`primitives/`):
- Mesh generation for test shapes
- Cube, Cylinder, and Pyramid primitives
- Each returns a simple mesh object with vertices and indices
