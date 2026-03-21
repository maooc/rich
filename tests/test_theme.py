import io
import json
import os
import tempfile

import pytest

from rich.style import Style
from rich.theme import Theme, ThemeStack, ThemeStackError

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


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


def test_to_dict():
    """Test converting theme to dictionary format."""
    styles = {"warning": "red", "success": "green bold"}
    theme = Theme(styles, inherit=False)
    theme_dict = theme.to_dict()
    assert theme_dict["warning"] == "red"
    assert theme_dict["success"] == "bold green"


def test_to_json():
    """Test serializing theme to JSON."""
    styles = {"warning": "red", "success": "green bold"}
    theme = Theme(styles, inherit=False)
    json_str = theme.to_json()
    data = json.loads(json_str)
    assert "styles" in data
    assert data["styles"]["warning"] == "red"
    assert "green" in data["styles"]["success"]


def test_from_json():
    """Test loading theme from JSON string."""
    json_data = json.dumps({
        "styles": {
            "warning": "red",
            "success": "green bold"
        }
    })
    theme = Theme.from_json(json_data, inherit=False)
    assert theme.styles["warning"] == Style(color="red")
    assert theme.styles["success"] == Style(color="green", bold=True)


def test_read_write_json():
    """Test reading and writing theme to JSON file."""
    styles = {"warning": "red", "success": "green bold"}
    theme = Theme(styles, inherit=False)
    with tempfile.TemporaryDirectory("richtheme") as name:
        filename = os.path.join(name, "theme.json")
        theme.write_json(filename)
        loaded_theme = Theme.read_json(filename, inherit=False)
        assert set(theme.styles.keys()) == set(loaded_theme.styles.keys())
        assert theme.styles["warning"] == loaded_theme.styles["warning"]


@pytest.mark.skipif(not HAS_YAML, reason="PyYAML is not installed")
def test_to_yaml():
    """Test serializing theme to YAML."""
    styles = {"warning": "red", "success": "green bold"}
    theme = Theme(styles, inherit=False)
    yaml_str = theme.to_yaml()
    data = yaml.safe_load(yaml_str)
    assert "styles" in data
    assert data["styles"]["warning"] == "red"


@pytest.mark.skipif(not HAS_YAML, reason="PyYAML is not installed")
def test_from_yaml():
    """Test loading theme from YAML string."""
    yaml_data = """
styles:
  warning: "red"
  success: "green bold"
"""
    theme = Theme.from_yaml(yaml_data, inherit=False)
    assert theme.styles["warning"] == Style(color="red")
    assert theme.styles["success"] == Style(color="green", bold=True)


@pytest.mark.skipif(not HAS_YAML, reason="PyYAML is not installed")
def test_read_write_yaml():
    """Test reading and writing theme to YAML file."""
    styles = {"warning": "red", "success": "green bold"}
    theme = Theme(styles, inherit=False)
    with tempfile.TemporaryDirectory("richtheme") as name:
        filename = os.path.join(name, "theme.yaml")
        theme.write_yaml(filename)
        loaded_theme = Theme.read_yaml(filename, inherit=False)
        assert set(theme.styles.keys()) == set(loaded_theme.styles.keys())


def test_read_auto_detect_json():
    """Test auto-detecting JSON format from file extension."""
    styles = {"warning": "red"}
    theme = Theme(styles, inherit=False)
    with tempfile.TemporaryDirectory("richtheme") as name:
        filename = os.path.join(name, "theme.json")
        theme.write_json(filename)
        loaded_theme = Theme.read(filename, inherit=False)
        assert loaded_theme.styles["warning"] == Style(color="red")


@pytest.mark.skipif(not HAS_YAML, reason="PyYAML is not installed")
def test_read_auto_detect_yaml():
    """Test auto-detecting YAML format from file extension."""
    styles = {"warning": "red"}
    theme = Theme(styles, inherit=False)
    with tempfile.TemporaryDirectory("richtheme") as name:
        filename = os.path.join(name, "theme.yml")
        theme.write_yaml(filename)
        loaded_theme = Theme.read(filename, inherit=False)
        assert loaded_theme.styles["warning"] == Style(color="red")


def test_parent_theme_inheritance():
    """Test inheriting from a parent theme."""
    parent_styles = {"base": "blue", "shared": "yellow"}
    parent_theme = Theme(parent_styles, inherit=False)

    child_styles = {"shared": "green bold", "child_only": "red"}
    child_theme = Theme(child_styles, parent=parent_theme)

    # Child should have all parent styles
    assert child_theme.styles["base"] == Style(color="blue")
    # Child should override parent styles
    assert child_theme.styles["shared"] == Style(color="green", bold=True)
    # Child should have its own styles
    assert child_theme.styles["child_only"] == Style(color="red")
    # Parent should not be modified
    assert parent_theme.styles["shared"] == Style(color="yellow")
