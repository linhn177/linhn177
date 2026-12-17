"""Color themes: neon blue (sampled from the reference card), dark + light."""

THEMES = {
    "dark": {
        "bg":      "#050E1F",
        "panel":   "#0A1B3A",
        "border":  "#1B4DD6",
        "primary": "#2A6BFF",
        "accent":  "#5B94FD",
        "hi":      "#8FC1FF",
        "text":    "#F2F8FF",
        "muted":   "#8AA0C7",
        "glow":    "#3C7DFF",
        # contribution levels, low -> high
        "heat":    ["#0B2250", "#143C91", "#2A6BFF", "#5B94FD", "#BFE0FF"],
        # photo luminance ramp, dark -> light
        "ramp":    ["#0A1B3A", "#143C91", "#2A6BFF", "#8FC1FF", "#F2F8FF"],
    },
    "light": {
        "bg":      "#F4F8FF",
        "panel":   "#E8F0FF",
        "border":  "#A9C8FF",
        "primary": "#1E5BFF",
        "accent":  "#2F7BFF",
        "hi":      "#1E5BFF",
        "text":    "#06122E",
        "muted":   "#4A6290",
        "glow":    "#5B94FD",
        "heat":    ["#DCE8FF", "#A9C8FF", "#5C95FF", "#2F6BFF", "#0B2A9E"],
        "ramp":    ["#06122E", "#1E3FA8", "#2F7BFF", "#8FBBFF", "#D4E4FF"],
    },
}
