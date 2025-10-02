import scenex as snx


def test_camera_bounding_box() -> None:
    """Test that camera bounding box returns None."""
    camera = snx.Camera()
    assert camera.bounding_box is None
