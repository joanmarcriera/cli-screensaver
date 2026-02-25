import json
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from screensaver.main import main


class TestConfigLoading:
    @patch("pathlib.Path.home")
    @patch("screensaver.main.run_screensaver")
    def test_load_config_from_file(
        self, mock_run: MagicMock, mock_home: MagicMock, tmp_path: Path
    ) -> None:
        # Setup mock home directory
        mock_home.return_value = tmp_path
        config_dir = tmp_path / ".config" / "screensaver"
        config_dir.mkdir(parents=True)
        config_file = config_dir / "config.json"

        config_data = {"fps": 45, "pattern": "plasma", "color_enabled": False}
        config_file.write_text(json.dumps(config_data))

        # Mock sys.argv to have no arguments except the program name
        with patch.object(sys, "argv", ["screensaver"]):
            with pytest.raises(SystemExit) as e:
                main()
            assert e.value.code == 0

        # Verify run_screensaver was called with config from file
        assert mock_run.called
        config = mock_run.call_args[0][0]
        assert config.fps == 45
        assert config.pattern == "plasma"
        assert config.color_enabled is False

    @patch("pathlib.Path.home")
    @patch("screensaver.main.run_screensaver")
    def test_cli_overrides_config_file(
        self, mock_run: MagicMock, mock_home: MagicMock, tmp_path: Path
    ) -> None:
        mock_home.return_value = tmp_path
        config_dir = tmp_path / ".config" / "screensaver"
        config_dir.mkdir(parents=True)
        config_file = config_dir / "config.json"

        config_data = {"fps": 45, "pattern": "plasma"}
        config_file.write_text(json.dumps(config_data))

        # Mock sys.argv to override pattern and fps
        with patch.object(sys, "argv", ["screensaver", "--pattern", "matrix", "--fps", "60"]):
            with pytest.raises(SystemExit) as e:
                main()
            assert e.value.code == 0

        assert mock_run.called
        config = mock_run.call_args[0][0]
        assert config.fps == 60
        assert config.pattern == "matrix"
