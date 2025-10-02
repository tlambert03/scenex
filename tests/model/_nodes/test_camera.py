import numpy as np
import pytest

import scenex as snx
from scenex.app.events import Ray


def test_camera_bounding_box() -> None:
    """Test that camera bounding box returns None."""
    camera = snx.Camera()
    assert camera.bounding_box is None


def test_camera_forward() -> None:
    """Test camera forward vector."""
    camera = snx.Camera()
    # Default camera faces -Z direction
    forward = camera.forward
    assert forward[0] == pytest.approx(0.0, abs=0.01)
    assert forward[1] == pytest.approx(0.0, abs=0.01)
    assert forward[2] == pytest.approx(-1.0, abs=0.01)


def test_camera_up() -> None:
    """Test camera up vector."""
    camera = snx.Camera()
    # Default camera up is +Y direction
    up = camera.up
    assert up[0] == pytest.approx(0.0, abs=0.01)
    assert up[1] == pytest.approx(1.0, abs=0.01)
    assert up[2] == pytest.approx(0.0, abs=0.01)


def test_camera_set_forward() -> None:
    """Test setting camera forward vector."""
    camera = snx.Camera()
    # Point camera in +X direction
    camera.forward = (1.0, 0.0, 0.0)
    forward = camera.forward
    assert forward[0] == pytest.approx(1.0, abs=0.01)
    assert forward[1] == pytest.approx(0.0, abs=0.01)
    assert forward[2] == pytest.approx(0.0, abs=0.01)


def test_camera_set_up() -> None:
    """Test setting camera up vector."""
    camera = snx.Camera()
    # Rotate camera 90 degrees around Z axis so up is -X
    camera.up = (-1.0, 0.0, 0.0)
    up = camera.up
    assert up[0] == pytest.approx(-1.0, abs=0.01)
    assert up[1] == pytest.approx(0.0, abs=0.01)
    assert up[2] == pytest.approx(0.0, abs=0.01)


def test_camera_look_at() -> None:
    """Test camera look_at method."""
    camera = snx.Camera(transform=snx.Transform().translated((0, 0, 10)))

    # Look at origin
    target = np.array([0.0, 0.0, 0.0])
    camera.look_at(target)

    # Camera should now be pointing toward origin (forward should be -Z)
    forward = camera.forward
    assert forward[0] == pytest.approx(0.0, abs=0.01)
    assert forward[1] == pytest.approx(0.0, abs=0.01)
    assert forward[2] == pytest.approx(-1.0, abs=0.01)


def test_camera_look_at_with_up() -> None:
    """Test camera look_at with custom up vector."""
    camera = snx.Camera(transform=snx.Transform().translated((0, 0, 10)))

    # Look at origin with custom perpendicular up vector
    target = np.array([0.0, 0.0, 0.0])
    camera.look_at(target, up=(1.0, 0.0, 0.0))

    # Check up vector was set
    up = camera.up
    assert up[0] == pytest.approx(1.0, abs=0.01)


def test_camera_look_at_invalid_up() -> None:
    """Test camera look_at with invalid up vector."""
    camera = snx.Camera(transform=snx.Transform().translated((0, 0, 10)))
    target = np.array([0.0, 0.0, 0.0])

    # Up vector parallel to forward should raise error
    with pytest.raises(ValueError, match="perpendicular"):
        camera.look_at(target, up=(0.0, 0.0, -1.0))


def test_camera_passes_through() -> None:
    """Test that cameras don't intersect with rays."""
    camera = snx.Camera()
    ray = Ray(origin=(0, 0, 0), direction=(0, 0, 1))
    assert camera.passes_through(ray) is None
