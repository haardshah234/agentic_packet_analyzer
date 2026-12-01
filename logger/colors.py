"""
ANSI true-color escape sequences for terminal text and background formatting.

Provides predefined ANSI escape codes for:
    - Standard foreground colors.
    - Highlighted text.
    - Background colors.
    - Extended color palettes grouped by color families.
    - Terminal formatting reset.

These constants can be imported into other modules to apply
colored formatting to terminal output.

Note:
    Requires terminal support for ANSI 24-bit RGB color escape sequences.
"""

red = "\x1b[38;2;255;60;60m"
green = "\x1b[38;2;0;255;128m"
blue = "\x1b[38;2;0;128;255m"
yellow = "\x1b[38;2;255;255;0m"
magenta = "\x1b[38;2;255;0;255m"
cyan = "\x1b[38;2;0;255;255m"
orange = "\x1b[38;2;255;128;0m"
pink = "\x1b[38;2;255;183;197m"
purple = "\x1b[38;2;160;100;255m"
lime = "\x1b[38;2;180;255;50m"
teal = "\x1b[38;2;0;180;160m"
coral = "\x1b[38;2;255;110;90m"
gold = "\x1b[38;2;255;190;50m"
sky_blue = "\x1b[38;2;100;210;255m"
lavender = "\x1b[38;2;190;160;255m"

highlight = "\x1b[38;2;255;255;255;48;2;30;144;255m"

bg_red = "\x1b[48;2;255;60;60m"
bg_green = "\x1b[48;2;0;255;128m"
bg_blue = "\x1b[48;2;0;128;255m"
bg_purple = "\x1b[48;2;160;100;255m"
bg_orange = "\x1b[48;2;255;128;0m"


# Reds
dark_red = "\x1b[38;2;180;0;0m"
crimson = "\x1b[38;2;220;20;60m"
scarlet = "\x1b[38;2;255;36;0m"
salmon = "\x1b[38;2;250;128;114m"
tomato = "\x1b[38;2;255;99;71m"
ruby = "\x1b[38;2;224;17;95m"

# Oranges & Browns
dark_orange = "\x1b[38;2;255;140;0m"
peach = "\x1b[38;2;255;218;185m"
apricot = "\x1b[38;2;251;206;177m"
burnt_orange = "\x1b[38;2;204;85;0m"
copper = "\x1b[38;2;184;115;51m"
chocolate = "\x1b[38;2;210;105;30m"
sienna = "\x1b[38;2;160;82;45m"

# Yellows
lemon = "\x1b[38;2;255;247;0m"
amber = "\x1b[38;2;255;191;0m"
mustard = "\x1b[38;2;255;219;88m"
cream = "\x1b[38;2;255;253;208m"
ivory = "\x1b[38;2;255;255;240m"

# Greens
dark_green = "\x1b[38;2;0;100;0m"
forest_green = "\x1b[38;2;34;139;34m"
emerald = "\x1b[38;2;80;200;120m"
mint = "\x1b[38;2;152;255;152m"
sea_green = "\x1b[38;2;46;139;87m"
olive = "\x1b[38;2;128;128;0m"
jade = "\x1b[38;2;0;168;107m"
spring_green = "\x1b[38;2;0;255;127m"
neon_green = "\x1b[38;2;57;255;20m"

# Blues
navy = "\x1b[38;2;0;0;128m"
royal_blue = "\x1b[38;2;65;105;225m"
dodger_blue = "\x1b[38;2;30;144;255m"
steel_blue = "\x1b[38;2;70;130;180m"
powder_blue = "\x1b[38;2;176;224;230m"
ice_blue = "\x1b[38;2;200;240;255m"
midnight_blue = "\x1b[38;2;25;25;112m"
electric_blue = "\x1b[38;2;125;249;255m"
ocean_blue = "\x1b[38;2;0;119;190m"

# Purples
indigo = "\x1b[38;2;75;0;130m"
violet = "\x1b[38;2;138;43;226m"
amethyst = "\x1b[38;2;153;102;204m"
plum = "\x1b[38;2;221;160;221m"
orchid = "\x1b[38;2;218;112;214m"
deep_purple = "\x1b[38;2;85;26;139m"
grape = "\x1b[38;2;111;45;168m"
periwinkle = "\x1b[38;2;204;204;255m"

# Pinks
hot_pink = "\x1b[38;2;255;105;180m"
deep_pink = "\x1b[38;2;255;20;147m"
rose = "\x1b[38;2;255;0;127m"
blush = "\x1b[38;2;255;192;203m"
bubblegum = "\x1b[38;2;255;105;150m"
fuchsia = "\x1b[38;2;255;0;255m"
mauve = "\x1b[38;2;224;176;255m"

# Cyans & Teals
turquoise = "\x1b[38;2;64;224;208m"
aquamarine = "\x1b[38;2;127;255;212m"
dark_cyan = "\x1b[38;2;0;139;139m"
seafoam = "\x1b[38;2;159;226;191m"
cerulean = "\x1b[38;2;0;123;167m"
lagoon = "\x1b[38;2;76;195;200m"

# Whites, Greys & Blacks
white = "\x1b[38;2;255;255;255m"
snow = "\x1b[38;2;255;250;250m"
silver = "\x1b[38;2;192;192;192m"
light_grey = "\x1b[38;2;211;211;211m"
grey = "\x1b[38;2;128;128;128m"
dim_grey = "\x1b[38;2;105;105;105m"
charcoal = "\x1b[38;2;54;69;79m"
black = "\x1b[38;2;0;0;0m"

reset = "\x1b[0m"
