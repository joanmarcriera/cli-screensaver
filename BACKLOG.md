# 📋 Backlog

This document tracks planned features, improvements, and ideas for the Terminal Screensaver project.

## 🔴 High Priority

- [x] **Configuration File Support**: Settings can be saved in `~/.config/screensaver/config.json`.
- [ ] **Custom Color Palettes**: Support for defining custom ANSI color schemes in the configuration file.
- [x] **Better Input Handling**: Use `n` to cycle through patterns at runtime.

## 🟡 Medium Priority

- [ ] **New Patterns**:
    - `fire`: Animated fire effect.
    - [x] `rain`: Realistic rain with splashes.
    - [x] `conway`: Conway's Game of Life simulation.
    - `pipes`: Classic Windows-style 3D pipes (ASCII).
- [ ] **Command Aliases**: Provide short commands for popular configurations.
- [ ] **Multi-monitor support**: Detect and handle multiple terminal windows or split panes better.

## 🟢 Low Priority

- [ ] **Sound Effects**: Optional sound effects using system bell or external library (if available).
- [ ] **Recording/Export**: Option to export a few seconds of animation as a GIF.
- [ ] **Benchmark Mode**: Measure and report the actual FPS achieved on various terminal emulators.

## 🧹 Technical Debt / Usability

- [ ] Improve type hinting completeness in all modules.
- [ ] Refactor `TerminalManager` to better handle window resize events across all platforms.
- [ ] Add more comprehensive integration tests for the main application loop.
