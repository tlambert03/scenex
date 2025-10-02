# Events Branch Analysis & Breaking Strategy

## Executive Summary

The `events` branch is a massive refactor adding **4,741 lines** and removing **2,659 lines** across **69 files**. It introduces several major features:

1. Complete event handling system with mouse, keyboard, and resize events
2. App abstraction layer supporting Qt, Wx, and Jupyter backends
3. Camera projection system (orthographic/perspective)
4. Camera interaction improvements (look_at, forward, up)
5. Controllers for orbit and pan/zoom
6. Bounding boxes and ray-object intersection
7. Layout system for views
8. Blend modes (opaque, alpha, additive)

## Current State

- Branch: `events` (131 commits ahead of main)
- Status: All examples work, comprehensive test coverage added
- CI: Updated to test multiple backends (Qt, Wx, Jupyter) × (pygfx, vispy)

## Major Feature Groups

### 1. Core Infrastructure & Dependencies
**Files Changed:**
- `pyproject.toml` - Add pylinalg, jupyter, pyqt, wx dependencies
- `src/scenex/model/_transform.py` - Minor enhancements

**Impact:** Foundation for all other changes
**Breaking:** No
**Tests:** Existing transform tests continue to work

---

### 2. Bounding Boxes
**Files Changed:**
- `src/scenex/model/_nodes/node.py` - Add `Node.bounding_box` property and `AABB` type
- `src/scenex/model/_nodes/image.py` - Implement `Image.bounding_box`
- `src/scenex/model/_nodes/volume.py` - Implement `Volume.bounding_box`
- `src/scenex/model/_nodes/points.py` - Implement `Points.bounding_box`
- `src/scenex/model/_nodes/camera.py` - Return `None` for camera bounding box

**Impact:** Required for zoom_to_fit and ray intersection
**Breaking:** No (adds new computed field)
**Tests:**
- `tests/model/_nodes/test_scene.py` - Test recursive bounding boxes
- `tests/model/_nodes/test_image.py` - Test image bounds
- `tests/model/_nodes/test_volume.py` - Test volume bounds

**Dependencies:** None

---

### 3. Ray Intersection System
**Files Changed:**
- `src/scenex/app/events/_events.py` - Add `Ray` class and `Ray.intersections()`
- `src/scenex/model/_nodes/node.py` - Add abstract `Node.passes_through(ray)` method
- `src/scenex/model/_nodes/image.py` - Implement `Image.passes_through()` with parallelogram intersection
- `src/scenex/model/_nodes/volume.py` - Implement `Volume.passes_through()`
- `src/scenex/model/_nodes/camera.py` - Return `None` for camera intersection

**Impact:** Required for mouse event handling
**Breaking:** No (adds new abstract method, but all nodes implement it)
**Tests:**
- Tests for ray-parallelogram intersection in image tests
- Tests for ray-volume intersection

**Dependencies:** Bounding Boxes

---

### 4. Projection System
**Files Changed:**
- `src/scenex/utils/projections.py` - NEW: `orthographic()`, `perspective()`, `zoom_to_fit()`
- `src/scenex/model/_nodes/camera.py` - Add `Camera.projection` field, REMOVE `Camera.zoom` and `Camera.center`
- `src/scenex/adaptors/_pygfx/_camera.py` - Adapt to projection matrices
- `src/scenex/adaptors/_vispy/_camera.py` - Adapt to projection matrices

**Impact:** Major camera system refactor
**Breaking:** YES - Removes `Camera.zoom` and `Camera.center`
**Tests:**
- `tests/utils/test_projections.py` - Test orthographic, perspective, zoom_to_fit
- `tests/adaptors/_pygfx/test_camera.py` - Test pygfx adaptor
- `tests/adaptors/_vispy/test_camera.py` - Test vispy adaptor
- `tests/model/_nodes/test_camera.py` - Test camera model

**Dependencies:** Core Infrastructure (pylinalg), Bounding Boxes (for zoom_to_fit)

---

### 5. Camera Vector Properties
**Files Changed:**
- `src/scenex/model/_nodes/camera.py` - Add `forward`, `up` properties and `look_at()` method

**Impact:** Convenient camera manipulation
**Breaking:** No
**Tests:**
- `tests/model/_nodes/test_camera.py` - Test forward, up, look_at

**Dependencies:** Projection System (Camera.projection must exist), Core Infrastructure (pylinalg)

---

### 6. Event System Core
**Files Changed:**
- `src/scenex/app/events/__init__.py` - NEW module
- `src/scenex/app/events/_events.py` - Event classes: `Event`, `MouseEvent`, `WheelEvent`, `ResizeEvent`, etc.
- `src/scenex/model/_nodes/node.py` - Add `Node.filter_event()`, `Node.set_event_filter()`, `BlendMode`
- `src/scenex/model/_view.py` - Add `View.filter_event()`, `View.set_event_filter()`
- `src/scenex/model/_canvas.py` - Add `Canvas.handle()` for event routing, `Canvas.to_world()`

**Impact:** Core event handling infrastructure
**Breaking:** No (adds new methods)
**Tests:**
- Event routing tests throughout model tests

