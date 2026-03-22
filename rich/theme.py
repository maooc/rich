import configparser
import json
from typing import IO, Any, Dict, List, Mapping, Optional, Union

from .default_styles import DEFAULT_STYLES
from .style import Style, StyleType


class Theme:
    """A container for style information, used by :class:`~rich.console.Console`.

    Args:
        styles (Dict[str, Style], optional): A mapping of style names on to styles. Defaults to None for a theme with no styles.
        inherit (bool, optional): Inherit default styles. Defaults to True.
    """

    styles: Dict[str, Style]

    def __init__(
        self, styles: Optional[Mapping[str, StyleType]] = None, inherit: bool = True
    ):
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
        """Export theme as a dictionary of style names to style definitions.

        Returns:
            Dict[str, str]: A dictionary mapping style names to their string representations.
        """
        return {name: str(style) for name, style in sorted(self.styles.items())}

    def to_json(self, indent: Optional[int] = 2) -> str:
        """Export theme as a JSON string.

        Args:
            indent (int, optional): Indentation level for pretty printing. Defaults to 2.

        Returns:
            str: JSON representation of the theme.
        """
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    def to_yaml(self) -> str:
        """Export theme as a YAML string.

        Returns:
            str: YAML representation of the theme.
        """
        lines = []
        for name, style in sorted(self.styles.items()):
            # Escape special YAML characters
            style_str = str(style)
            if any(c in style_str for c in [':', '#', '{', '}', '[', ']', ',', '&', '*', '?', '|', '-', '<', '>', '=', '!', '%', '@', '`', '"', "'"]):
                style_str = json.dumps(style_str)
            lines.append(f"{name}: {style_str}")
        return "\n".join(lines)

    @classmethod
    def from_dict(
        cls,
        data: Dict[str, str],
        inherit: bool = True,
        base_theme: Optional["Theme"] = None,
    ) -> "Theme":
        """Load a theme from a dictionary.

        Args:
            data (Dict[str, str]): A dictionary mapping style names to style definitions.
            inherit (bool, optional): Inherit default styles. Defaults to True.
            base_theme (Theme, optional): Base theme to inherit from. If provided,
                styles from this theme will be used as the base instead of DEFAULT_STYLES.
                Defaults to None.

        Returns:
            Theme: A new theme instance.
        """
        if base_theme is not None:
            # Start with base theme styles, not default styles
            theme = cls({}, inherit=False)
            theme.styles = base_theme.styles.copy()
            theme.styles.update(
                {
                    name: style if isinstance(style, Style) else Style.parse(style)
                    for name, style in data.items()
                }
            )
            return theme
        return cls(data, inherit=inherit)

    @classmethod
    def from_json(
        cls,
        json_str: str,
        inherit: bool = True,
        base_theme: Optional["Theme"] = None,
    ) -> "Theme":
        """Load a theme from a JSON string.

        Args:
            json_str (str): A JSON string containing style definitions.
            inherit (bool, optional): Inherit default styles. Defaults to True.
            base_theme (Theme, optional): Base theme to inherit from. If provided,
                styles from this theme will be used as the base. Defaults to None.

        Returns:
            Theme: A new theme instance.
        """
        data = json.loads(json_str)
        return cls.from_dict(data, inherit=inherit, base_theme=base_theme)

    @classmethod
    def from_yaml(
        cls,
        yaml_str: str,
        inherit: bool = True,
        base_theme: Optional["Theme"] = None,
    ) -> "Theme":
        """Load a theme from a YAML string.

        Args:
            yaml_str (str): A YAML string containing style definitions.
            inherit (bool, optional): Inherit default styles. Defaults to True.
            base_theme (Theme, optional): Base theme to inherit from. If provided,
                styles from this theme will be used as the base. Defaults to None.

        Returns:
            Theme: A new theme instance.

        Raises:
            ImportError: If PyYAML is not installed and simple parser fails.
        """
        # Try to use PyYAML if available, otherwise use simple parser
        try:
            import yaml

            data = yaml.safe_load(yaml_str)
            if not isinstance(data, dict):
                raise ValueError("YAML content must be a mapping")
            # Convert to string values
            data = {str(k): str(v) for k, v in data.items()}
        except ImportError:
            # Simple YAML parser for basic key: value format
            data = {}
            for line in yaml_str.splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if ": " in line:
                    key, value = line.split(": ", 1)
                    # Handle quoted values
                    if (value.startswith('"') and value.endswith('"')) or (
                        value.startswith("'") and value.endswith("'")
                    ):
                        value = value[1:-1]
                    data[key] = value
        return cls.from_dict(data, inherit=inherit, base_theme=base_theme)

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
    def read(
        cls, path: str, inherit: bool = True, encoding: Optional[str] = None
    ) -> "Theme":
        """Read a theme from a path.

        Args:
            path (str): Path to a config file readable by Python configparser module.
            inherit (bool, optional): Inherit default styles. Defaults to True.
            encoding (str, optional): Encoding of the config file. Defaults to None.

        Returns:
            Theme: A new theme instance.
        """
        with open(path, encoding=encoding) as config_file:
            return cls.from_file(config_file, source=path, inherit=inherit)

    @classmethod
    def read_json(
        cls,
        path: str,
        inherit: bool = True,
        encoding: Optional[str] = None,
        base_theme: Optional["Theme"] = None,
    ) -> "Theme":
        """Read a theme from a JSON file.

        Args:
            path (str): Path to a JSON file.
            inherit (bool, optional): Inherit default styles. Defaults to True.
            encoding (str, optional): Encoding of the file. Defaults to None.
            base_theme (Theme, optional): Base theme to inherit from. Defaults to None.

        Returns:
            Theme: A new theme instance.
        """
        with open(path, encoding=encoding) as f:
            return cls.from_json(f.read(), inherit=inherit, base_theme=base_theme)

    @classmethod
    def read_yaml(
        cls,
        path: str,
        inherit: bool = True,
        encoding: Optional[str] = None,
        base_theme: Optional["Theme"] = None,
    ) -> "Theme":
        """Read a theme from a YAML file.

        Args:
            path (str): Path to a YAML file.
            inherit (bool, optional): Inherit default styles. Defaults to True.
            encoding (str, optional): Encoding of the file. Defaults to None.
            base_theme (Theme, optional): Base theme to inherit from. Defaults to None.

        Returns:
            Theme: A new theme instance.
        """
        with open(path, encoding=encoding) as f:
            return cls.from_yaml(f.read(), inherit=inherit, base_theme=base_theme)

    def extend(self, styles: Mapping[str, StyleType]) -> "Theme":
        """Create a new theme by extending this theme with additional styles.

        This is useful for theme inheritance - create a new theme that inherits
        from this one and adds/overrides specific styles.

        Args:
            styles (Mapping[str, StyleType]): New or overriding style definitions.

        Returns:
            Theme: A new theme instance with combined styles.
        """
        new_styles = self.styles.copy()
        new_styles.update(
            {
                name: style if isinstance(style, Style) else Style.parse(style)
                for name, style in styles.items()
            }
        )
        theme = Theme({}, inherit=False)
        theme.styles = new_styles
        return theme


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
