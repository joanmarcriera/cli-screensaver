"""Base classes for screensaver implementations."""

import signal
import sys
from abc import ABC, abstractmethod
from typing import Any

from screensaver.terminal import FrameRateController, TerminalManager, TerminalSize


class ScreensaverBase(ABC):
    """Abstract base class for screensaver patterns."""

    def __init__(
        self, terminal: TerminalManager, fps: int = 30, color_enabled: bool = True
    ) -> None:
        """Initialize the screensaver.

        Args:
            terminal: Terminal manager instance.
            fps: Target frames per second.
            color_enabled: Whether to use colors.
        """
        self.terminal = terminal
        self.frame_controller = FrameRateController(target_fps=fps)
        self.color_enabled = color_enabled
        self._running = False
        self._frame_count = 0
        self._size: TerminalSize | None = None

    @property
    def size(self) -> TerminalSize:
        """Get current terminal size, updating if necessary."""
        if self._size is None:
            self._size = self.terminal.get_size()
        return self._size

    def refresh_size(self) -> None:
        """Force refresh of terminal size."""
        self._size = self.terminal.get_size()

    @abstractmethod
    def initialize(self) -> None:
        """Initialize screensaver state.

        Called once before the animation loop starts.
        """
        pass

    @abstractmethod
    def update(self) -> None:
        """Update screensaver state for next frame.

        Called once per frame. Should update internal state but not render.
        """
        pass

    @abstractmethod
    def render(self) -> None:
        """Render the current frame to the terminal.

        Called once per frame after update. Should only perform drawing operations.
        """
        pass

    def cleanup(self) -> None:  # noqa: B027
        """Clean up resources.

        Called when the screensaver is stopping. Override if needed.
        """
        pass

    def on_resize(self) -> None:
        """Handle terminal resize events.

        Called when terminal size changes. Override if needed.
        """
        self.refresh_size()

    def run(self) -> str | None:
        """Run the screensaver main loop.

        Handles initialization, frame timing, input detection, and cleanup.

        Returns:
            Reason for stopping ('quit' or 'next') or None.
        """
        self._running = True
        self._setup_signal_handlers()
        stop_reason = None

        try:
            with self.terminal.managed_screen():
                self.refresh_size()
                self.initialize()

                while self._running:
                    # Check for keyboard input
                    key = self.terminal.read_key()
                    if key:
                        if key.lower() == "n":
                            stop_reason = "next"
                        else:
                            stop_reason = "quit"
                        break

                    # Update and render frame
                    try:
                        self.update()
                        self.render()
                        self._frame_count += 1
                    except Exception as e:
                        # Log error but continue running
                        sys.stderr.write(f"Frame error: {e}\n")

                    # Maintain frame rate
                    self.frame_controller.wait()

        except KeyboardInterrupt:
            # Graceful exit on Ctrl+C
            pass
        finally:
            self._running = False
            self.cleanup()

        return stop_reason

    def stop(self) -> None:
        """Stop the screensaver."""
        self._running = False

    def _setup_signal_handlers(self) -> None:
        """Setup signal handlers for graceful shutdown."""

        def signal_handler(signum: int, frame: Any) -> None:
            """Handle termination signals."""
            self.stop()

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

        # Handle window resize on Unix-like systems
        if hasattr(signal, "SIGWINCH"):

            def resize_handler(signum: int, frame: Any) -> None:
                """Handle terminal resize signal."""
                self.on_resize()

            signal.signal(signal.SIGWINCH, resize_handler)

    @property
    def frame_count(self) -> int:
        """Get the current frame count."""
        return self._frame_count

    @property
    def running(self) -> bool:
        """Check if the screensaver is currently running."""
        return self._running


class ScreensaverConfig:
    """Configuration for screensaver behavior."""

    def __init__(
        self,
        fps: int = 30,
        pattern: str | None = None,
        color_enabled: bool = True,
        random_pattern: bool = False,
    ) -> None:
        """Initialize screensaver configuration.

        Args:
            fps: Target frames per second.
            pattern: Specific pattern name to use.
            color_enabled: Whether to use colors.
            random_pattern: Whether to randomly select a pattern.
        """
        if fps <= 0 or fps > 120:
            raise ValueError("FPS must be between 1 and 120")

        self.fps = fps
        self.pattern = pattern
        self.color_enabled = color_enabled
        self.random_pattern = random_pattern

    def __repr__(self) -> str:
        """Return string representation of config."""
        return (
            f"ScreensaverConfig(fps={self.fps}, pattern={self.pattern!r}, "
            f"color_enabled={self.color_enabled}, random_pattern={self.random_pattern})"
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ScreensaverConfig":
        """Create configuration from a dictionary.

        Args:
            data: Dictionary containing configuration values.

        Returns:
            New ScreensaverConfig instance.
        """
        return cls(
            fps=data.get("fps", 30),
            pattern=data.get("pattern"),
            color_enabled=data.get("color_enabled", True),
            random_pattern=data.get("random_pattern", False),
        )
