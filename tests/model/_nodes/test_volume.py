import cmap
import numpy as np
import pytest

import scenex as snx
from scenex.app.events import Ray


@pytest.fixture
def volume() -> snx.Volume:
    return snx.Volume(
        data=np.random.randint(0, 255, (10, 20, 30), dtype=np.uint8),
        cmap=cmap.Colormap("gray"),
        clims=(0, 255),
    )


def test_bounding_box(volume: snx.Volume) -> None:
    """Test that volume bounding box is correct (with ZYX dimension swap)."""
    # Volume uses ZYX convention, so dimensions are swapped
    exp_bounding_box = np.asarray(((-0.5, -0.5, -0.5), (19.5, 29.5, 9.5)))
    assert np.array_equal(exp_bounding_box, volume.bounding_box)


def test_passes_through(volume: snx.Volume) -> None:
    # Check a ray that passes through the volume hits
    ray = Ray(origin=(10, 15, -1), direction=(0, 0, 1))
    assert volume.passes_through(ray) == 0.5

    # Check a ray that grazes the left edge of the volume hits
    ray = Ray(origin=(-0.5, 0, -1), direction=(0, 0, 1))
    assert volume.passes_through(ray) == 0.5

    # Check a ray that grazes the right edge of the volume misses (the front face)
    ray = Ray(origin=(19.5, 0, -1), direction=(0, 0, 1))
    # Because of symmetry, we miss the front face of the volume but hit the back face
    assert volume.passes_through(ray) == 10.5

    # Check a ray that does not pass through the volume misses
    ray = Ray(origin=(-50, -50, -1), direction=(0, 0, 1))
    assert volume.passes_through(ray) is None
