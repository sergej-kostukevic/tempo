import dataclasses
from dataclasses import dataclass, fields

import yaml


@dataclass
class TournamentMeta:
    format: str
    organizer: str
    name: str = ""
    # Points awarded per game outcome. Defaults are standard chess scoring;
    # override in tournament.yaml for other schemes, e.g. Norway Chess uses
    # win_points: 3, draw_points: 1, loss_points: 0.
    win_points: float = 1.0
    draw_points: float = 0.5
    loss_points: float = 0.0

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
