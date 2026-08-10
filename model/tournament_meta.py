from dataclasses import dataclass, fields

import yaml


@dataclass
class TournamentMeta:
    format: str
    organizer: str

    @classmethod
    def from_yaml(cls, path):
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        known = {f.name for f in fields(cls)}
        missing = known - data.keys()
        if missing:
            raise ValueError(f"{path}: missing required field(s): {', '.join(sorted(missing))}")
        extra = data.keys() - known
        if extra:
            raise ValueError(f"{path}: unknown field(s): {', '.join(sorted(extra))}")
        return cls(**data)
