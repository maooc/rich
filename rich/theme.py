import configparser
import json
from typing import IO, Dict, List, Mapping, Optional, Union
from .default_styles import DEFAULT_STYLES
from .style import Style, StyleType

try:
    import yaml
    _HAS_YAML = True
except ImportError:
    _HAS_YAML = False


class Theme:
    """A container for style information, used by :class:`~rich.console.Console`.

    Args:
        styles (Dict[str, Style], optional): A mapping of style names on to styles. Defaults to None for a theme with no styles.
        inherit (bool, optional): Inherit default styles. Defaults to True.
        parent (Theme, optional): A parent theme to inherit from. If provided, takes precedence over 'inherit'.
    """

    styles: Dict[str, Style]

    def __init__(
        self,
        styles: Optional[Mapping[str, StyleType]] = None,
        inherit: bool = True,
        parent: Optional["Theme"] = None,
    ):
        if parent is not None:
            self.styles = parent.styles.copy()
        else:
            self.styles = DEFAULT_STYLES.copy() if inherit else {}
        if styles is not None:
            self.styles.update(
                {
                    name: style if isinstance(style, Style) else Style.parse(style)
                    for name, style in styles.items()
                }
            )

    @property
    def config(self) -> str:
        """Get contents of a config file for this theme."""
        config = "[styles]\n" + "\n".join(
            f"{name} = {style}" for name, style in sorted(self.styles.items())
        )
        return config

    def to_dict(self) -> Dict[str, str]:
        """Get styles as a dictionary mapping style names to style definitions.

        Returns:
            Dict[str, str]: Dictionary of style names to style strings.
        """
        return {name: str(style) for name, style in self.styles.items()}

    def to_json(self, indent: Optional[int] = 2) -> str:
        """Serialize theme to JSON format.

        Args:
            indent (Optional[int], optional): Indentation for pretty printing. Defaults to 2.

        Returns:
            str: JSON string representation of the theme.
        """
        return json.dumps({"styles": self.to_dict()}, indent=indent)

    def to_yaml(self) -> str:
        """Serialize theme to YAML format.

        Returns:
            str: YAML string representation of the theme.

        Raises:
            ImportError: If PyYAML is not installed.
        """
        if not _HAS_YAML:
            raise ImportError("PyYAML is required for YAML serialization. Install with 'pip install pyyaml'")
        return yaml.dump({"styles": self.to_dict()}, sort_keys=True)

    def write_json(self, path: str, indent: Optional[int] = 2, encoding: str = "utf-8") -> None:
        """Write theme to a JSON file.

        Args:
            path (str): Path to output file.
            indent (Optional[int], optional): Indentation for pretty printing. Defaults to 2.
            encoding (str, optional): File encoding. Defaults to "utf-8".
        """
        with open(path, "w", encoding=encoding) as f:
            f.write(self.to_json(indent=indent))

    def write_yaml(self, path: str, encoding: str = "utf-8") -> None:
        """Write theme to a YAML file.

        Args:
            path (str): Path to output file.
            encoding (str, optional): File encoding. Defaults to "utf-8".

        Raises:
            ImportError: If PyYAML is not installed.
        """
        if not _HAS_YAML:
            raise ImportError("PyYAML is required for YAML serialization. Install with 'pip install pyyaml'")
        with open(path, "w", encoding=encoding) as f:
            f.write(self.to_yaml())

    @classmethod
    def from_file(
        cls, config_file: IO[str], source: Optional[str] = None, inherit: bool = True
    ) -> "Theme":
        """Load a theme from a text mode file.

        Args:
            config_file (IO[str]): An open conf file.
            source (str, optional): The filename of the open file. Defaults to None.
            inherit (bool, optional): Inherit default styles. Defaults to True.

        Returns:
            Theme: A New theme instance.
        """
        config = configparser.ConfigParser()
        config.read_file(config_file, source=source)
        styles = {name: Style.parse(value) for name, value in config.items("styles")}
        theme = Theme(styles, inherit=inherit)
        return theme

    @classmethod
    def from_json(cls, json_str: str, inherit: bool = True) -> "Theme":
        """Load a theme from a JSON string.

        Args:
            json_str (str): JSON string containing theme data.
            inherit (bool, optional): Inherit default styles. Defaults to True.

        Returns:
            Theme: A new theme instance.
        """
        data = json.loads(json_str)
        styles = data.get("styles", {})
        parsed_styles = {name: Style.parse(value) for name, value in styles.items()}
        return Theme(parsed_styles, inherit=inherit)

    @classmethod
    def from_yaml(cls, yaml_str: str, inherit: bool = True) -> "Theme":
        """Load a theme from a YAML string.

        Args:
            yaml_str (str): YAML string containing theme data.
            inherit (bool, optional): Inherit default styles. Defaults to True.

        Returns:
            Theme: A new theme instance.

        Raises:
            ImportError: If PyYAML is not installed.
        """
        if not _HAS_YAML:
            raise ImportError("PyYAML is required for YAML deserialization. Install with 'pip install pyyaml'")
        data = yaml.safe_load(yaml_str) or {}
        styles = data.get("styles", {})
        parsed_styles = {name: Style.parse(value) for name, value in styles.items()}
        return Theme(parsed_styles, inherit=inherit)

    @classmethod
    def read(
        cls, path: str, inherit: bool = True, encoding: Optional[str] = None
    ) -> "Theme":
        """Read a theme from a path.

        Automatically detects file format based on extension (.json, .yaml, .yml, .ini, .cfg).
        Falls back to INI format for unknown extensions.

        Args:
            path (str): Path to a config file.
            inherit (bool, optional): Inherit default styles. Defaults to True.
            encoding (str, optional): Encoding of the config file. Defaults to None.

        Returns:
            Theme: A new theme instance.
        """
        if path.lower().endswith(".json"):
            return cls.read_json(path, inherit=inherit, encoding=encoding)
        elif path.lower().endswith((".yaml", ".yml")):
            return cls.read_yaml(path, inherit=inherit, encoding=encoding)
        else:
            with open(path, encoding=encoding) as config_file:
                return cls.from_file(config_file, source=path, inherit=inherit)

    @classmethod
    def read_json(cls, path: str, inherit: bool = True, encoding: Optional[str] = None) -> "Theme":
        """Read a theme from a JSON file.

        Args:
            path (str): Path to JSON file.
            inherit (bool, optional): Inherit default styles. Defaults to True.
            encoding (str, optional): File encoding. Defaults to None.

        Returns:
            Theme: A new theme instance.
        """
        with open(path, "r", encoding=encoding) as f:
            return cls.from_json(f.read(), inherit=inherit)

    @classmethod
    def read_yaml(cls, path: str, inherit: bool = True, encoding: Optional[str] = None) -> "Theme":
        """Read a theme from a YAML file.

        Args:
            path (str): Path to YAML file.
            inherit (bool, optional): Inherit default styles. Defaults to True.
            encoding (str, optional): File encoding. Defaults to None.

        Returns:
            Theme: A new theme instance.

        Raises:
            ImportError: If PyYAML is not installed.
        """
        if not _HAS_YAML:
            raise ImportError("PyYAML is required for YAML file reading. Install with 'pip install pyyaml'")
        with open(path, "r", encoding=encoding) as f:
            return cls.from_yaml(f.read(), inherit=inherit)


class ThemeStackError(Exception):
    """Base exception for errors related to the theme stack."""


class ThemeStack:
    """A stack of themes.

    Args:
        theme (Theme): A theme instance
    """

    def __init__(self, theme: Theme) -> None:
        self._entries: List[Dict[str, Style]] = [theme.styles]
        self.get = self._entries[-1].get

    def push_theme(self, theme: Theme, inherit: bool = True) -> None:
        """Push a theme on the top of the stack.

        Args:
            theme (Theme): A Theme instance.
            inherit (boolean, optional): Inherit styles from current top of stack.
        """
        styles: Dict[str, Style]
        styles = (
            {**self._entries[-1], **theme.styles} if inherit else theme.styles.copy()
        )
        self._entries.append(styles)
        self.get = self._entries[-1].get

    def pop_theme(self) -> None:
        """Pop (and discard) the top-most theme."""
        if len(self._entries) == 1:
            raise ThemeStackError("Unable to pop base theme")
        self._entries.pop()
        self.get = self._entries[-1].get


if __name__ == "__main__":  # pragma: no cover
    theme = Theme()
    print(theme.config)
