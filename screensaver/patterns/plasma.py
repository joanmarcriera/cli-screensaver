"""Plasma effect pattern with colorful waves."""

import math

from screensaver.base import ScreensaverBase
from screensaver.terminal import Color, TerminalManager


class PlasmaPattern(ScreensaverBase):
    """Animated plasma effect with mathematical wave functions."""

    GRADIENT_CHARS = [" ", ".", ":", "-", "=", "+", "*", "#", "%", "@"]
    GRADIENT_COLORS = [
        Color.BLUE,
        Color.CYAN,
        Color.GREEN,
        Color.YELLOW,
        Color.RED,
        Color.MAGENTA,
        Color.BLUE,
    ]

    def __init__(
        self, terminal: TerminalManager, fps: int = 30, color_enabled: bool = True
    ) -> None:
        """Initialize Plasma pattern.

        Args:
            terminal: Terminal manager instance.
            fps: Target frames per second.
            color_enabled: Whether to use colors.
        """
        super().__init__(terminal, fps, color_enabled)
        self.time = 0.0

    def initialize(self) -> None:
        """Initialize plasma state."""
        self.time = 0.0

    def update(self) -> None:
        """Update plasma animation time."""
        self.time += 0.05

    def _calculate_plasma_value(self, x: float, y: float) -> float:
        """Calculate plasma value at given coordinates using wave interference.

        This method combines four different sine waves to create a complex,
        non-repeating interference pattern:
        1. A horizontal wave based on X and time.
        2. A vertical wave based on Y and time.
        3. A diagonal wave based on X, Y, and time.
        4. A radial wave based on the distance from the origin and time.

        Args:
            x: X coordinate (normalized 0-1).
            y: Y coordinate (normalized 0-1).

        Returns:
            Plasma value between 0 and 1, where 0.5 is the neutral point.
        """
        # Multiple sine waves create interference patterns
        value = 0.0
        value += math.sin(x * 10.0 + self.time)
        value += math.sin(y * 10.0 + self.time)
        value += math.sin((x + y) * 10.0 + self.time)
        value += math.sin(math.sqrt(x * x + y * y) * 10.0 + self.time)

        # Normalize from [-4, 4] to [0, 1] range
        return (value + 4.0) / 8.0

    def render(self) -> None:
        """Render the plasma effect."""
        size = self.size

        for y in range(size.height):
            for x in range(size.width):
                # Normalize coordinates to 0-1 range
                norm_x = x / size.width
                norm_y = y / size.height

                # Calculate plasma value
                value = self._calculate_plasma_value(norm_x, norm_y)

                # Map to character and color
                char_idx = int(value * (len(self.GRADIENT_CHARS) - 1))
                char = self.GRADIENT_CHARS[char_idx]

                if self.color_enabled:
                    color_idx = int(value * (len(self.GRADIENT_COLORS) - 1))
                    color = self.GRADIENT_COLORS[color_idx]
                else:
                    color = None

                self.terminal.write_at(x, y, char, color)

    def on_resize(self) -> None:
        """Handle terminal resize."""
        super().on_resize()
        # No need to reinitialize, plasma adapts automatically
