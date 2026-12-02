"""
Color palette and static metadata for Page Replacement Simulator.
"""

BG_MAIN = "#0E122B"
BG_SIDEBAR = "#111536"
BG_CARD = "#1B2145"
BG_CARD_INNER = "#141836"
BG_TAB = "#2A2B72"
BORDER_SUBTLE = "#2D3566"

ACCENT_PURPLE_LIGHT = "#7B68FF"

TEXT_PRIMARY = "#FFFFFF"
TEXT_SECONDARY = "#A2ABD6"
TEXT_MUTED = "#737CA8"

PILL_BLUE = "#3E7BFA"
PILL_PURPLE = "#5E5CE6"
PILL_EMPTY = "#262D59"

STATUS_RED = "#E85468"
STATUS_GREEN = "#38C976"

ALGO_DESCRIPTIONS = {
    "FIFO": "Replace the page that has been in memory the longest.",
    "LRU": "Replace the page that has not been used for the longest period of time.",
    "Optimal": "Replace the page that will not be used for the longest period of time.",
}