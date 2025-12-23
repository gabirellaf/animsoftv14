# Preset System Specification v1.0

## Table of Contents
1. [File Structure](#file-structure)
2. [Preset Saving Workflow](#preset-saving-workflow)
3. [Preset Loading Workflow](#preset-loading-workflow)
4. [Thumbnail Generation](#thumbnail-generation)
5. [UI/UX Requirements](#uiux-requirements)
6. [Camera View Controls](#camera-view-controls)
7. [Implementation Checklist](#implementation-checklist)

---

## 1. File Structure

### Preset Folder Organization
```
presets/
├── custom/
│   ├── my_character.preset/
│   │   ├── my_character.preset          # Main preset metadata (JSON)
│   │   ├── my_character.png             # 2D front-view silhouette thumbnail (transparent PNG)
│   │   ├── head.mesh                    # Part 1 mesh data (JSON)
│   │   ├── head.png                     # Part 1 silhouette (transparent PNG)
│   │   ├── torso.mesh                   # Part 2 mesh data (JSON)
│   │   ├── torso.png                    # Part 2 silhouette (transparent PNG)
│   │   └── ...
│   └── another_preset.preset/
│       └── ...
├── bipedal/
├── quadrupedal/
├── aerial/
├── aquatic/
├── serpentine/
├── mechanical/
└── simple/
```

### File Format Details

#### `<preset_name>.preset` (Main Preset Metadata)
```json
{
    "preset_name": "my_character",
    "thumbnail": "my_character.png",
    "version": 1,
    "parts": [
        {
            "part_name": "head",
            "mesh_file": "head.mesh",
            "thumbnail": "head.png"
        },
        {
            "part_name": "torso",
            "mesh_file": "torso.mesh",
            "thumbnail": "torso.png"
        }
    ]
}
```

**Note:** Preset metadata just lists which parts exist. All spawn data (position, rotation, scale, color) is stored in the individual `.mesh` files.

#### `<part_name>.mesh` (Mesh Data)
```json
{
    "vertices": [x1, y1, z1, x2, y2, z2, ...],
    "indices": [i1, i2, i3, ...],
    "normals": [nx1, ny1, nz1, nx2, ny2, nz2, ...],
    "default_position": [0.0, 2.5, 0.0],
    "default_rotation": [0.0, 0.0, 0.0],
    "default_scale": [1.0, 1.0, 1.0],
    "color": [0.7, 0.7, 0.7, 1.0]
}
```

**Note:**
- Mesh data should be extracted from the finalized, modified geometry after user sculpting/editing
- Transform and color are baked into the mesh file (self-contained like primitives)
- When clicked, part spawns at `default_position` with saved rotation/scale/color
- Just like clicking "Cube" spawns at [0, 0.5, 0], clicking preset part spawns at its saved position

#### Thumbnail Files (`.png`)
- **Format:** PNG with transparency
- **Background:** Transparent
- **Content:** 2D front-view silhouette of the mesh
- **Color:** Saved color of the object (gray if no color set yet)
- **View:** Orthographic front view (no perspective distortion)
- **Size:** 400px × 600px (vertical rectangle)

---

## 2. Preset Saving Workflow

### User Action: Right-click shape → "Save to Preset"

#### Step 1: Save Part Dialog Opens
**Dialog Contents:**
- **Part Name Field:** Text input for part name
- **Save Button:** Saves the part
- **Cancel Button:** Closes dialog without saving

**Behavior:**
- Current position, rotation, scale, and color are automatically captured
- All transform data gets baked into the `.mesh` file
- No need for user to manually edit coordinates
- Just like primitives, parts remember where they were when saved

#### Step 2: Save Part to Preset Folder
1. **Extract mesh data:**
   - Get current vertices, indices, normals from the shape
   - Get current transform (position, rotation, scale) from object
   - Get current color (gray default if not set)
   - Bundle everything into mesh file (self-contained)

2. **Create/Update preset folder:**
   - Folder path: `presets/custom/<preset_name>.preset/`
   - If first part, create folder
   - If adding to existing preset, use existing folder

3. **Save mesh file:**
   - Path: `presets/custom/<preset_name>.preset/<part_name>.mesh`
   - Format: JSON with vertices, indices, normals

4. **Generate part silhouette thumbnail:**
   - Use `silhouette_thumbnail_generator.py`
   - Render front-view 2D silhouette
   - Save as: `presets/custom/<preset_name>.preset/<part_name>.png`
   - Size: 400×600px, transparent background

5. **Update preset metadata:**
   - Load existing `<preset_name>.preset` if exists
   - Add new part entry to `parts` array
   - Save updated metadata

6. **Show in Custom category:**
   - Preset preview should appear in Custom (+) dropdown
   - Clicking preview opens preset card
   - Part thumbnails visible in card (NO text labels, tooltips only)

### User Action: Save Complete Preset
When user has assembled multiple parts and wants to save the whole preset:

1. **Generate preset thumbnail:**
   - Render all parts together in front view
   - Create 2D silhouette showing full assembly
   - Save as: `<preset_name>.png`

2. **Auto-regenerate on modification:**
   - When any part is modified and re-saved
   - When preset structure changes
   - Thumbnail updates automatically

---

## 3. Preset Loading Workflow

### Clicking Preset Preview
**Expected Behavior:**
1. User clicks preset preview rectangle in Custom category
2. Preset card opens, replacing preview grid
3. Card shows:
   - Preset thumbnail at top
   - List of part thumbnails (NO text labels visible)
   - Tooltips show part names on hover
   - "Load Preset" button at bottom

### Clicking Individual Part
**Expected Behavior:**
1. User clicks part thumbnail in preset card
2. Part loads into viewport at saved coordinates
3. Gizmo snaps to loaded part (part auto-selected)
4. Part is visible with correct geometry and color
5. Left panel shows (if hidden)

### Clicking "Load Preset" Button
**Expected Behavior:**
1. All parts load into viewport at saved positions
2. Full preset assembly appears
3. Last part is selected, gizmo snaps to it

### Current Issues to Fix:
- ❌ Preset card won't open (path resolution error)
- ❌ Parts load but geometry invisible (only gizmo shows)
- ❌ Mesh data not being read/rendered correctly
- ❌ Part thumbnails show blank cubes instead of silhouettes

---

## 4. Thumbnail Generation

### Requirements

#### For Preset Previews (Main Thumbnail)
- **Generator:** `utils/silhouette_thumbnail_generator.py`
- **Input:** List of all part mesh data with transforms
- **Output:** Single PNG showing complete assembly from front
- **Size:** 400×600px (vertical rectangle)
- **Background:** Transparent
- **View:** Orthographic front view (rot_x=0, rot_y=0)
- **Timing:** Auto-generated when preset saved/modified

#### For Part Thumbnails
- **Generator:** Same `silhouette_thumbnail_generator.py`
- **Input:** Single part mesh data
- **Output:** PNG showing part silhouette
- **Size:** 400×600px (vertical rectangle)
- **Background:** Transparent
- **Color:** Saved object color (or default gray)
- **View:** Orthographic front view

### Rendering Details
- **Projection:** Orthographic (no perspective distortion)
- **Camera Position:** Directly in front, looking along +Z axis
- **Lighting:** None (flat 2D silhouette)
- **Fill:** Solid color fill (not wireframe by default)
- **Wireframe Option:** Future feature via preset card three-dot menu

### Current Implementation
✅ Created `silhouette_thumbnail_generator.py`
✅ Tested successfully with cube
❌ Not yet integrated into save workflow
❌ Not yet replacing placeholder thumbnails

---

## 5. UI/UX Requirements

### Preset Preview Grid Layout

#### Grid Structure
```
┌─────────────────────────────┐
│  Category Dropdown          │
├─────────────────────────────┤
│  ┌────┐  ┌────┐  ┌────┐   │
│  │IMG │  │IMG │  │IMG │   │  ← Row 1
│  │ 1  │  │ 2  │  │ 3  │   │
│  └────┘  └────┘  └────┘   │
│  ┌────┐  ┌────┐  ┌────┐   │
│  │IMG │  │IMG │  │IMG │   │  ← Row 2 (partially visible)
│  └────┘  └────┘  └────┘   │
└─────────────────────────────┘
```

#### Preview Rectangle Specifications
- **Layout:** 3 previews per row
- **Visible Rows:** 1.5 rows visible (scroll for more)
- **Shape:** Vertical rectangles (taller than wide)
- **Background:** Dark gray (#3a3a3a or similar)
- **Border:** Thin border, highlights on hover (#5a9fd4)
- **Thumbnail:** Fills entire rectangle (thumbnail = button)
- **No separate button:** The thumbnail IS the clickable area
- **Hover Effect:** Border highlights, slight scale/glow

#### Important: Thumbnail = Button
Currently WRONG:
```
┌───────────────┐
│  Large Button │
│  ┌─────────┐  │
│  │ Small   │  │  ← Thumbnail nested inside
│  │ Thumb   │  │
│  └─────────┘  │
└───────────────┘
```

Should be:
```
┌───────────────┐
│               │
│   Thumbnail   │  ← Thumbnail fills entire clickable area
│   (2D mesh)   │
│               │
└───────────────┘
```

The dark gray rectangle is just a container/background. The transparent PNG thumbnail sits on top and fills the entire rectangle. Clicking anywhere on the thumbnail opens the preset card.

### Preset Card Layout
```
┌──────────────────────────────┐
│ ← Back    [Preset Name]   ⋮ │  ← Header with back arrow, name, three-dot menu
├──────────────────────────────┤
│                              │
│      Preset Thumbnail        │  ← Main preview (assembled preset)
│      (2D silhouette)         │
│                              │
├──────────────────────────────┤
│  Parts:                      │
│  ┌────┐  ┌────┐  ┌────┐    │  ← Part thumbnails (NO labels visible)
│  │Img │  │Img │  │Img │    │     Tooltips on hover only
│  └────┘  └────┘  └────┘    │
├──────────────────────────────┤
│  [Load Complete Preset]      │  ← Button to load all parts
└──────────────────────────────┘
```

**Part Thumbnail Behavior:**
- NO visible text labels
- Tooltip shows part name on hover
- Click loads individual part
- 2D silhouette shows actual part shape (not blank cubes)

### Three-Dot Menu Options (Future)
- View as wireframe (toggle between solid/wireframe thumbnails)
- Edit preset
- Delete preset
- Rename preset
- Resize preset

---

## 6. Camera View Controls

### Current State (WRONG)
Camera view buttons currently in secondary toolbar at top of window.

### Target State (CORRECT)
Camera view controls in bottom-left viewport overlay.

#### Overlay Box Structure
```
Viewport (OpenGL render area)
┌─────────────────────────────────┐
│                                 │
│                                 │
│                                 │
│                                 │
│                                 │
│ ┌─ Gizmo ─┐                    │
│ │ ☑ Gizmo │                    │
│ └─────────┘                    │
│ ┌────────────────────┐         │
│ │ Front Left Right Top│  ← Camera button row
│ ├────────────────────┤         │
│ │ ┌───┐ ┌───┐ ┌───┐ │         │
│ │ │ F │ │ L │ │ R │ │  ← Mini viewport squares
│ │ ├───┤ ├───┤ ├───┤ │     (clickable, show view preview)
│ │ │ T │ │   │ │   │ │         │
│ │ └───┘ └───┘ └───┘ │         │
│ └────────────────────┘         │
└─────────────────────────────────┘
```

#### Specifications

**Box Position:**
- Bottom-left corner of viewport
- Below gizmo checkbox
- Fixed position overlay (doesn't scroll with viewport)

**Box Styling:**
- Semi-transparent dark background (rgba(30, 30, 30, 0.8))
- Rounded corners (4px border-radius)
- Padding: 8px
- Subtle border: 1px solid #3a3a3a

**Camera Buttons:**
- Text labels: "Front", "Left", "Right", "Top"
- Horizontal row across top of box
- Small, compact buttons
- Same styling as gizmo checkbox
- Highlight active view

**Mini Viewport Squares:**
- 4 small squares showing camera view previews
- Layout: 2×2 grid (Front, Left in top row; Right, Top in bottom row)
- Each square shows simplified view of scene from that angle
- Clickable - clicking square sets camera to that view
- Active square has highlighted border
- Future: Actual rendering of scene from that view
- Current: Just labeled squares with letters (F, L, R, T)

**Camera View Behavior:**
- Clicking "Front" button OR front square: Sets camera to front view
- Camera rotation locked but can be tilted
- Camera position fixed, cannot move (stays at set distance)
- User can still zoom in/out
- User can manually orbit camera (button just provides quick snap)

**Future Enhancement:**
- "Show Camera" toggle checkbox
- When enabled, displays small camera icon meshes in viewport
- Cameras have rotation handles (tilt only, no position movement)
- For 2D thumbnails, always screenshot from front view regardless of active camera

---

## 7. Implementation Checklist

### Phase 1: Critical Path - Preset Save/Load
- [ ] 1.1 Fix preset card opening
  - [ ] Debug base_path propagation
  - [ ] Ensure absolute paths used throughout
  - [ ] Test: Click preset preview → card opens

- [ ] 1.2 Fix preset part mesh saving
  - [ ] Extract vertices, indices, normals from shapes
  - [ ] Save as .mesh JSON files
  - [ ] Include position, rotation, scale, color in preset metadata
  - [ ] Test: Save part → .mesh file created with correct data

- [ ] 1.3 Integrate silhouette thumbnail generator
  - [ ] Call on part save
  - [ ] Call on preset save (all parts assembled)
  - [ ] Auto-regenerate on modification
  - [ ] Test: Save part → .png thumbnail created

- [ ] 1.4 Fix preset part loading
  - [ ] Load mesh data from .mesh files
  - [ ] Create object with loaded mesh
  - [ ] Apply saved transforms (position, rotation, scale)
  - [ ] Apply saved color
  - [ ] Make geometry visible
  - [ ] Auto-select and snap gizmo
  - [ ] Test: Click part thumbnail → part appears in viewport with geometry

- [ ] 1.5 Update save dialog
  - [ ] Simplify to just part name input
  - [ ] Auto-capture current transform/color
  - [ ] Save everything into .mesh file
  - [ ] Test: Right-click → Save to Preset → part saves with current state

### Phase 2: UI/UX Improvements
- [ ] 2.1 Fix preset preview grid layout
  - [ ] Make thumbnails fill entire clickable rectangle
  - [ ] 3 previews per row
  - [ ] 1.5 rows visible
  - [ ] Dark gray container background (#3a3a3a)
  - [ ] Vertical rectangles (taller than wide)
  - [ ] Test: Preview grid shows 3 per row, thumbnails fill space

- [ ] 2.2 Fix part thumbnail display
  - [ ] Remove visible text labels
  - [ ] Add tooltips on hover
  - [ ] Use 2D silhouette PNGs (not blank cubes)
  - [ ] Test: Preset card shows part silhouettes, tooltips work

- [ ] 2.3 Move camera controls to viewport overlay
  - [ ] Remove buttons from secondary toolbar
  - [ ] Create overlay box widget in viewport
  - [ ] Position below gizmo checkbox
  - [ ] Add camera buttons (Front/Left/Right/Top)
  - [ ] Create mini viewport squares (2×2 grid)
  - [ ] Make squares clickable
  - [ ] Test: Click overlay buttons → camera view changes

### Phase 3: Polish & Future Features
- [ ] 3.1 Add wireframe thumbnail option (three-dot menu)
- [ ] 3.2 Add preset editing functionality
- [ ] 3.3 Add preset deletion with confirmation
- [ ] 3.4 Add preset export/import for sharing
- [ ] 3.5 Add visible camera toggle with 3D camera meshes
- [ ] 3.6 Add camera rotation handles (tilt only)
- [ ] 3.7 Implement mini viewport rendering (actual scene views)

---

## Summary of Key Issues to Fix

### Highest Priority (Blocking Everything)
1. **Preset card won't open** - base_path / path resolution
2. **Parts don't render** - mesh loading / _draw_from_mesh_data
3. **No silhouette thumbnails** - not integrated into save workflow
4. **Save dialog missing coordinates** - can't edit where parts load

### High Priority (UX Problems)
5. **Preview formatting wrong** - thumbnail not filling rectangle, not 3 per row
6. **Part labels visible** - should be tooltips only
7. **Camera controls in wrong place** - need viewport overlay

### Medium Priority (Future Enhancement)
8. **Wireframe view option**
9. **Visible cameras toggle**
10. **Mini viewport rendering**

---

## Questions for Review

Before implementing, please confirm:

1. **File structure:** Is the folder/file organization correct?
2. **Preset metadata:** Does the JSON structure have all needed fields?
3. **Mesh format:** Should .mesh files contain anything beyond vertices/indices/normals?
4. **Coordinate editing:** Is the save dialog design correct?
5. **Thumbnail design:** Is the 2D silhouette approach what you want?
6. **Preview grid:** Is 3 per row, 1.5 rows visible the right layout?
7. **Camera overlay:** Is the bottom-left position correct?
8. **Part labels:** Confirm tooltips only, no visible labels?
9. **Load behavior:** Parts load at saved coords, gizmo snaps, left panel shows?
10. **Color handling:** Save and restore object color when loading parts?

Please review this spec and let me know:
- ✅ What's correct and can be implemented as-is
- ❌ What needs changes/clarification
- ❓ Any missing requirements or edge cases

Once you approve this spec, I'll implement it systematically, starting with Phase 1.
