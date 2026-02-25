"""Terminal management and cross-platform abstractions."""

import os
import sys
import time
from contextlib import contextmanager
from dataclasses import dataclass
from enum import Enum
from typing import Any

# Platform-specific imports
if os.name == "nt":  # Windows
    pass
else:  # Unix-like (Linux, macOS)
    import select
    import termios
    import tty


class Color(Enum):
    """ANSI color codes for terminal output."""

    BLACK = 30
    RED = 31
    GREEN = 32
    YELLOW = 33
    BLUE = 34
    MAGENTA = 35
    CYAN = 36
    WHITE = 37
    BRIGHT_BLACK = 90
    BRIGHT_RED = 91
    BRIGHT_GREEN = 92
    BRIGHT_YELLOW = 93
    BRIGHT_BLUE = 94
    BRIGHT_MAGENTA = 95
    BRIGHT_CYAN = 96
    BRIGHT_WHITE = 97
    RESET = 0


@dataclass(frozen=True)
class TerminalSize:
    """Terminal dimensions."""

    width: int
    height: int

    def __post_init__(self) -> None:
        """Validate terminal size."""
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Terminal dimensions must be positive")


class TerminalManager:
    """Manages terminal state and operations across platforms."""

    def __init__(self) -> None:
        """Initialize the terminal manager."""
        self._original_settings: Any = None
        self._in_raw_mode = False

    def get_size(self) -> TerminalSize:
        """Get the current terminal size.

        Returns:
            TerminalSize object with current dimensions.

        Raises:
            OSError: If terminal size cannot be determined.
        """
        try:
            size = os.get_terminal_size()
            return TerminalSize(width=size.columns, height=size.lines)
        except OSError as e:
            raise OSError(f"Failed to get terminal size: {e}") from e

    def clear_screen(self) -> None:
        """Clear the terminal screen."""
        if os.name == "nt":
            os.system("cls")
        else:
            sys.stdout.write("\033[2J")
            sys.stdout.flush()

    def hide_cursor(self) -> None:
        """Hide the terminal cursor."""
        sys.stdout.write("\033[?25l")
        sys.stdout.flush()

    def show_cursor(self) -> None:
        """Show the terminal cursor."""
        sys.stdout.write("\033[?25h")
        sys.stdout.flush()

    def move_cursor(self, x: int, y: int) -> None:
        """Move cursor to specified position.

        Args:
            x: Column position (0-based).
            y: Row position (0-based).
        """
        sys.stdout.write(f"\033[{y + 1};{x + 1}H")

    def set_color(self, color: Color, bright: bool = False) -> None:
        """Set the terminal text color.

        Args:
            color: Color to set.
            bright: Whether to use bright variant.
        """
        if bright and color.value < 90:
            code = color.value + 60
        else:
            code = color.value
        sys.stdout.write(f"\033[{code}m")

    def reset_color(self) -> None:
        """Reset terminal color to default."""
        sys.stdout.write(f"\033[{Color.RESET.value}m")

    def write_at(self, x: int, y: int, text: str, color: Color | None = None) -> None:
        """Write text at specified position with optional color.

        Args:
            x: Column position (0-based).
            y: Row position (0-based).
            text: Text to write.
            color: Optional color for the text.
        """
        self.move_cursor(x, y)
        if color:
            self.set_color(color)
        sys.stdout.write(text)
        if color:
            self.reset_color()
        sys.stdout.flush()

    def enable_raw_mode(self) -> None:
        """Enable raw mode for immediate key detection (Unix-like systems)."""
        if os.name != "nt" and not self._in_raw_mode:
            self._original_settings = termios.tcgetattr(sys.stdin)
            tty.setraw(sys.stdin.fileno())
            self._in_raw_mode = True

    def disable_raw_mode(self) -> None:
        """Disable raw mode and restore original terminal settings."""
        if os.name != "nt" and self._in_raw_mode and self._original_settings:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self._original_settings)
            self._in_raw_mode = False

    def key_pressed(self) -> bool:
        """Check if a key has been pressed without blocking.

        Returns:
            True if a key is available to read, False otherwise.
        """
        if os.name == "nt":
            import msvcrt
            return bool(msvcrt.kbhit())  # type: ignore
        else:
            return select.select([sys.stdin], [], [], 0)[0] != []

    def read_key(self) -> str | None:
        """Read a single key press without blocking.

        Returns:
            The key pressed as a string, or None if no key was pressed.
        """
        if not self.key_pressed():
            return None

        if os.name == "nt":
            import msvcrt
            char = msvcrt.getch()  # type: ignore
            try:
                return char.decode("utf-8")  # type: ignore
            except (UnicodeDecodeError, AttributeError):
                return str(char)
        else:
            return sys.stdin.read(1)

    @contextmanager
    def managed_screen(self) -> Any:
        """Context manager for screen operations.

        Handles setup and cleanup of terminal state.
        """
        try:
            self.enable_raw_mode()
            self.hide_cursor()
            self.clear_screen()
            yield self
        finally:
            self.show_cursor()
            self.disable_raw_mode()
            self.reset_color()
            self.clear_screen()


class FrameRateController:
    """Controls animation frame rate."""

    def __init__(self, target_fps: int = 30) -> None:
        """Initialize frame rate controller.

        Args:
            target_fps: Target frames per second.
        """
        if target_fps <= 0:
            raise ValueError("FPS must be positive")
        self.target_fps = target_fps
        self.frame_time = 1.0 / target_fps
        self._last_frame_time = time.time()

    def wait(self) -> None:
        """Wait to maintain target frame rate."""
        current_time = time.time()
        elapsed = current_time - self._last_frame_time

        if elapsed < self.frame_time:
            time.sleep(self.frame_time - elapsed)

        self._last_frame_time = time.time()

    @property
    def fps(self) -> int:
        """Get target FPS."""
        return self.target_fps

    @fps.setter
    def fps(self, value: int) -> None:
        """Set target FPS."""
        if value <= 0:
            raise ValueError("FPS must be positive")
        self.target_fps = value
        self.frame_time = 1.0 / value
