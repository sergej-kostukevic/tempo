import dataclasses


def read_csv_rows(path, model_cls):
    field_types = [f.type for f in dataclasses.fields(model_cls)]
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        values = [v.strip() for v in line.split(",", len(field_types) - 1)]
        rows.append(model_cls(*(cast(v) for cast, v in zip(field_types, values))))
    return rows


def write_csv_rows(path, rows):
    lines = [
        ", ".join(str(getattr(row, f.name)) for f in dataclasses.fields(row)) for row in rows
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