**Dependencies:** Ray Intersection (events use rays)

---

### 7. Layout System
**Files Changed:**
- `src/scenex/model/_layout.py` - NEW: Layout class with position, size, borders
- `src/scenex/model/_view.py` - Add `View.layout` field
- `src/scenex/model/_canvas.py` - Add layout management in `_recompute_layout()`

**Impact:** Enables multi-view layouts
**Breaking:** No
**Tests:**
- `tests/model/_nodes/test_view.py` - Test view layout
- `tests/model/_nodes/test_canvas.py` - Test canvas layout management

**Dependencies:** None

---

### 8. Blend Modes
**Files Changed:**
- `src/scenex/model/_nodes/node.py` - Add `BlendMode` enum and `Node.blending` field
- `src/scenex/adaptors/_pygfx/_image.py` - Adapt blending
- `src/scenex/adaptors/_pygfx/_volume.py` - Adapt blending
- `src/scenex/adaptors/_vispy/_image.py` - Adapt blending
- `src/scenex/adaptors/_vispy/_volume.py` - Adapt blending

**Impact:** Control transparency/compositing
**Breaking:** No
**Tests:**
- Tests in adaptor tests
- `examples/blending.py` demonstrates usage

**Dependencies:** None

---

### 9. App Abstraction Layer
**Files Changed:**
- `src/scenex/app/__init__.py` - NEW module
- `src/scenex/app/_auto.py` - App base class, GuiFrontend enum, backend detection
- `src/scenex/app/_qt.py` - QtAppWrap implementation
- `src/scenex/app/_wx.py` - WxAppWrap implementation
- `src/scenex/app/_jupyter.py` - JupyterAppWrap implementation
- `src/scenex/adaptors/_pygfx/_canvas.py` - Integrate with app layer
- `src/scenex/adaptors/_vispy/_canvas.py` - Integrate with app layer
- `.github/workflows/ci.yml` - Add matrix testing for backends

**Impact:** Unified backend abstraction
**Breaking:** No (internal abstraction)
**Tests:**
- `tests/app/test_qt.py` - Qt backend tests
- `tests/app/test_wx.py` - Wx backend tests
- `tests/app/test_jupyter.py` - Jupyter backend tests

**Dependencies:** Event System Core

---

### 10. Controllers
**Files Changed:**
- `src/scenex/utils/controllers.py` - NEW: `OrbitController`, `PanZoomController`

**Impact:** Interactive camera control
**Breaking:** No
**Tests:**
- `tests/utils/test_controllers.py` - Controller tests

**Dependencies:** Event System Core, Camera Vector Properties

---

### 11. Additional Improvements
**Files Changed:**
- RGB image support fixes
- Canvas resizing
- Various adaptor improvements

**Impact:** Bug fixes and polish
**Breaking:** No
**Dependencies:** Various

---

## Proposed PR Breaking Strategy

### PR 1: Core Infrastructure
**Branch:** `events-1-core-infrastructure`
**Changes:**
- Add pylinalg dependency to pyproject.toml
- Minor Transform enhancements if any

**Rationale:** Foundation for everything else
**Validation:**
- Tests pass
- Examples still work

---

### PR 2: Bounding Boxes
**Branch:** `events-2-bounding-boxes`
**Changes:**
- Add `AABB` type alias to Node
- Add `Node.bounding_box` computed property (returns aggregated child boxes)
- Implement `Image.bounding_box` (returns image dimensions)
- Implement `Volume.bounding_box` (returns volume dimensions)
- Implement `Points.bounding_box` (returns point cloud bounds)
- Implement `Camera.bounding_box` (returns None)
- Add tests for all implementations

**Rationale:** Independent feature, useful on its own for zoom_to_fit later
**Validation:**
- All bounding box tests pass
- Existing tests still pass
- No changes to examples needed yet

---

### PR 3: Projection System & Camera Refactor
**Branch:** `events-3-projection-system`
**Changes:**
- Add `src/scenex/utils/projections.py` with:
  - `orthographic(width, height, depth)` function
  - `perspective(fov, near, far)` function
  - `zoom_to_fit(view, type, zoom_factor)` function
- Update Camera model:
  - Add `Camera.projection: Transform` field
  - REMOVE `Camera.type` field
  - REMOVE `Camera.zoom` field
  - REMOVE `Camera.center` field
- Update adaptors:
  - `src/scenex/adaptors/_pygfx/_camera.py` - use projection matrix
  - `src/scenex/adaptors/_vispy/_camera.py` - use projection matrix
- Add comprehensive tests:
  - `tests/utils/test_projections.py`
  - `tests/adaptors/_pygfx/test_camera.py`
  - `tests/adaptors/_vispy/test_camera.py`
  - Update `tests/model/_nodes/test_camera.py`
- Update ALL examples to use new projection system

**Rationale:** Major camera refactor, best done in one go. This is the only breaking change.
**Breaking Changes:** YES - removes `Camera.zoom`, `Camera.center`, `Camera.type`
**Validation:**
- All camera tests pass
- All adaptor tests pass
- ALL examples work with new camera system
- Both pygfx and vispy backends work

---

