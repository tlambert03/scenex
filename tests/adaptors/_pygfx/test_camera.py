import numpy as np

import scenex as snx
from scenex.utils import projections


def test_camera_creation() -> None:
    """Test that pygfx camera adaptor can be created."""
    camera = snx.Camera()

    # Get the adaptor (this will create it)
    from scenex.adaptors._pygfx._camera import Camera as PygfxCamera

    adaptor = PygfxCamera(camera)

    assert adaptor._pygfx_node is not None


def test_camera_projection() -> None:
    """Test that projection matrix is correctly set on pygfx camera."""
    camera = snx.Camera(projection=projections.orthographic(4, 4, 4))

    from scenex.adaptors._pygfx._camera import Camera as PygfxCamera

    adaptor = PygfxCamera(camera)

    # Trigger projection update
    adaptor._snx_set_projection(camera.projection)

    # Check that projection matrix was set
    # Use getattr to avoid type checking issues with pygfx's dynamic attributes
    proj_matrix = getattr(adaptor._pygfx_node, "projection_matrix", None)
    assert proj_matrix is not None
    assert np.allclose(proj_matrix, camera.projection.root)
