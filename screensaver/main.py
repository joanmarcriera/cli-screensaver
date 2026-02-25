"""Main entry point for the terminal screensaver application."""

import argparse
import json
import random
import sys
from pathlib import Path
from typing import Any, NoReturn

from screensaver.base import ScreensaverBase, ScreensaverConfig
from screensaver.patterns import (
    BouncingBallPattern,
    ConwayPattern,
    MatrixPattern,
    PlasmaPattern,
    RainPattern,
    StarfieldPattern,
)
from screensaver.terminal import TerminalManager

# Pattern registry mapping names to classes
PATTERNS: dict[str, type[ScreensaverBase]] = {
    "matrix": MatrixPattern,
    "starfield": StarfieldPattern,
    "bouncing": BouncingBallPattern,
    "plasma": PlasmaPattern,
    "conway": ConwayPattern,
    "rain": RainPattern,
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
  conway      - Conway's Game of Life simulation
  rain        - Realistic rain with splashes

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
    print("\033[1mAvailable Screensaver Patterns:\033[0m")
    print()
    print("  \033[32mmatrix\033[0m      - Matrix-style falling green characters")
    print("  \033[32mstarfield\033[0m   - 3D starfield with depth effect")
    print("  \033[32mbouncing\033[0m    - Physics-based bouncing balls with trails")
    print("  \033[32mplasma\033[0m      - Animated plasma waves with colors")
    print("  \033[32mconway\033[0m      - Conway's Game of Life simulation")
    print("  \033[32mrain\033[0m        - Realistic rain with splashes")
    print()
    print("To run a specific pattern, use: \033[1mscreensaver -p <name>\033[0m")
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
    pattern_names = list(PATTERNS.keys())

    while True:
        try:
            screensaver = create_screensaver(terminal, config)
            reason = screensaver.run()

            if reason == "next":
                # Determine current pattern name to find next one
                current_pattern = config.pattern
                if current_pattern is None:
                    for name, cls in PATTERNS.items():
                        if isinstance(screensaver, cls):
                            current_pattern = name
                            break

                if current_pattern in pattern_names:
                    idx = pattern_names.index(current_pattern)
                    next_idx = (idx + 1) % len(pattern_names)
                    config.pattern = pattern_names[next_idx]
                else:
                    config.pattern = pattern_names[0]

                config.random_pattern = False
                continue

            break
        except OSError as e:
            print(f"Terminal error: {e}", file=sys.stderr)
            raise
        except KeyboardInterrupt:
            break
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

    # Load configuration from file if it exists
    config_path = Path.home() / ".config" / "screensaver" / "config.json"
    file_data: dict[str, Any] = {}
    if config_path.exists():
        try:
            with config_path.open() as f:
                file_data = json.load(f)
        except Exception as e:
            print(f"Warning: Failed to load config from {config_path}: {e}", file=sys.stderr)

    # Create configuration from file data
    config = ScreensaverConfig.from_dict(file_data)

    # Override with CLI arguments if provided
    if args.pattern:
        config.pattern = args.pattern
        config.random_pattern = False

    # Check if FPS was explicitly provided via CLI
    fps_provided = False
    for arg in sys.argv:
        if arg.startswith("--fps") or arg == "--fps":
            fps_provided = True
            break
    if fps_provided:
        config.fps = args.fps

    if args.no_color:
        config.color_enabled = False

    # If no pattern specified anywhere, use random
    if config.pattern is None and not config.random_pattern:
        config.random_pattern = True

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