### PR 4: Camera Vector Properties
**Branch:** `events-4-camera-vectors`
**Changes:**
- Add `Camera.forward` property (getter/setter)
- Add `Camera.up` property (getter/setter)
- Add `Camera.look_at(target, up=None)` method
- Add tests in `tests/model/_nodes/test_camera.py`

**Rationale:** Builds on projection system, useful for camera manipulation
**Validation:**
- Camera vector tests pass
- Examples can optionally use new features (update `examples/blending.py` if it exists)

---

### PR 5: Ray Intersection System
**Branch:** `events-5-ray-intersection`
**Changes:**
- Add `Ray` NamedTuple to `src/scenex/app/events/_events.py` (basic version without intersections method yet)
- Add abstract `Node.passes_through(ray) -> float | None` method
- Implement `Image.passes_through()` with parallelogram intersection math
- Implement `Volume.passes_through()`
- Implement `Points.passes_through()`
- Implement `Camera.passes_through()` (returns None)
- Implement `Scene.passes_through()` (returns None or delegates to children)
- Add intersection tests

**Rationale:** Builds on bounding boxes, needed for events
**Validation:**
- Ray intersection tests pass
- Examples still work (not using rays yet)

---

### PR 6: Layout System
**Branch:** `events-6-layout`
**Changes:**
- Add `src/scenex/model/_layout.py` with Layout class
- Add `View.layout` field (default Layout())
- Update Canvas:
  - Add `_recompute_layout()` method
  - Add view list change handlers (`_on_view_inserted`, `_on_view_removed`, `_on_view_changed`)
  - Connect width/height events to `_recompute_layout`
- Add tests:
  - `tests/model/_nodes/test_view.py` - view layout tests
  - `tests/model/_nodes/test_canvas.py` - canvas layout management tests

**Rationale:** Independent, enables multi-view support
**Validation:**
- Layout tests pass
- Single-view examples still work

---

### PR 7: Blend Modes
**Branch:** `events-7-blend-modes`
**Changes:**
- Add `BlendMode` enum to `src/scenex/model/_nodes/node.py`
- Add `Node.blending` field (default `BlendMode.OPAQUE`)
- Update adaptors to handle blending:
  - `src/scenex/adaptors/_pygfx/_image.py`
  - `src/scenex/adaptors/_pygfx/_volume.py`
  - `src/scenex/adaptors/_vispy/_image.py`
  - `src/scenex/adaptors/_vispy/_volume.py`
- Add `examples/blending.py`
- Add blending tests

**Rationale:** Independent feature, nice visual demo
**Validation:**
- Blending tests pass
- Blending example works with both backends

---

### PR 8: Event System Core
**Branch:** `events-8-event-system`
**Changes:**
- Complete `src/scenex/app/events/_events.py`:
  - Expand Event class hierarchy (MouseEvent, WheelEvent, ResizeEvent, etc.)
  - Add `Ray.intersections(graph)` method
  - Add `EventFilter` base class
- Add `Intersection` type alias
- Update Node:
  - Add `Node._filter` private attribute
  - Add `Node.set_event_filter(callable)` method
  - Add `Node.filter_event(event, target)` method
- Update View:
  - Add `View._filter` private attribute
  - Add `View.set_event_filter(callable)` method
  - Add `View.filter_event(event)` method
- Update Canvas:
  - Add `Canvas._last_mouse_view` private attribute
  - Add `Canvas.handle(event)` method with full event routing logic
  - Add `Canvas.to_world(canvas_pos)` method
  - Add `Canvas._containing_view(canvas_pos)` method
  - Add `Canvas._filter_through(event, node, target)` static method
- Add tests for event routing (using synthetic events)

**Rationale:** Core event infrastructure. Can be tested with synthetic events even without backends.
**Validation:**
- Event tests pass (using manually constructed events)
- Event routing logic works
- Examples don't use events yet (no real event sources)

---

### PR 9: App Abstraction Layer - Qt Backend
**Branch:** `events-9-app-qt`
**Changes:**
- Add `src/scenex/app/__init__.py`
- Add `src/scenex/app/_auto.py` with:
  - `App` base class
  - `GuiFrontend` enum
  - `app()` singleton function
  - `determine_app()` backend detection
- Add `src/scenex/app/_qt.py` with QtAppWrap implementation
- Wire up Qt backend to canvas adaptors:
  - Update `src/scenex/adaptors/_pygfx/_canvas.py`
  - Update `src/scenex/adaptors/_vispy/_canvas.py`
- Add pyqt dependencies to pyproject.toml
- Add tests: `tests/app/test_qt.py`
- Add testqt dependency group
- Update CI to test Qt backend (partial matrix)

**Rationale:** Get one backend working end-to-end before adding others
**Validation:**
- Qt backend tests pass
- Examples can receive Qt events
- Interactive examples work with Qt

---

### PR 10: App Abstraction Layer - Wx Backend
**Branch:** `events-10-app-wx`
**Changes:**
- Add `src/scenex/app/_wx.py` with WxAppWrap implementation
- Add wx dependencies to pyproject.toml
- Wire up Wx backend to canvas adaptors
- Add tests: `tests/app/test_wx.py`
- Update CI to test Wx backend

