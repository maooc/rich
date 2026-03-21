import io
import os
import tempfile

import pytest

from rich.style import Style
from rich.theme import Theme, ThemeStack, ThemeStackError


def test_inherit():
    theme = Theme({"warning": "red"})
    assert theme.styles["warning"] == Style(color="red")
    assert theme.styles["dim"] == Style(dim=True)


def test_config():
    theme = Theme({"warning": "red"})
    config = theme.config
    assert "warning = red\n" in config


def test_from_file():
    theme = Theme({"warning": "red"})
    text_file = io.StringIO()
    text_file.write(theme.config)
    text_file.seek(0)

    load_theme = Theme.from_file(text_file)
    assert theme.styles == load_theme.styles


def test_read():
    theme = Theme({"warning": "red"})
    with tempfile.TemporaryDirectory("richtheme") as name:
        filename = os.path.join(name, "theme.cfg")
        with open(filename, "wt") as write_theme:
            write_theme.write(theme.config)
        load_theme = Theme.read(filename)
        assert theme.styles == load_theme.styles


def test_theme_stack():
    theme = Theme({"warning": "red"})
    stack = ThemeStack(theme)
    assert stack.get("warning") == Style.parse("red")
    new_theme = Theme({"warning": "bold yellow"})
    stack.push_theme(new_theme)
    assert stack.get("warning") == Style.parse("bold yellow")
    stack.pop_theme()
    assert stack.get("warning") == Style.parse("red")
    with pytest.raises(ThemeStackError):
        stack.pop_theme()


def test_theme_inheritance_from_base():
    base_theme = Theme({"warning": "red", "error": "bold red"})
    derived_theme = Theme({"warning": "yellow"}, base=base_theme)
    assert derived_theme.styles["warning"] == Style(color="yellow")
    assert derived_theme.styles["error"] == Style(bold=True, color="red")


def test_theme_inheritance_no_inherit():
    theme = Theme({"warning": "red"}, inherit=False)
    assert "warning" in theme.styles
    assert "dim" not in theme.styles


def test_theme_to_json():
    theme = Theme({"warning": "red", "error": "bold red"})
    json_str = theme.to_json()
    assert '"error" : "bold red"' in json_str or '"error": "bold red"' in json_str
    assert '"warning" : "red"' in json_str or '"warning": "red"' in json_str


def test_theme_from_json():
    json_data = '{"warning": "red", "error": "bold red"}'
    theme = Theme.from_json(json_data)
    assert theme.styles["warning"] == Style(color="red")
    assert theme.styles["error"] == Style(bold=True, color="red")


def test_theme_read_and_save_json():
    theme = Theme({"warning": "red", "error": "bold red"})
    with tempfile.TemporaryDirectory("richtheme") as name:
        filename = os.path.join(name, "theme.json")
        theme.save_json(filename)
        loaded_theme = Theme.read_json(filename)
        assert theme.styles["warning"] == loaded_theme.styles["warning"]
        assert theme.styles["error"] == loaded_theme.styles["error"]


def test_theme_from_json_with_base():
    base_theme = Theme({"warning": "red", "error": "bold red"}, inherit=False)
    json_data = '{"warning": "yellow"}'
    theme = Theme.from_json(json_data, base=base_theme)
    assert theme.styles["warning"] == Style(color="yellow")
    assert theme.styles["error"] == Style(bold=True, color="red")


def test_theme_yaml_import_error():
    try:
        import yaml
        pytest.skip("PyYAML is installed, skipping import error test")
    except ImportError:
        with pytest.raises(ImportError):
            Theme.from_yaml("warning: red")


def test_theme_to_yaml_import_error():
    try:
        import yaml
        pytest.skip("PyYAML is installed, skipping import error test")
    except ImportError:
        theme = Theme({"warning": "red"})
        with pytest.raises(ImportError):
            theme.to_yaml()


def test_theme_yaml_roundtrip():
    try:
        import yaml
    except ImportError:
        pytest.skip("PyYAML not installed")
    
    theme = Theme({"warning": "red", "error": "bold red"})
    yaml_str = theme.to_yaml()
    loaded_theme = Theme.from_yaml(yaml_str)
    assert theme.styles["warning"] == loaded_theme.styles["warning"]
    assert theme.styles["error"] == loaded_theme.styles["error"]


def test_theme_yaml_file():
    try:
        import yaml
    except ImportError:
        pytest.skip("PyYAML not installed")
    
    theme = Theme({"warning": "red", "error": "bold red"})
    with tempfile.TemporaryDirectory("richtheme") as name:
        filename = os.path.join(name, "theme.yaml")
        theme.save_yaml(filename)
        loaded_theme = Theme.read_yaml(filename)
        assert theme.styles["warning"] == loaded_theme.styles["warning"]
        assert theme.styles["error"] == loaded_theme.styles["error"]
