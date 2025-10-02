import numpy as np

import scenex as snx
from scenex.utils import projections


def test_camera_creation() -> None:
    """Test that vispy camera adaptor can be created."""
    camera = snx.Camera()

    # Get the adaptor (this will create it)
    from scenex.adaptors._vispy._camera import Camera as VispyCamera

    adaptor = VispyCamera(camera)

    assert adaptor._vispy_node is not None


def test_camera_projection() -> None:
    """Test that projection matrix is correctly handled by vispy camera."""
    camera = snx.Camera(projection=projections.orthographic(4, 4, 4))

    from scenex.adaptors._vispy._camera import Camera as VispyCamera

    adaptor = VispyCamera(camera)

    # Trigger projection update
    adaptor._snx_set_projection(camera.projection)

    # Check that internal projection was set
    assert adaptor._projection is not None
    assert np.allclose(adaptor._projection.root, camera.projection.root)


def test_camera_set_view() -> None:
    """Test that _set_view updates the NDC transform."""
    camera = snx.Camera()

    from scenex.adaptors._vispy._camera import Camera as VispyCamera

    adaptor = VispyCamera(camera)

    # Set view size
    adaptor._set_view(800, 600)

    # Check that NDC transform was updated
    assert adaptor._from_NDC is not None
    # The transform should map [-1, -1] to [0, 600] and [1, 1] to [800, 0]
    # This means it's a translation + scale
    result_bottom_left = adaptor._from_NDC.map((-1, -1, 0))
    result_top_right = adaptor._from_NDC.map((1, 1, 0))
    assert result_bottom_left[0] == 0
    assert result_bottom_left[1] == 600
    assert result_top_right[0] == 800
    assert result_top_right[1] == 0