**Rationale:** Add second backend
**Validation:**
- Wx backend tests pass
- Examples work with Wx backend

---

### PR 11: App Abstraction Layer - Jupyter Backend
**Branch:** `events-11-app-jupyter`
**Changes:**
- Add `src/scenex/app/_jupyter.py` with JupyterAppWrap implementation
- Add jupyter dependencies to pyproject.toml
- Wire up Jupyter backend to canvas adaptors
- Add tests: `tests/app/test_jupyter.py`
- Update CI to full matrix (all backends × all graphics backends)
- Add `examples/notebook.ipynb`

**Rationale:** Add notebook support
**Validation:**
- Jupyter backend tests pass
- Notebook example works
- Full CI matrix passes

---

### PR 12: Controllers
**Branch:** `events-12-controllers`
**Changes:**
- Add `src/scenex/utils/controllers.py`:
  - `OrbitController` class
  - `PanZoomController` class
- Add tests: `tests/utils/test_controllers.py`
- Update `examples/basic_scene.py` to use PanZoomController
- Add `examples/event_filters.py`

**Rationale:** Showcase event system with interactive controllers
**Validation:**
- Controller tests pass
- Interactive examples work with all backends

---

### PR 13: RGB Images & Additional Polish
**Branch:** `events-13-polish`
**Changes:**
- RGB image fixes in pygfx adaptor
- Canvas resizing improvements
- Add `examples/rgb.py`
- Any other small fixes and improvements
- Final documentation updates

**Rationale:** Final polish and bug fixes
**Validation:**
- All tests pass
- All examples work
- RGB example works

---

## Migration Notes

### For PR 3 (Projection System) - BREAKING CHANGES

Old code:
```python
camera = snx.Camera(type="panzoom", zoom=2.0, center=(10, 20, 0))
```

New code:
```python
from scenex.utils import projections

# For panzoom-style (orthographic with camera positioned at center)
camera = snx.Camera(
    transform=snx.Transform().translated((10, 20, 0)),
    projection=projections.orthographic(width=1/2.0, height=1/2.0)  # zoom=2 → 1/2 width
)

# Or just use zoom_to_fit after creating the view
view = snx.View(scene=scene, camera=snx.Camera())
projections.zoom_to_fit(view, type="orthographic", zoom_factor=2.0)
```

For perspective cameras:
```python
# Old
camera = snx.Camera(type="perspective")

# New
camera = snx.Camera(projection=projections.perspective(fov=70, near=1, far=1000000))
```

---

## Risk Assessment

### High Risk Areas
1. **PR 3 (Projection System)** - Breaking changes to Camera API, must update ALL examples
2. **PR 8 (Event System Core)** - Complex event routing logic through scene graph
3. **PR 9-11 (App Backends)** - Integration with multiple GUI frameworks, platform-specific issues

### Medium Risk Areas
4. **PR 5 (Ray Intersection)** - Complex geometric calculations
5. **PR 12 (Controllers)** - Interaction with event system and cameras

### Low Risk Areas
- PRs 1, 2, 4, 6, 7, 13 - Mostly additive changes

### Mitigation Strategies
1. **Test coverage**: Maintain >90% coverage at each step
2. **Example validation**: Run ALL examples after each PR
3. **Backend testing**: Test both pygfx and vispy after each PR
4. **Incremental approach**: If a PR is too large, split it further
5. **Rollback plan**: Each branch can be abandoned without affecting previous PRs

---

## Implementation Workflow

For each PR:
1. **Checkout and branch**:
   ```bash
   git checkout main
   git checkout -b events-N-description
   ```

2. **Cherry-pick commits**: Review `events` branch commits and cherry-pick relevant ones
   ```bash
   git log main..events --oneline
   git cherry-pick <commit-hash>
   ```

3. **Manual changes**: If commits span multiple concerns, manually apply changes

4. **Test**:
   ```bash
   uv run pytest --cov
   ```

5. **Validate examples**:
   ```bash
   uv run python examples/basic_scene.py  # Test with both backends
   # ... test all examples
   ```

6. **Format**:
   ```bash
   pre-commit run -a
   ```

7. **Commit**:
   ```bash
   git add .
   git commit -m "Descriptive commit message"
   ```

8. **Repeat** steps 2-7 until PR is complete

9. **Final validation**: Run full test suite with both backends

10. **Next PR**: Branch from current branch (not main)
    ```bash
    git checkout -b events-N+1-description
    ```

Note: For PR 3 onwards, each branch builds on the previous one. The chain is:
```
main → events-1 → events-2 → events-3 → ... → events-13
```

Later, these can be submitted as PRs:
- PR 1: events-1 → main
- PR 2: events-2 → main (after PR 1 merged, rebase on main)
- PR 3: events-3 → main (after PR 2 merged, rebase on main)
- etc.

---

## Success Criteria

Each PR must satisfy:
1. ✅ All tests pass (`uv run pytest --cov`)
2. ✅ Coverage maintained or improved
3. ✅ All examples run without errors
4. ✅ Pre-commit hooks pass (`pre-commit run -a`)
5. ✅ Both pygfx and vispy backends work (except backend-specific PRs)
6. ✅ No regressions in existing functionality

