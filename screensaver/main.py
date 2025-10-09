"""Main entry point for the terminal screensaver application."""

import argparse
import random
import sys
from typing import NoReturn

from screensaver.base import ScreensaverBase, ScreensaverConfig
from screensaver.patterns import (
    BouncingBallPattern,
    MatrixPattern,
    PlasmaPattern,
    StarfieldPattern,
)
from screensaver.terminal import TerminalManager

# Pattern registry mapping names to classes
PATTERNS: dict[str, type[ScreensaverBase]] = {
    "matrix": MatrixPattern,
    "starfield": StarfieldPattern,
    "bouncing": BouncingBallPattern,
    "plasma": PlasmaPattern,
}


def create_parser() -> argparse.ArgumentParser:
    """Create and configure argument parser.

    Returns:
        Configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        prog="screensaver",
        description="A modern terminal screensaver with multiple animated patterns",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Available Patterns:
  matrix      - Matrix-style falling characters (green rain)
  starfield   - 3D starfield with stars flying towards viewer
  bouncing    - Bouncing balls with physics and trails
  plasma      - Animated plasma effect with colorful waves

Examples:
  screensaver                    # Random pattern at 30 FPS
  screensaver -p matrix          # Matrix pattern
  screensaver -p starfield --fps 60  # Starfield at 60 FPS
  screensaver --no-color         # Monochrome mode
  screensaver --list             # List all available patterns
        """,
    )

    parser.add_argument(
        "-p",
        "--pattern",
        type=str,
        choices=list(PATTERNS.keys()),
        help="Screensaver pattern to use (default: random)",
    )

    parser.add_argument(
        "--fps",
        type=int,
        default=30,
        metavar="N",
        help="Target frames per second (1-120, default: 30)",
    )

    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colors (monochrome mode)",
    )

    parser.add_argument(
        "--list",
        action="store_true",
        help="List all available patterns and exit",
    )

    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version="%(prog)s 1.0.0",
    )

    return parser


def list_patterns() -> None:
    """Print available patterns with descriptions."""
    print("Available Screensaver Patterns:")
    print()
    print("  matrix      - Matrix-style falling green characters")
    print("  starfield   - 3D starfield with depth effect")
    print("  bouncing    - Physics-based bouncing balls with trails")
    print("  plasma      - Animated plasma waves with colors")
    print()


def validate_config(config: ScreensaverConfig) -> None:
    """Validate screensaver configuration.

    Args:
        config: Configuration to validate.

    Raises:
        ValueError: If configuration is invalid.
    """
    if config.fps < 1 or config.fps > 120:
        raise ValueError(f"FPS must be between 1 and 120, got {config.fps}")

    if config.pattern and config.pattern not in PATTERNS:
        available = ", ".join(PATTERNS.keys())
        raise ValueError(
            f"Unknown pattern '{config.pattern}'. Available patterns: {available}"
        )


def create_screensaver(
    terminal: TerminalManager, config: ScreensaverConfig
) -> ScreensaverBase:
    """Create screensaver instance based on configuration.

    Args:
        terminal: Terminal manager instance.
        config: Screensaver configuration.

    Returns:
        Configured screensaver instance.

    Raises:
        ValueError: If pattern is unknown.
    """
    # Determine which pattern to use
    if config.random_pattern or config.pattern is None:
        pattern_name = random.choice(list(PATTERNS.keys()))
        print(f"Selected random pattern: {pattern_name}")
    else:
        pattern_name = config.pattern

    # Get pattern class
    pattern_class = PATTERNS.get(pattern_name)
    if pattern_class is None:
        raise ValueError(f"Unknown pattern: {pattern_name}")

    # Create and return screensaver instance
    return pattern_class(
        terminal=terminal, fps=config.fps, color_enabled=config.color_enabled
    )


def run_screensaver(config: ScreensaverConfig) -> None:
    """Run the screensaver with given configuration.

    Args:
        config: Screensaver configuration.

    Raises:
        OSError: If terminal operations fail.
        ValueError: If configuration is invalid.
    """
    validate_config(config)

    terminal = TerminalManager()

    try:
        screensaver = create_screensaver(terminal, config)
        screensaver.run()
    except OSError as e:
        print(f"Terminal error: {e}", file=sys.stderr)
        raise
    except KeyboardInterrupt:
        # Graceful exit
        pass
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        raise


def main() -> NoReturn:
    """Main entry point for the screensaver application."""
    parser = create_parser()
    args = parser.parse_args()

    # Handle --list flag
    if args.list:
        list_patterns()
        sys.exit(0)

    # Create configuration from arguments
    config = ScreensaverConfig(
        fps=args.fps,
        pattern=args.pattern,
        color_enabled=not args.no_color,
        random_pattern=args.pattern is None,
    )

    try:
        run_screensaver(config)
        sys.exit(0)
    except ValueError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        sys.exit(1)
    except OSError as e:
        print(f"Terminal error: {e}", file=sys.stderr)
        sys.exit(2)
    except KeyboardInterrupt:
        sys.exit(0)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(3)


if __name__ == "__main__":
    main()
