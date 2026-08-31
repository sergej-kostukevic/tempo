from dataclasses import dataclass


@dataclass(frozen=True)
class LineWeight:
    horizontal: str
    vertical: str
    corner_top_left: str
    corner_top_right: str
    corner_bottom_left: str
    corner_bottom_right: str
    tee_left: str
    tee_right: str
    tee_down: str
    tee_up: str
    cross: str


# The classic "SQL client" look: plain ASCII, flat rules with no real
# corners. The frame uses "=" throughout; the table uses "-"/"+".
ASCII_FRAME = LineWeight(
    horizontal="=",
    vertical="|",
    corner_top_left="=",
    corner_top_right="=",
    corner_bottom_left="=",
    corner_bottom_right="=",
    tee_left="=",
    tee_right="=",
    tee_down="=",
    tee_up="=",
    cross="=",
)

ASCII_TABLE = LineWeight(
    horizontal="-",
    vertical="|",
    corner_top_left="+",
    corner_top_right="+",
    corner_bottom_left="+",
    corner_bottom_right="+",
    tee_left="+",
    tee_right="+",
    tee_down="+",
    tee_up="+",
    cross="+",
)

LIGHT = LineWeight(
    horizontal="─",
    vertical="│",
    corner_top_left="┌",
    corner_top_right="┐",
    corner_bottom_left="└",
    corner_bottom_right="┘",
    tee_left="├",
    tee_right="┤",
    tee_down="┬",
    tee_up="┴",
    cross="┼",
)

HEAVY = LineWeight(
    horizontal="━",
    vertical="┃",
    corner_top_left="┏",
    corner_top_right="┓",
    corner_bottom_left="┗",
    corner_bottom_right="┛",
    tee_left="┣",
    tee_right="┫",
    tee_down="┳",
    tee_up="┻",
    cross="╋",
)

DOUBLE = LineWeight(
    horizontal="═",
    vertical="║",
    corner_top_left="╔",
    corner_top_right="╗",
    corner_bottom_left="╚",
    corner_bottom_right="╝",
    tee_left="╠",
    tee_right="╣",
    tee_down="╦",
    tee_up="╩",
    cross="╬",
)


@dataclass(frozen=True)
class GraphicsStyle:
    # Weight used for the outer banner: page top/bottom corners, the
    # divider below the title, and the sides of banner/header/footer lines.
    frame: LineWeight
    # Weight used for the table itself: its borders and column dividers.
    table: LineWeight
    # Glyphs for the corners where the table's top/mid/bottom borders meet a
    # differently-weighted frame side (e.g. a heavy frame closing over a
    # light table). Default to the table's own tee glyphs, which is correct
    # whenever frame and table share the same weight.
    table_top_left: str = None
    table_top_right: str = None
    table_mid_left: str = None
    table_mid_right: str = None
    table_bottom_left: str = None
    table_bottom_right: str = None
    # Character used for the left/right edge of every table row (header and
    # data). Defaults to the table's own vertical, but can be set to the
    # frame's vertical to keep the outer side walls unbroken past the table.
    table_row_outer: str = None

    def __post_init__(self):
        object.__setattr__(self, "table_top_left", self.table_top_left or self.table.tee_left)
        object.__setattr__(self, "table_top_right", self.table_top_right or self.table.tee_right)
        object.__setattr__(self, "table_mid_left", self.table_mid_left or self.table.tee_left)
        object.__setattr__(self, "table_mid_right", self.table_mid_right or self.table.tee_right)
        object.__setattr__(self, "table_bottom_left", self.table_bottom_left or self.table.tee_left)
        object.__setattr__(self, "table_bottom_right", self.table_bottom_right or self.table.tee_right)
        object.__setattr__(self, "table_row_outer", self.table_row_outer or self.table.vertical)


SQL = GraphicsStyle(frame=ASCII_FRAME, table=ASCII_TABLE)
BOX_DRAWING_LIGHT = GraphicsStyle(frame=LIGHT, table=LIGHT)
BOX_DRAWING_HEAVY = GraphicsStyle(frame=HEAVY, table=HEAVY)
BOX_DRAWING_DOUBLE = GraphicsStyle(frame=DOUBLE, table=DOUBLE)
BOX_DRAWING_DOUBLE_FRAME = GraphicsStyle(frame=DOUBLE, table=LIGHT)
# Like BOX_DRAWING_DOUBLE_FRAME, but the double side walls run unbroken past
# the table instead of narrowing to the table's light vertical.
BOX_DRAWING_DOUBLE_FRAME_SOLID = GraphicsStyle(
    frame=DOUBLE,
    table=LIGHT,
    table_top_left="╟",
    table_top_right="╢",
    table_mid_left="╟",
    table_mid_right="╢",
    table_bottom_left="╟",
    table_bottom_right="╢",
    table_row_outer=DOUBLE.vertical,
)
BOX_DRAWING_HEAVY_FRAME = GraphicsStyle(
    frame=HEAVY,
    table=LIGHT,
    table_top_left="┞",
    table_top_right="┦",
    table_bottom_left="┟",
    table_bottom_right="┧",
)
# Like BOX_DRAWING_HEAVY_FRAME, but the heavy side walls run unbroken past
# the table instead of narrowing to the table's light vertical.
BOX_DRAWING_HEAVY_FRAME_SOLID = GraphicsStyle(
    frame=HEAVY,
    table=LIGHT,
    table_top_left="┠",
    table_top_right="┨",
    table_mid_left="┠",
    table_mid_right="┨",
    table_bottom_left="┠",
    table_bottom_right="┨",
    table_row_outer=HEAVY.vertical,
)

STYLES = {
    "SQL": SQL,
    "BOX_DRAWING_LIGHT": BOX_DRAWING_LIGHT,
    "BOX_DRAWING_HEAVY": BOX_DRAWING_HEAVY,
    "BOX_DRAWING_DOUBLE": BOX_DRAWING_DOUBLE,
    "BOX_DRAWING_DOUBLE_FRAME": BOX_DRAWING_DOUBLE_FRAME,
    "BOX_DRAWING_DOUBLE_FRAME_SOLID": BOX_DRAWING_DOUBLE_FRAME_SOLID,
    "BOX_DRAWING_HEAVY_FRAME": BOX_DRAWING_HEAVY_FRAME,
    "BOX_DRAWING_HEAVY_FRAME_SOLID": BOX_DRAWING_HEAVY_FRAME_SOLID,
}