---

## Timeline Estimate

- **PR 1**: ~30 min (trivial)
- **PR 2**: ~1-2 hours (straightforward property additions)
- **PR 3**: ~4-6 hours (breaking changes, must update all examples)
- **PR 4**: ~1 hour (camera properties)
- **PR 5**: ~2-3 hours (geometric intersection math)
- **PR 6**: ~1-2 hours (layout system)
- **PR 7**: ~1-2 hours (blend modes)
- **PR 8**: ~3-4 hours (complex event routing)
- **PR 9**: ~3-4 hours (Qt backend integration)
- **PR 10**: ~2-3 hours (Wx backend, similar to Qt)
- **PR 11**: ~2-3 hours (Jupyter backend + CI matrix)
- **PR 12**: ~2 hours (controllers)
- **PR 13**: ~1 hour (polish)

**Total estimated effort: ~25-35 hours**

---

## Dependency Graph

```
PR1 (core-infra)
  ↓
PR2 (bounding-boxes) ←────────┐
  ↓                           │
PR3 (projection) ←───────────┘
  ↓                  ↓
PR4 (camera-vectors)  PR5 (ray-intersection)
  ↓                     ↓
  ↓                   PR8 (event-system)
  ↓                     ↓
  ↓                   PR9 (app-qt)
  ↓                     ↓
  ↓                   PR10 (app-wx)
  ↓                     ↓
  ↓                   PR11 (app-jupyter)
  ↓                     ↓
  └────→ PR12 (controllers)
              ↓
            PR13 (polish)

PR6 (layout) ─────────────────→ PR8
PR7 (blend-modes) ─────────────→ [independent, merge anytime after PR1]
```

---

## Notes

- The `uv.lock` deletion (2400 lines) will auto-regenerate with `uv sync`
- Examples must be updated incrementally as features become available
- Some examples (event_filters.py, blending.py, rgb.py) will only work after their respective PRs
- CI changes mostly happen in PR 11 (full matrix)
- Pre-commit hooks should be run after every commit
- Linting now runs on Windows (for wx support)

---

## Post-Implementation

After all PRs are merged:
1. Update main documentation
2. Write migration guide for v0.X → v0.Y
3. Announce breaking changes in Camera API
4. Consider adding deprecation warnings for removed fields (if feasible)
5. Update examples in documentation
6. Tag a new release

---

## IMPLEMENTATION STATUS (As of 2025-10-02)

**IMPORTANT CONTEXT:**
- The original `events` branch (131 commits ahead of main) contains the FULL implementation of all features
- This branch is being used as a REFERENCE to extract code for incremental PRs
- PRs 1-4 have been successfully extracted, implemented, and tested
- PRs 5-13 remain to be extracted from the `events` branch
- All code can be viewed with: `git show events:path/to/file.py`

### ✅ COMPLETED - PRs 1-4

The following PRs have been fully implemented, tested, and committed to independent branches:

#### PR 1: Core Infrastructure ✅
**Branch:** `events-1-core-infrastructure` (off `main`)
**Commit:** 4649466

**Changes Implemented:**
- Added `pylinalg` to project dependencies in `pyproject.toml`
- Added `pylinalg.*` to mypy type checking ignore list
- Regenerated `uv.lock` with new dependency

**Status:** All tests passing
**Coverage:** 81%
**Validation:** ✅ Tests pass, examples work

---

#### PR 2: Bounding Boxes ✅
**Branch:** `events-2-bounding-boxes` (off `events-1-core-infrastructure`)
**Commit:** 0b34f92

**Changes Implemented:**
- Added `AABB` type alias: `tuple[tuple[float, float, float], tuple[float, float, float]]`
- Added `Node.bounding_box` computed property (aggregates child bounding boxes)
- Implemented `Image.bounding_box` - returns image dimensions with -0.5 offset
- Implemented `Volume.bounding_box` - returns volume dimensions with ZYX swap
- Implemented `Points.bounding_box` - returns point cloud min/max bounds
- Implemented `Camera.bounding_box` - returns None

**New Tests:**
- `tests/model/_nodes/test_image.py` - Image bounding box test
- `tests/model/_nodes/test_volume.py` - Volume bounding box test
- `tests/model/_nodes/test_points.py` - Points bounding box test
- `tests/model/_nodes/test_camera.py` - Camera bounding box test
- `tests/model/_nodes/test_scene.py` - Scene aggregation tests (3 tests)

**Status:** 18 tests passing (7 new)
**Coverage:** 81%
**Validation:** ✅ All bounding box tests pass, existing tests still pass

---

#### PR 3: Projection System ✅ **BREAKING CHANGE**
**Branch:** `events-3-projection-system` (off `events-2-bounding-boxes`)
**Commit:** c26f0fe

**Changes Implemented:**

**New Module:** `src/scenex/utils/projections.py`
- `orthographic(width, height, depth)` - Creates orthographic projection matrix
- `perspective(fov, near, far)` - Creates perspective projection matrix
- `zoom_to_fit(view, type, zoom_factor)` - Adjusts camera to fit scene

