import dataclasses
from dataclasses import dataclass, field, fields

import yaml

# Canonical display spelling for known formats, keyed by a normalized form
# (lowercase, spaces/underscores collapsed to a single hyphen) so
# "Round Robin", "round-robin", and "round_robin" in tournament.yaml all
# resolve to the same on-screen name.
FORMAT_DISPLAY_NAMES = {
    "round-robin": "Round-robin",
}


def _normalize_format(value):
    key = "-".join(value.strip().lower().replace("_", " ").replace("-", " ").split())
    return FORMAT_DISPLAY_NAMES.get(key, value)


# Output graphics styles supported by render/style.py (keep in sync with its STYLES dict).
GRAPHICS_STYLES = {
    "SQL",
    "BOX_DRAWING_LIGHT",
    "BOX_DRAWING_HEAVY",
    "BOX_DRAWING_DOUBLE",
    "BOX_DRAWING_DOUBLE_FRAME",
    "BOX_DRAWING_DOUBLE_FRAME_SOLID",
    "BOX_DRAWING_HEAVY_FRAME",
    "BOX_DRAWING_HEAVY_FRAME_SOLID",
}

# ORDERED: rounds are played and recorded one at a time, in order (the
# default). SIMULTANEOUS: every round's pairings are scheduled upfront and
# players report results whenever they play, in any round, at any time; see
# ChessTournament.py's "round" command for how each mode drives it.
MODES = {"ORDERED", "SIMULTANEOUS"}

# Tiebreak criteria for players level on points, applied in the order listed
# in tournament.yaml; a group still tied after all of them stays tied. See
# standings.py's _rank_groups/_tiebreak_score for how each is computed.
TIEBREAKS = {"WINS_VS_TIED", "WINS", "WINS_AS_BLACK"}


@dataclass
class TournamentMeta:
    format: str
    organizer: str
    timecontrol: str
    name: str
    graphics: str = "SQL"
    mode: str = "ORDERED"
    tiebreaks: list = field(default_factory=list)
    # Points awarded per game outcome. Defaults are standard chess scoring;
    # override in tournament.yaml for other schemes, e.g. Norway Chess uses
    # win_points: 3, draw_points: 1, loss_points: 0.
    win_points: float = 1.0
    draw_points: float = 0.5
    loss_points: float = 0.0

    def __post_init__(self):
        self.format = _normalize_format(self.format)
        self.graphics = self.graphics.strip().upper()
        if self.graphics not in GRAPHICS_STYLES:
            raise ValueError(
                f"Unknown graphics style: {self.graphics!r}. Expected one of: {', '.join(sorted(GRAPHICS_STYLES))}"
            )
        self.mode = self.mode.strip().upper()
        if self.mode not in MODES:
            raise ValueError(f"Unknown mode: {self.mode!r}. Expected one of: {', '.join(sorted(MODES))}")
        self.tiebreaks = [t.strip().upper() for t in self.tiebreaks]
        unknown = [t for t in self.tiebreaks if t not in TIEBREAKS]
        if unknown:
            raise ValueError(
                f"Unknown tiebreak(s): {', '.join(unknown)}. Expected one of: {', '.join(sorted(TIEBREAKS))}"
            )

    @classmethod
    def from_yaml(cls, path):
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        all_fields = {f.name: f for f in fields(cls)}
        required = {
            name
            for name, f in all_fields.items()
            if f.default is dataclasses.MISSING and f.default_factory is dataclasses.MISSING
        }
        missing = required - data.keys()
        if missing:
            raise ValueError(f"{path}: missing required field(s): {', '.join(sorted(missing))}")
        extra = data.keys() - all_fields.keys()
        if extra:
            raise ValueError(f"{path}: unknown field(s): {', '.join(sorted(extra))}")
        return cls(**data)
