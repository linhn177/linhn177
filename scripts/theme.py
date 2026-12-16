"""Color themes. Built from the blue palette: #071A3D #174EA6 #16A6B6 #73D9C2 #E5FFF5."""

THEMES = {
    "dark": {
        "bg":      "#071A3D",   # page panel
        "panel":   "#0A2251",   # inner panels
        "border":  "#174EA6",
        "primary": "#174EA6",
        "accent":  "#16A6B6",
        "hi":      "#73D9C2",
        "text":    "#E5FFF5",
        "muted":   "#7FA3C7",
        # contribution levels, low -> high
        "heat":    ["#0D2A63", "#174EA6", "#16A6B6", "#73D9C2", "#E5FFF5"],
        # photo luminance ramp, dark -> light
        "ramp":    ["#0A2251", "#174EA6", "#16A6B6", "#73D9C2", "#E5FFF5"],
    },
    "light": {
        "bg":      "#F2FDFA",
        "panel":   "#E5FFF5",
        "border":  "#73D9C2",
        "primary": "#174EA6",
        "accent":  "#16A6B6",
        "hi":      "#174EA6",
        "text":    "#071A3D",
        "muted":   "#3F6290",
        "heat":    ["#D3EFE8", "#73D9C2", "#16A6B6", "#174EA6", "#071A3D"],
        "ramp":    ["#071A3D", "#174EA6", "#16A6B6", "#73D9C2", "#E5FFF5"],
    },
}