**Breaking Changes to Camera:**
- ❌ REMOVED: `Camera.type` field
- ❌ REMOVED: `Camera.zoom` field
- ❌ REMOVED: `Camera.center` field
- ✅ ADDED: `Camera.projection: Transform` field (default: orthographic 2x2x2)

**Adaptor Updates:**
- Simplified `_pygfx/_camera.py` to use projection matrices
  - Removed `pygfx_controller` attribute
  - Removed `_snx_set_zoom`, `_snx_set_center`, `_snx_set_type` methods
  - Added `_snx_set_projection` method
- Simplified `_vispy/_camera.py` with proper projection handling
  - Added `_set_view()` method for NDC transform
  - Added `_snx_set_projection` method
  - Added `_update_vispy_node_tform()` to compose transforms

**Base Adaptor Changes:**
- Updated `CameraAdaptor` protocol in `_base.py`
  - Removed outdated methods
  - Added `_snx_set_projection` abstract method

**Examples Updated:**
- `examples/basic_scene.py` - Now uses `zoom_to_fit(view)`
- `examples/basic_volume.py` - Now uses `zoom_to_fit(view, type="perspective")`

**Util Updates:**
- `src/scenex/util.py` `show()` function - Now calls `zoom_to_fit()` instead of `cam._snx_zoom_to_fit()`

**New Tests:**
- `tests/utils/test_projections.py` - 8 tests for projection functions
- `tests/adaptors/_pygfx/test_camera.py` - 2 tests for pygfx adaptor
- `tests/adaptors/_vispy/test_camera.py` - 3 tests for vispy adaptor (partial - only basic tests)

**Status:** 28 tests passing (11 new)
**Coverage:** 82%
**Validation:** ✅ All tests pass, both backends work, all examples work

**Migration Required:**
```python
# Old code:
camera = snx.Camera(type="panzoom", zoom=2.0, center=(10, 20, 0))

# New code:
from scenex.utils.projections import orthographic, zoom_to_fit
camera = snx.Camera(
    transform=snx.Transform().translated((10, 20, 0)),
    projection=orthographic(width=0.5, height=0.5)  # zoom=2 → 1/2 width
)
# OR just use:
view = snx.View(scene=scene, camera=snx.Camera())
zoom_to_fit(view)
```

---

#### PR 4: Camera Vector Properties ✅
**Branch:** `events-4-camera-vectors` (off `events-3-projection-system`)
**Commit:** 35fd7ec

**Changes Implemented:**

**New Camera Properties:**
- `Camera.forward` property (getter/setter) - Forward direction as unit vector in world space
- `Camera.up` property (getter/setter) - Up direction as unit vector in world space
- `Camera.look_at(target, up=None)` method - Point camera at target position

**Implementation Details:**
- `forward` getter: Computes from transform by comparing position to (0,0,-1) in local space
- `forward` setter: Uses quaternion rotation from pylinalg to rotate camera around its position
- `up` getter: Computes from transform by comparing (0,1,0) to position in local space
- `up` setter: Uses quaternion rotation to orient camera
- `look_at`: Sets forward direction to point at target, optionally sets up vector
- Identity quaternion check added to avoid divide-by-zero in `quat_to_axis_angle`

**Dependencies Added:**
- Uses `numpy` for vector math
- Uses `pylinalg` for quaternion operations (`quat_from_vecs`, `quat_to_axis_angle`)
- Uses `math` for angle conversions

**Type Definitions Added:**
- `Vector3D = tuple[float, float, float]`
- `Position3D = np.ndarray`

**New Tests:**
- `test_camera_forward()` - Tests default forward direction (-Z)
- `test_camera_up()` - Tests default up direction (+Y)
- `test_camera_set_forward()` - Tests setting forward to +X
- `test_camera_set_up()` - Tests setting up to -X
- `test_camera_look_at()` - Tests looking at origin from (0,0,10)
- `test_camera_look_at_with_up()` - Tests look_at with custom up vector
- `test_camera_look_at_invalid_up()` - Tests error when up parallel to forward

**Status:** 35 tests passing (7 new camera tests)
**Coverage:** 83%
**Validation:** ✅ All tests pass, quaternion math works correctly

---

### 🚧 IN PROGRESS - Not Started

The following PRs are defined in the strategy but have NOT been implemented:

#### PR 5: Ray Intersection (Not Started)
**Branch:** Should be `events-5-ray-intersection` (off `events-4-camera-vectors`)

**Planned Changes:**
- Create `src/scenex/app/events/__init__.py` module
- Create `src/scenex/app/events/_events.py` with basic `Ray` NamedTuple
- Add `Node.passes_through(ray) -> float | None` abstract method
- Implement `Image.passes_through()` with parallelogram intersection
- Implement `Volume.passes_through()` with box intersection
- Implement `Points.passes_through()` with sphere intersection
- Implement `Camera.passes_through()` returning None
- Add tests for ray-object intersection

**Dependencies:** Bounding Boxes (PR 2)

**Blockers:** None - ready to implement

---

#### PR 6: Layout System (Not Started)
**Branch:** Should be `events-6-layout` (off `events-4-camera-vectors`)

**Note:** Layout system already exists in `src/scenex/model/_layout.py` on main branch! This was already implemented in the events branch and somehow merged to main earlier.

