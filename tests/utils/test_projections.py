import cmap
import numpy as np
import pytest

import scenex as snx
from scenex.utils import projections


def test_orthographic() -> None:
    """Test orthographic projection matrix creation."""
    proj = projections.orthographic(width=2, height=2, depth=2)

    # Check it's a Transform
    assert isinstance(proj, snx.Transform)

    # Check basic properties (orthographic scales by 2/width, 2/height, -2/depth)
    expected_scale = np.diag([1.0, 1.0, -1.0, 1.0])
    assert np.allclose(proj.root, expected_scale)


def test_orthographic_default() -> None:
    """Test orthographic with default parameters."""
    proj = projections.orthographic()

    # Default is 1x1x1 cube, so should scale by 2
    expected_scale = np.diag([2.0, 2.0, -2.0, 1.0])
    assert np.allclose(proj.root, expected_scale)


def test_perspective() -> None:
    """Test perspective projection matrix creation."""
    proj = projections.perspective(fov=70, near=1, far=1000)

    # Check it's a Transform
    assert isinstance(proj, snx.Transform)

    # Check that it has the expected structure for a perspective matrix
    # (non-zero in specific positions)
    assert proj.root[0, 0] != 0  # x scaling
    assert proj.root[1, 1] != 0  # y scaling
    assert proj.root[2, 2] != 0  # z scale
    assert proj.root[2, 3] != 0  # z translation
    assert proj.root[3, 2] == -1  # perspective divide


def test_perspective_zero_fov() -> None:
    """Test that perspective with fov=0 raises ValueError."""
    with pytest.raises(ValueError, match="fov>0"):
        projections.perspective(fov=0, near=1, far=1000)


def test_zoom_to_fit_orthographic() -> None:
    """Test zoom_to_fit with orthographic projection."""
    # Create a simple scene with an image
    image = snx.Image(
        data=np.zeros((100, 100), dtype=np.uint8),
        cmap=cmap.Colormap("gray"),
    )
    view = snx.View(scene=snx.Scene(children=[image]))

    # Apply zoom_to_fit
    projections.zoom_to_fit(view, type="orthographic")

    # Check that camera transform and projection were set
    assert view.camera.transform is not None
    assert view.camera.projection is not None

    # Camera should be centered on the image
    camera_pos = view.camera.transform.map((0, 0, 0))
    # Image is centered around (49.5, 49.5, 0) due to -0.5 offset
    assert camera_pos[0] == pytest.approx(49.5, abs=0.1)
    assert camera_pos[1] == pytest.approx(49.5, abs=0.1)


def test_zoom_to_fit_perspective() -> None:
    """Test zoom_to_fit with perspective projection."""
    # Create a simple 3D scene with a volume
    volume = snx.Volume(
        data=np.zeros((10, 10, 10), dtype=np.uint8),
        cmap=cmap.Colormap("gray"),
    )
    view = snx.View(scene=snx.Scene(children=[volume]))

    # Apply zoom_to_fit with perspective
    projections.zoom_to_fit(view, type="perspective")

    # Check that camera transform and projection were set
    assert view.camera.transform is not None
    assert view.camera.projection is not None

    # Camera should be positioned away from the scene in z
    camera_pos = view.camera.transform.map((0, 0, 0))
    # Should be positioned above the scene
    assert camera_pos[2] > 0


def test_zoom_to_fit_empty_scene() -> None:
    """Test zoom_to_fit with an empty scene."""
    view = snx.View(scene=snx.Scene())

    # Should not raise, just use defaults
    projections.zoom_to_fit(view, type="orthographic")

    assert view.camera.transform is not None
    assert view.camera.projection is not None


def test_zoom_to_fit_invalid_type() -> None:
    """Test zoom_to_fit with invalid projection type."""
    view = snx.View(scene=snx.Scene())

    with pytest.raises(TypeError, match="Unrecognized projection type"):
        projections.zoom_to_fit(view, type="invalid")  # type: ignore
