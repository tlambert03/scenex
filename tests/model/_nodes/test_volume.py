import cmap
import numpy as np
import pytest

import scenex as snx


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