**Planned Changes:**
- `Layout` class already exists with position, size, borders, padding, margin
- `View.layout` field already exists
- May just need to add tests and validate Canvas layout management

**Status Check Needed:** Run `git diff events main -- src/scenex/model/_layout.py src/scenex/model/_view.py src/scenex/model/_canvas.py` to see what needs to be done.

**Dependencies:** None

**Blockers:** Need to verify what's already on main vs what's on events

---

#### PR 7: Blend Modes (Not Started)
**Branch:** Should be `events-7-blend-modes` (off `events-6-layout`)

**Planned Changes:**
- Add `BlendMode` enum to `src/scenex/model/_nodes/node.py`
  - Values: OPAQUE, ALPHA, ADDITIVE
- Add `Node.blending` field (default: `BlendMode.OPAQUE`)
- Update adaptors:
  - `src/scenex/adaptors/_pygfx/_image.py`
  - `src/scenex/adaptors/_pygfx/_volume.py`
  - `src/scenex/adaptors/_vispy/_image.py`
  - `src/scenex/adaptors/_vispy/_volume.py`
- Create `examples/blending.py`
- Add blending tests

**Dependencies:** None (independent feature)

**Blockers:** None - ready to implement

---

### ⏭️ NOT STARTED - PRs 8-13

The following PRs remain completely unimplemented and are defined in the original strategy:

- **PR 8:** Event System Core - Event classes, event filtering, Canvas.handle()
- **PR 9:** App Abstraction (Qt) - Qt backend with event translation
- **PR 10:** App Abstraction (Wx) - Wx backend implementation
- **PR 11:** App Abstraction (Jupyter) - Jupyter backend + full CI matrix
- **PR 12:** Controllers - OrbitController, PanZoomController
- **PR 13:** Polish - RGB image fixes, final cleanup

---

## Branch Structure (Current State)

```
main
  └─ events-1-core-infrastructure (✅ Committed: 4649466)
      └─ events-2-bounding-boxes (✅ Committed: 0b34f92)
          └─ events-3-projection-system (✅ Committed: c26f0fe) [BREAKING]
              └─ events-4-camera-vectors (✅ Committed: 35fd7ec)
                  └─ [NEXT: events-5-ray-intersection - NOT CREATED]
                      └─ [events-6-layout - NOT CREATED]
                          └─ [events-7-blend-modes - NOT CREATED]
                              └─ ... PRs 8-13
```

**Current Branch:** `events-4-camera-vectors`
**Working Directory Status:** Clean (all changes committed)
**Test Status:** 35 passing, 3 skipped, 83% coverage

**READY FOR HANDOFF:** This report contains all information needed to continue from PR 5 onwards. The next agent should:
1. Read the "Next Steps for Continuation" section below
2. Start with PR 5 (Ray Intersection) - fully documented with commands
3. Reference the `events` branch for implementation details: `git show events:path/to/file.py`

---

## Key Implementation Notes

### Things That Worked Well
1. **Pylinalg integration** - Quaternion math for camera rotations works perfectly
2. **Projection system** - Clean separation of camera position vs view frustum
3. **zoom_to_fit()** - Replaced backend-specific zoom methods successfully
4. **Test coverage** - Each PR added comprehensive tests before proceeding

### Issues Encountered & Resolved
1. **Identity quaternion edge case** - Had to add `np.allclose()` check before calling `quat_to_axis_angle()` to avoid division by zero
2. **Pygfx projection matrix attribute** - Used `getattr()` in tests to avoid type checking issues with pygfx's dynamic attributes
3. **Type ignore comments** - Had to remove unused type:ignore comments to pass mypy
4. **Vispy controller removal** - Old controller-based camera was fully replaced with projection matrix approach

### Issues Remaining
1. **Layout system confusion** - Layout appears to already exist on main branch, need to verify what's needed
2. **Event system dependency** - PRs 5-13 all depend on the event system being in place
3. **CI matrix expansion** - PR 11 will add significant CI complexity (Qt × Wx × Jupyter × pygfx × vispy)

---

## Next Steps for Continuation

### Immediate Next PR (PR 5: Ray Intersection)

1. **Create branch:**
   ```bash
   git checkout events-4-camera-vectors
   git checkout -b events-5-ray-intersection
   ```

2. **Extract Ray implementation from events branch:**
   ```bash
   git show events:src/scenex/app/events/_events.py | head -n 100
   ```

3. **Implement in order:**
   - Create `src/scenex/app/__init__.py`
   - Create `src/scenex/app/events/__init__.py`
   - Create `src/scenex/app/events/_events.py` with basic Ray NamedTuple
   - Add `passes_through()` to all node types
   - Add intersection tests
   - Run `uv run pytest --cov -x`
   - Commit: "Add ray intersection system"

4. **Test command:**
   ```bash
   uv run pytest tests/model/_nodes/ -v -k "passes_through or ray"
   ```

### For Layout System (PR 6)

1. **First, check what exists:**
   ```bash
   git diff events main -- src/scenex/model/_layout.py
   git diff events main -- src/scenex/model/_view.py
   git diff events main -- src/scenex/model/_canvas.py
   ```

