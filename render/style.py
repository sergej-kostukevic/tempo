from dataclasses import dataclass


@dataclass(frozen=True)
class GraphicsStyle:
    horizontal: str
    vertical: str
    top: tuple
    mid: tuple
    bottom: tuple
    banner_horizontal: str
    banner_vertical: str


SQL = GraphicsStyle(
    horizontal="-",
    vertical="|",
    top=("+", "+", "+"),
    mid=("+", "+", "+"),
    bottom=("+", "+", "+"),
    banner_horizontal="=",
    banner_vertical="|",
)

BOX_DRAWING = GraphicsStyle(
    horizontal="─",
    vertical="│",
    top=("┌", "┬", "┐"),
    mid=("├", "┼", "┤"),
    bottom=("└", "┴", "┘"),
    banner_horizontal="═",
    banner_vertical="║",
)

STYLES = {"SQL": SQL, "BOX_DRAWING": BOX_DRAWING}
