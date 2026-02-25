"""Starfield pattern with moving stars."""

import random
from dataclasses import dataclass

from screensaver.base import ScreensaverBase
from screensaver.terminal import Color, TerminalManager


@dataclass
class Star:
    """Represents a single star in the starfield."""

    x: float
    y: float
    z: float
    prev_x: int
    prev_y: int

    def update(self, speed: float) -> None:
        """Update star position moving towards viewer."""
        self.z -= speed
        if self.z <= 0:
            self.z = 1.0


class StarfieldPattern(ScreensaverBase):
    """3D starfield screensaver with stars flying towards the viewer.

    This pattern creates a sense of depth by projecting 3D star coordinates
    onto the 2D terminal grid. Stars appear to originate from the center
    and accelerate towards the edges of the screen.
    """

    def __init__(
        self,
        terminal: TerminalManager,
        fps: int = 30,
        color_enabled: bool = True,
        num_stars: int = 100,
        speed: float = 0.05,
    ) -> None:
        """Initialize Starfield pattern.

        Args:
            terminal: Terminal manager instance.
            fps: Target frames per second.
            color_enabled: Whether to use colors.
            num_stars: Number of stars to display.
            speed: Speed of star movement.
        """
        super().__init__(terminal, fps, color_enabled)
        self.num_stars = num_stars
        self.speed = speed
        self.stars: list[Star] = []

    def initialize(self) -> None:
        """Initialize stars."""
        self.stars = []

        for _ in range(self.num_stars):
            x = random.uniform(-1, 1)
            y = random.uniform(-1, 1)
            z = random.uniform(0.1, 1.0)
            self.stars.append(Star(x=x, y=y, z=z, prev_x=-1, prev_y=-1))

    def update(self) -> None:
        """Update all stars."""
        size = self.size
        center_x = size.width / 2
        center_y = size.height / 2

        for star in self.stars:
            # Store previous position for clearing
            star.prev_x = int(center_x + (star.x / star.z) * center_x)
            star.prev_y = int(center_y + (star.y / star.z) * center_y)

            # Update position
            star.update(self.speed)

            # Reset star if it goes off screen or too close
            if star.z <= 0.01:
                star.x = random.uniform(-1, 1)
                star.y = random.uniform(-1, 1)
                star.z = 1.0

    def render(self) -> None:
        """Render the starfield."""
        size = self.size
        center_x = size.width / 2
        center_y = size.height / 2

        for star in self.stars:
            # Clear previous position
            if 0 <= star.prev_x < size.width and 0 <= star.prev_y < size.height:
                self.terminal.write_at(star.prev_x, star.prev_y, " ")

            # Calculate projected position
            screen_x = int(center_x + (star.x / star.z) * center_x)
            screen_y = int(center_y + (star.y / star.z) * center_y)

            # Draw star if on screen
            if 0 <= screen_x < size.width and 0 <= screen_y < size.height:
                # Closer stars are brighter
                if star.z < 0.3:
                    char = "*"
                    color = Color.BRIGHT_WHITE if self.color_enabled else None
                elif star.z < 0.6:
                    char = "+"
                    color = Color.WHITE if self.color_enabled else None
                else:
                    char = "."
                    color = Color.BRIGHT_BLACK if self.color_enabled else None

                self.terminal.write_at(screen_x, screen_y, char, color)

    def on_resize(self) -> None:
        """Handle terminal resize."""
        super().on_resize()
        # Keep stars but they'll adjust to new center