2. **If layout already exists on main:**
   - May only need to add tests
   - Verify `View.layout` field exists
   - Verify Canvas layout recomputation exists
   - Add `tests/model/test_layout.py`

3. **If layout missing:**
   - Follow the full PR 6 plan in this document

### For Blend Modes (PR 7)

This is independent of events, can be done anytime after PR 1.

---

## Important Commands Reference

### Testing
```bash
# Run all tests with coverage
uv run pytest --cov -x

# Run specific test file
uv run pytest tests/model/_nodes/test_camera.py -v

# Run tests matching pattern
uv run pytest -k "camera" -v

# Check coverage percentage
uv run pytest --cov 2>&1 | tail -n 20
```

### Code Quality
```bash
# Run pre-commit hooks manually
pre-commit run -a

# Format code
ruff format

# Lint code
ruff check --fix

# Type check
uv run mypy src/
uv run pyright
```

### Branch Management
```bash
# View all events-* branches
git branch | grep events

# See diff between branches
git diff events-3-projection-system events-4-camera-vectors --stat

# See full diff for specific PR
git diff events-3-projection-system events-4-camera-vectors

# Extract file from events branch
git show events:path/to/file.py > /tmp/file.py
```

### Useful Git Commands
```bash
# See commits in events not in main
git log main..events --oneline

# Cherry-pick specific commit
git cherry-pick <commit-hash>

# View changes in a commit
git show <commit-hash>

# View file at specific commit
git show <commit-hash>:path/to/file.py
```

---

## Test Status Summary

| PR | Tests Added | Tests Passing | Coverage | Status |
|----|-------------|---------------|----------|--------|
| PR 1 | 0 | 11 | 81% | ✅ Complete |
| PR 2 | 7 | 18 | 81% | ✅ Complete |
| PR 3 | 11 | 28 | 82% | ✅ Complete |
| PR 4 | 7 | 35 | 83% | ✅ Complete |
| PR 5 | TBD | - | - | ❌ Not Started |
| PR 6 | TBD | - | - | ❌ Not Started |
| PR 7 | TBD | - | - | ❌ Not Started |
| PR 8-13 | TBD | - | - | ❌ Not Started |

**Current Total:** 35 tests passing, 3 skipped, 83% coverage

---

## Files Modified So Far

### PR 1 (Core Infrastructure)
- `pyproject.toml` - Added pylinalg dependency
- `uv.lock` - Regenerated with new dependency

### PR 2 (Bounding Boxes)
- `src/scenex/model/_nodes/node.py` - Added AABB type, bounding_box property
- `src/scenex/model/_nodes/image.py` - Added bounding_box implementation
- `src/scenex/model/_nodes/volume.py` - Added bounding_box implementation
- `src/scenex/model/_nodes/points.py` - Added bounding_box implementation
- `src/scenex/model/_nodes/camera.py` - Added bounding_box (returns None)
- `tests/model/_nodes/__init__.py` - Created
- `tests/model/_nodes/test_image.py` - Created
- `tests/model/_nodes/test_volume.py` - Created
- `tests/model/_nodes/test_points.py` - Created
- `tests/model/_nodes/test_camera.py` - Created
- `tests/model/_nodes/test_scene.py` - Created

### PR 3 (Projection System)
- `src/scenex/utils/__init__.py` - Created
- `src/scenex/utils/projections.py` - Created (orthographic, perspective, zoom_to_fit)
- `src/scenex/model/_nodes/camera.py` - Removed type/zoom/center, added projection
- `src/scenex/model/__init__.py` - Removed CameraType export
- `src/scenex/adaptors/_base.py` - Updated CameraAdaptor protocol
- `src/scenex/adaptors/_pygfx/_camera.py` - Simplified to use projection matrices
- `src/scenex/adaptors/_pygfx/_view.py` - Removed controller registration
- `src/scenex/adaptors/_vispy/_camera.py` - Rewritten with projection support
- `src/scenex/util.py` - Updated show() to use zoom_to_fit
- `examples/basic_scene.py` - Updated to use zoom_to_fit
- `examples/basic_volume.py` - Updated to use perspective projection
- `tests/utils/__init__.py` - Created
- `tests/utils/test_projections.py` - Created (8 tests)
- `tests/adaptors/_pygfx/test_camera.py` - Created (2 tests)
- `tests/adaptors/_vispy/test_camera.py` - Created (3 tests)

### PR 4 (Camera Vector Properties)
- `src/scenex/model/_nodes/camera.py` - Added forward/up properties, look_at method
- `tests/model/_nodes/test_camera.py` - Added 7 new tests for vectors/look_at

---

## Recommendations for Next Agent

1. **Start with PR 5 (Ray Intersection)** - It's well-defined and has no blockers
2. **Investigate Layout before PR 6** - Check if it's already on main
3. **Consider combining PRs** - PRs 5-7 could potentially be one PR if small enough
4. **Watch for event system complexity** - PRs 8-13 are much more complex
5. **Test incrementally** - Run tests after each file change, not just at the end
6. **Keep commits atomic** - One clear purpose per commit
7. **Update this document** - Add notes as you go for the next person
