import importlib.metadata
import sys
from pathlib import Path
from unittest.mock import patch

import pytest
from errbot.utils import entry_point_plugins, find_roots
from pyfiglet import Figlet

pytest_plugins = ["errbot.backends.test"]


class TestPackaging:
    def test_entry_point_registered(self):
        eps = importlib.metadata.entry_points(group="errbot.plugins")
        names = [ep.name for ep in eps]
        assert "asciiart" in names

        ep = next(ep for ep in eps if ep.name == "asciiart")
        plugin_cls = ep.load()
        assert plugin_cls.__name__ == "AsciiArt"

    def test_entry_point_discovers_plug_file(self):
        paths = entry_point_plugins("errbot.plugins")
        plug_files = [Path(p) / "asciiart.plug" for p in paths if (Path(p) / "asciiart.plug").exists()]
        assert plug_files, "Expected asciiart.plug to be discoverable via errbot.plugins entry point"

    def test_repo_root_discovers_plug_file(self):
        repo_root = Path(__file__).resolve().parent.parent
        roots = find_roots(str(repo_root))
        expected = str(repo_root / "src" / "asciiart")
        assert expected in roots


class TestAsciiArtCommands:
    def _plugin_module(self, testbot):
        plugin = testbot.bot.plugin_manager.plugins["AsciiArt"]
        return plugin, sys.modules[plugin.__class__.__module__]

    def test_plugin_loads_and_shows_in_status(self, testbot):
        testbot.push_message("!status plugins")
        assert "AsciiArt" in testbot.pop_message()

    def test_help_shows_big_command(self, testbot):
        testbot.push_message("!help AsciiArt")
        response = testbot.pop_message()
        assert "big" in response
        assert "Generates a big version of what you want to say." in response

    @pytest.mark.parametrize("text", ["hello", "Errbot 3.12!"])
    def test_big_renders_figlet_slant_output(self, testbot, text):
        expected = Figlet(font="slant").renderText(text)
        testbot.push_message(f"!big {text}")
        response = testbot.pop_message()
        assert response.strip() == expected.strip()

    def test_big_uses_slant_font_and_code_block(self, testbot):
        plugin, mod = self._plugin_module(testbot)
        with patch.object(mod, "Figlet") as mock_figlet:
            mock_figlet.return_value.renderText.return_value = "BIG TEXT"
            raw = plugin.big(None, "hi")
            assert raw == "```\nBIG TEXT\n```"

            testbot.push_message("!big hi")
            response = testbot.pop_message()

        assert mock_figlet.call_count == 2
        mock_figlet.assert_called_with(font="slant")
        mock_figlet.return_value.renderText.assert_called_with("hi")
        assert "BIG TEXT" in response

    @pytest.mark.parametrize("cmd", ["!big", "!big    "])
    def test_big_empty_args(self, testbot, cmd):
        testbot.push_message(cmd)
        response = testbot.pop_message()
        assert "Please provide some text to render." in response
