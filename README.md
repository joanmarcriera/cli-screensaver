# Terminal Screensaver

A simple terminal screensaver written in Python with multiple animated patterns.

## Quick Start

```bash
# Run the screensaver (no installation needed)
python3 run_screensaver.py

# Run specific pattern
python3 run_screensaver.py -p matrix
python3 run_screensaver.py -p starfield
python3 run_screensaver.py -p bouncing
python3 run_screensaver.py -p plasma

# List available patterns
python3 run_screensaver.py --list
```

Press any key or Ctrl+C to exit.

## Features

- 4 animated patterns (Matrix, Starfield, Bouncing Ball, Plasma)
- Cross-platform (Linux, macOS, Windows)
- Configurable FPS and colors

## Options

```
-p, --pattern PATTERN   Choose pattern: matrix, starfield, bouncing, plasma
--fps N                 Frame rate (1-120, default: 30)
--no-color              Monochrome mode
--list                  List patterns
-h, --help              Show help
```

## Future Ideas

- Additional patterns (fire, rain, Conway's Game of Life)
- Configuration file support
- Custom color schemes
- Save/load pattern preferences
- Sound effects (optional)
- Multi-monitor support
