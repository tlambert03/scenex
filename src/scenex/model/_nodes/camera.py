from __future__ import annotations

import math
from typing import TYPE_CHECKING, Literal

import numpy as np
import pylinalg as la
from pydantic import Field, computed_field

from scenex.utils import projections

from .node import Node

if TYPE_CHECKING:
    from scenex.app.events import Ray
    from scenex.model._transform import Transform

Vector3D = tuple[float, float, float]
Position3D = np.ndarray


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

    def passes_through(self, ray: Ray) -> float | None:
        # Cameras are not rendered objects
        return None

    @property
    def forward(self) -> Vector3D:
        """The forward direction of the camera in world space, as a unit vector."""
        position = self.transform.map((0, 0, 0))[:3]
        further = self.transform.map((0, 0, -1))[:3]
        vector = further - position
        return tuple(vector / np.linalg.norm(vector))

    @forward.setter
    def forward(self, arg: Vector3D) -> None:
        """Sets the forward direction of the camera."""
        # Compute the quaternion needed to rotate from the current forward direction to
        # the desired forward direction
        dot_product = np.dot(self.forward, arg)
        if np.abs(dot_product - 1) < 1e-6:
            return  # No change needed
        rot_quat = la.quat_from_vecs(self.forward, arg)

        # Check if rotation quaternion is identity (no rotation needed)
        if np.allclose(rot_quat, [0, 0, 0, 1], atol=1e-6):
            return

        rot_axis, rot_angle = la.quat_to_axis_angle(rot_quat)

        # Rotate around the camera's current position
        position = self.transform.map((0, 0, 0))[:3]
        self.transform = (
            self.transform.translated(-position)
            .rotated(rot_angle * 180 / math.pi, rot_axis)
            .translated(position)
        )

    @property
    def up(self) -> Vector3D:
        """The up direction of the camera in world space, as a unit vector."""
        return tuple(self.transform.map((0, 1, 0)) - self.transform.map((0, 0, 0)))[:3]

    @up.setter
    def up(self, arg: Vector3D) -> None:
        """Sets the up direction of the camera.

        Does not affect the forward direction of the camera so long as the new up
        direction is perpendicular to the existing forward direction.
        """
        dot_product = np.dot(self.up, arg)
        if np.abs(dot_product - 1) < 1e-6:
            return  # No change needed
        # Compute the quaternion needed to rotate from the current up direction to
        # the desired up direction
        rot_quat = la.quat_from_vecs(self.up, arg)

        # Check if rotation quaternion is identity (no rotation needed)
        if np.allclose(rot_quat, [0, 0, 0, 1], atol=1e-6):
            return

        rot_axis, rot_angle = la.quat_to_axis_angle(rot_quat)

        # Rotate around the camera's current position
        position = self.transform.map((0, 0, 0))[:3]
        self.transform = (
            self.transform.translated(-position)
            .rotated(rot_angle * 180 / math.pi, rot_axis)
            .translated(position)
        )

    def look_at(self, target: Position3D, /, *, up: Vector3D | None = None) -> None:
        """Adjusts the camera to look at a target point in the world.

        Parameters
        ----------
        target: Position3D
            The position in 3D space that the camera should look at.
        up: Vector3D, optional
            The up direction for the camera. If provided, this vector must be
            perpendicular to the forward vector that results from looking at target.
        """
        position = self.transform.map((0, 0, 0))[:3]
        self.forward = tuple(target - position)
        if up is not None:
            if np.linalg.norm(up) == 0:
                raise ValueError("Up vector must be non-zero.")
            if np.abs(np.dot(self.forward, up)) > 1e-6:
                raise ValueError("Up vector must be perpendicular to forward vector.")
            self.up = up
