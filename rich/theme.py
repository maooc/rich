import configparser
import json
from typing import IO, Dict, List, Mapping, Optional, Union

from .default_styles import DEFAULT_STYLES
from .style import Style, StyleType


class Theme:
    """A container for style information, used by :class:`~rich.console.Console`.

    Args:
        styles (Dict[str, Style], optional): A mapping of style names on to styles. Defaults to None for a theme with no styles.
        inherit (bool, optional): Inherit default styles. Defaults to True.
        base (Optional[Theme], optional): A base theme to inherit from. If provided, styles from this theme
            will be used as the base instead of DEFAULT_STYLES. Defaults to None.
    """

    styles: Dict[str, Style]

    def __init__(
        self,
        styles: Optional[Mapping[str, StyleType]] = None,
        inherit: bool = True,
        base: Optional["Theme"] = None,
    ):
        if base is not None:
            self.styles = base.styles.copy()
        elif inherit:
            self.styles = DEFAULT_STYLES.copy()
        else:
            self.styles = {}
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

    def to_json(self) -> str:
        """Export theme to JSON string.

        Returns:
            str: JSON representation of the theme.
        """
        styles_dict = {name: str(style) for name, style in self.styles.items()}
        return json.dumps(styles_dict, indent=2, sort_keys=True)

    @classmethod
    def from_json(
        cls,
        json_data: Union[str, bytes],
        inherit: bool = True,
        base: Optional["Theme"] = None,
    ) -> "Theme":
        """Load a theme from JSON string.

        Args:
            json_data (Union[str, bytes]): JSON string or bytes containing theme styles.
            inherit (bool, optional): Inherit default styles. Defaults to True.
            base (Optional[Theme], optional): A base theme to inherit from. Defaults to None.

        Returns:
            Theme: A new theme instance.
        """
        styles_dict = json.loads(json_data)
        styles = {name: Style.parse(value) for name, value in styles_dict.items()}
        return cls(styles, inherit=inherit, base=base)

    @classmethod
    def read_json(
        cls,
        path: str,
        inherit: bool = True,
        base: Optional["Theme"] = None,
        encoding: Optional[str] = None,
    ) -> "Theme":
        """Read a theme from a JSON file.

        Args:
            path (str): Path to a JSON file.
            inherit (bool, optional): Inherit default styles. Defaults to True.
            base (Optional[Theme], optional): A base theme to inherit from. Defaults to None.
            encoding (str, optional): Encoding of the JSON file. Defaults to None.

        Returns:
            Theme: A new theme instance.
        """
        with open(path, encoding=encoding) as json_file:
            return cls.from_json(json_file.read(), inherit=inherit, base=base)

    def save_json(self, path: str, encoding: Optional[str] = None) -> None:
        """Save theme to a JSON file.

        Args:
            path (str): Path to save the JSON file.
            encoding (str, optional): Encoding of the JSON file. Defaults to None.
        """
        with open(path, "w", encoding=encoding) as json_file:
            json_file.write(self.to_json())

    @classmethod
    def from_yaml(
        cls,
        yaml_data: str,
        inherit: bool = True,
        base: Optional["Theme"] = None,
    ) -> "Theme":
        """Load a theme from YAML string.

        Note: This method requires PyYAML to be installed. It will raise ImportError
        if PyYAML is not available.

        Args:
            yaml_data (str): YAML string containing theme styles.
            inherit (bool, optional): Inherit default styles. Defaults to True.
            base (Optional[Theme], optional): A base theme to inherit from. Defaults to None.

        Returns:
            Theme: A new theme instance.

        Raises:
            ImportError: If PyYAML is not installed.
        """
        try:
            import yaml
        except ImportError:
            raise ImportError(
                "PyYAML is required to load themes from YAML. "
                "Install it with: pip install PyYAML"
            )
        styles_dict = yaml.safe_load(yaml_data)
        if styles_dict is None:
            styles_dict = {}
        styles = {name: Style.parse(value) for name, value in styles_dict.items()}
        return cls(styles, inherit=inherit, base=base)

    @classmethod
    def read_yaml(
        cls,
        path: str,
        inherit: bool = True,
        base: Optional["Theme"] = None,
        encoding: Optional[str] = None,
    ) -> "Theme":
        """Read a theme from a YAML file.

        Note: This method requires PyYAML to be installed. It will raise ImportError
        if PyYAML is not available.

        Args:
            path (str): Path to a YAML file.
            inherit (bool, optional): Inherit default styles. Defaults to True.
            base (Optional[Theme], optional): A base theme to inherit from. Defaults to None.
            encoding (str, optional): Encoding of the YAML file. Defaults to None.

        Returns:
            Theme: A new theme instance.

        Raises:
            ImportError: If PyYAML is not installed.
        """
        with open(path, encoding=encoding) as yaml_file:
            return cls.from_yaml(yaml_file.read(), inherit=inherit, base=base)

    def to_yaml(self) -> str:
        """Export theme to YAML string.

        Note: This method requires PyYAML to be installed. It will raise ImportError
        if PyYAML is not available.

        Returns:
            str: YAML representation of the theme.

        Raises:
            ImportError: If PyYAML is not installed.
        """
        try:
            import yaml
        except ImportError:
            raise ImportError(
                "PyYAML is required to export themes to YAML. "
                "Install it with: pip install PyYAML"
            )
        styles_dict = {name: str(style) for name, style in sorted(self.styles.items())}
        return yaml.dump(styles_dict, default_flow_style=False, sort_keys=True)

    def save_yaml(self, path: str, encoding: Optional[str] = None) -> None:
        """Save theme to a YAML file.

        Note: This method requires PyYAML to be installed. It will raise ImportError
        if PyYAML is not available.

        Args:
            path (str): Path to save the YAML file.
            encoding (str, optional): Encoding of the YAML file. Defaults to None.

        Raises:
            ImportError: If PyYAML is not installed.
        """
        with open(path, "w", encoding=encoding) as yaml_file:
            yaml_file.write(self.to_yaml())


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
