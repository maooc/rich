# Rich Library New Features (v1.0+)

This document describes the new features added to the Rich library for enhanced terminal UI capabilities.

## 1. Theme Configuration Enhancements

### JSON/YAML Serialization

The `Theme` class now supports serialization and deserialization to/from JSON and YAML formats.

**Export Theme:**
```python
from rich.theme import Theme

theme = Theme({
    "warning": "bold yellow",
    "error": "bold red",
    "success": "bold green",
})

# Save to JSON
theme.write_json("my_theme.json")

# Save to YAML (requires PyYAML)
theme.write_yaml("my_theme.yaml")
```

**Load Theme:**
```python
from rich.theme import Theme

# Load from JSON
theme = Theme.read_json("my_theme.json")

# Load from YAML
theme = Theme.read_yaml("my_theme.yaml")

# Auto-detect format from file extension
theme = Theme.read("my_theme.json")  # Auto-detects JSON
theme = Theme.read("my_theme.yaml")  # Auto-detects YAML
```

### Theme Inheritance

Create new themes based on existing ones with inheritance:

```python
from rich.theme import Theme

# Base theme
base_theme = Theme({
    "text": "white",
    "highlight": "blue",
})

# Child theme that overrides and extends
custom_theme = Theme({
    "highlight": "bold blue",  # Override parent
    "success": "green",        # New style
}, parent=base_theme)

# Result: custom_theme has both styles from base_theme and its own
```

## 2. Progress Bar Extensions

### Simplified Column Configuration

Create progress bars using string specifications for quick setup:

```python
from rich.progress import Progress

# Using string column specifications
progress = Progress.from_columns(
    "spinner",
    "description",
    "bar",
    "percentage",
    "smooth_eta",  # New smooth ETA column
)

# Mixed with custom column instances
from rich.progress import TextColumn

progress = Progress.from_columns(
    "spinner",
    TextColumn("[bold]{task.description}"),
    "bar",
    "mofn",
    "smooth_eta",
    auto_refresh=False,
)
```

**Available Column Specifications:**
- `"description"` - Task description
- `"bar"` - Progress bar
- `"percentage"` - Completion percentage
- `"remaining"` - Standard time remaining
- `"elapsed"` - Time elapsed
- `"smooth_eta"` or `"smooth_remaining"` - Smoothed ETA with speed
- `"filesize"` - File size progress
- `"download"` - Download progress
- `"transfer"` - Transfer speed
- `"speed"` - Transfer speed (alias)
- `"mofn"` - M of N completion
- `"spinner"` - Loading spinner

### Smooth ETA Column with Speed

The new `SmoothTimeRemainingColumn` provides stable ETA estimates with exponential moving average smoothing and optional speed display:

```python
from rich.progress import Progress, SmoothTimeRemainingColumn

# Basic usage with smooth ETA
progress = Progress(
    "[progress.description]{task.description}",
    BarColumn(),
    "[progress.percentage]{task.percentage:>3.0f}%",
    SmoothTimeRemainingColumn(),  # Shows ETA + speed
)

# Without speed display
progress = Progress(
    "[progress.description]{task.description}",
    BarColumn(),
    SmoothTimeRemainingColumn(show_speed=False),
)

# Custom smoothing (alpha between 0.01 and 1.0)
progress = Progress(
    "[progress.description]{task.description}",
    BarColumn(),
    SmoothTimeRemainingColumn(alpha=0.5),  # More smoothing
)

# Compact time format
progress = Progress(
    "[progress.description]{task.description}",
    BarColumn(),
    SmoothTimeRemainingColumn(compact=True),
)
```

## 3. Markdown Rendering Enhancements

### GitHub-Style Tables with Responsive Design

Markdown tables now render with GitHub-style borders and automatic responsive behavior for narrow terminals:

```python
from rich.markdown import Markdown
from rich.console import Console

console = Console()

markdown_text = """
# Example Table

| Name | Type | Description |
|------|------|-------------|
| `path` | `str` | File path to process |
| `mode` | `str` | Operation mode |
| `verbose` | `bool` | Enable verbose output |

This table automatically adapts to terminal width.
"""

console.print(Markdown(markdown_text))
```

**Responsive Features:**
- On wide terminals: GitHub-style Markdown borders
- On narrow terminals: Simplified borders with full width expansion
- Automatic text wrapping in narrow columns
- Calculated column widths based on available space

## API Reference

### Theme Class Additions

**Methods:**
- `to_dict()` - Convert theme to dictionary format
- `to_json()` - Convert theme to JSON string
- `to_yaml()` - Convert theme to YAML string
- `write_json(path)` - Write theme to JSON file
- `write_yaml(path)` - Write theme to YAML file
- `classmethod from_json(json_str)` - Create theme from JSON string
- `classmethod from_yaml(yaml_str)` - Create theme from YAML string
- `classmethod read_json(path)` - Read theme from JSON file
- `classmethod read_yaml(path)` - Read theme from YAML file

**New Parameters:**
- `parent` - Parent theme to inherit from (default: `None`)

### Progress Class Additions

**Methods:**
- `classmethod from_columns(*columns, **kwargs)` - Create Progress from mixed string/column specifications
- `classmethod get_column_from_string(spec)` - Create a column from string specification

**New Column Classes:**
- `SmoothTimeRemainingColumn(compact=False, elapsed_when_finished=False, alpha=0.3, show_speed=True, speed_format="decimal")`
  - `alpha`: Smoothing factor (0.01-1.0, higher = more responsive)
  - `show_speed`: Display current speed alongside ETA
  - `compact`: Use compact time format (e.g., "1:23" instead of "0:01:23")

## Backward Compatibility

All new features maintain full backward compatibility with existing code:
- New parameters have sensible defaults
- Existing API methods continue to work unchanged
- New features are opt-in extensions
- No breaking changes to existing behavior