from __future__ import annotations

from typing import TYPE_CHECKING, Literal

from pydantic import Field, computed_field

from scenex.utils import projections

from .node import Node

if TYPE_CHECKING:
    from scenex.model._transform import Transform


class Camera(Node):
    """A camera that defines the view and perspective of a scene.

    The camera lives in, and is a child of, a scene graph.  It defines the view
    transformation for the scene, mapping it onto a 2D surface.

    Cameras have two different Transforms. Like all Nodes, it has a transform
    `transform`, describing how local 3D space is mapped to world 3D space. Its other
    transform, `projection`, describes how 2D normalized device coordinates
    {(x, y) | x in [-1, 1], y in [-1, 1]} map to a ray in local 3D space. The inner
    product of these matrices can convert a 2D canvas position to a 3D ray eminating
    from the camera node into the world.

    Following OpenGL convention, a scenex camera uses a right-handed coordinate system,
    where the positive z-axis points out of the screen, the positive x-axis points to
    the right, and the positive y-axis points up.
    """

    node_type: Literal["camera"] = "camera"

    interactive: bool = Field(
        default=True,
        description="Whether the camera responds to user interaction, "
        "such as mouse and keyboard events.",
    )
    projection: Transform = Field(
        default_factory=lambda: projections.orthographic(2, 2, 2),
        description="Describes how 3D points are mapped to a 2D canvas, "
        "default is an orthographic projection of a 2x2x2 cube, centered at (0, 0, 0)",
    )

    @computed_field  # type: ignore[prop-decorator]
    @property
    def bounding_box(self) -> None:
        """Cameras don't have bounding boxes."""
        return None
