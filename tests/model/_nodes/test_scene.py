import cmap
import numpy as np
import pytest

import scenex as snx


def test_scene_bounding_box() -> None:
    """Test that scene aggregates child bounding boxes correctly."""
    # Create a scene with multiple children at different positions
    image1 = snx.Image(
        data=np.zeros((10, 10), dtype=np.uint8),
        cmap=cmap.Colormap("gray"),
        transform=snx.Transform().translated((0, 0, 0)),
    )
    image2 = snx.Image(
        data=np.zeros((10, 10), dtype=np.uint8),
        cmap=cmap.Colormap("gray"),
        transform=snx.Transform().translated((20, 20, 0)),
    )

    scene = snx.Scene(children=[image1, image2])

    # Scene should aggregate both bounding boxes
    bb = scene.bounding_box
    assert bb is not None

    # Min should be from image1 at (0,0,0)
    assert bb[0][0] == pytest.approx(-0.5, abs=0.01)
    assert bb[0][1] == pytest.approx(-0.5, abs=0.01)

    # Max should be from image2 at (20,20,0) + (10,10,0)
    assert bb[1][0] == pytest.approx(29.5, abs=0.01)
    assert bb[1][1] == pytest.approx(29.5, abs=0.01)


def test_scene_bounding_box_empty() -> None:
    """Test that empty scene has no bounding box."""
    scene = snx.Scene()
    assert scene.bounding_box is None


def test_scene_bounding_box_with_camera() -> None:
    """Test that cameras don't contribute to scene bounding box."""
    image = snx.Image(
        data=np.zeros((10, 10), dtype=np.uint8),
        cmap=cmap.Colormap("gray"),
    )
    camera = snx.Camera()

    scene = snx.Scene(children=[image, camera])

    # Bounding box should only include the image
    bb = scene.bounding_box
    assert bb is not None
    assert bb[0][0] == pytest.approx(-0.5, abs=0.01)
    assert bb[1][0] == pytest.approx(9.5, abs=0.01)
