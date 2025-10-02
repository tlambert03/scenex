import cmap
import numpy as np
import pytest

import scenex as snx


@pytest.fixture
def points() -> snx.Points:
    return snx.Points(
        coords=np.array([[0, 0], [10, 20], [5, 15]]),
        size=5,
        face_color=cmap.Color("white"),
        edge_color=cmap.Color("black"),
    )


def test_bounding_box(points: snx.Points) -> None:
    """Test that points bounding box is correct."""
    # Points coords are 2D but bounding box is always 3D
    bb = points.bounding_box
    assert bb[0][0] == 0.0
    assert bb[0][1] == 0.0
    assert bb[1][0] == 10.0
    assert bb[1][1] == 20.0
