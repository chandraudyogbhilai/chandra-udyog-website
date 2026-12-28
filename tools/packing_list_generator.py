#!/usr/bin/env python3
"""Packing-list and dispatch weight summary generator.

Reads a simple CSV of fabricated items and produces a checked packing list
with line totals, total pieces and total dispatch weight. It is meant for
small structural fabrication shops that prepare dispatch paperwork from a
spreadsheet export instead of re-typing totals by hand.

Input CSV columns (header row required):
    mark,description,qty,unit_weight_kg
Optional columns:
    length_m,width_m,height_m,remarks

Example input:
    mark,description,qty,unit_weight_kg,length_m
    B1,Main beam,2,450.5,6.0
    C1,Column,4,320,4.5
    PL1,Base plate,8,12.25,

Example use:
    python3 tools/packing_list_generator.py items.csv
    python3 tools/packing_list_generator.py items.csv --format csv -o packing.csv
    python3 tools/packing_list_generator.py items.csv --title "Load 1"

Weights are taken as given (theoretical or weighed). This tool only checks
the arithmetic and the input shape; always verify unit weights against the
drawing, section table or weighbridge slip before dispatch or billing.
"""

from __future__ import annotations

import argparse
import csv
import io
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PackingItem:
    mark: str
    description: str
    qty: int
    unit_weight_kg: float
    length_m: float | None = None
    width_m: float | None = None
    height_m: float | None = None
    remarks: str = ""

    @property
    def line_weight_kg(self) -> float:
        return self.qty * self.unit_weight_kg


@dataclass(frozen=True)
class PackingSummary:
    items: tuple[PackingItem, ...]
    total_pieces: int
    total_weight_kg: float

    @property
    def total_weight_tonnes(self) -> float:
        return self.total_weight_kg / 1000.0

    @property
    def heaviest_line(self) -> PackingItem | None:
        if not self.items:
            return None
        return max(self.items, key=lambda item: item.line_weight_kg)


REQUIRED_COLUMNS = ("mark", "description", "qty", "unit_weight_kg")


def _parse_optional_float(row: dict, column: str, line_no: int) -> float | None:
    raw = (row.get(column) or "").strip()
    if not raw:
        return None
    try:
        value = float(raw)
    except ValueError as exc:
        raise ValueError(f"line {line_no}: {column} must be a number, got {raw!r}") from exc
    if value < 0:
        raise ValueError(f"line {line_no}: {column} must not be negative")
    return value


def parse_items(csv_text: str) -> list[PackingItem]:
    """Parse and validate packing-list CSV text."""
    reader = csv.DictReader(io.StringIO(csv_text))
    if reader.fieldnames is None:
        raise ValueError("input CSV is empty; a header row is required")
    headers = [name.strip().lower() for name in reader.fieldnames if name]
    missing = [column for column in REQUIRED_COLUMNS if column not in headers]
    if missing:
        raise ValueError(f"input CSV is missing required column(s): {', '.join(missing)}")

    items: list[PackingItem] = []
    for line_no, raw_row in enumerate(reader, start=2):
        row = {(key or "").strip().lower(): (value or "") for key, value in raw_row.items()}
        if not any(value.strip() for value in row.values()):
            continue  # tolerate blank lines in spreadsheet exports

        mark = row.get("mark", "").strip()
        description = row.get("description", "").strip()
        if not mark:
            raise ValueError(f"line {line_no}: mark must not be empty")
        if not description:
            raise ValueError(f"line {line_no}: description must not be empty")

        qty_raw = row.get("qty", "").strip()
        try:
            qty = int(qty_raw)
        except ValueError as exc:
            raise ValueError(f"line {line_no}: qty must be a whole number, got {qty_raw!r}") from exc
        if qty <= 0:
            raise ValueError(f"line {line_no}: qty must be greater than zero")

        unit_raw = row.get("unit_weight_kg", "").strip()
        try:
            unit_weight = float(unit_raw)
        except ValueError as exc:
            raise ValueError(
                f"line {line_no}: unit_weight_kg must be a number, got {unit_raw!r}"
            ) from exc
        if unit_weight < 0:
            raise ValueError(f"line {line_no}: unit_weight_kg must not be negative")

        items.append(
            PackingItem(
                mark=mark,
                description=description,
                qty=qty,
                unit_weight_kg=unit_weight,
                length_m=_parse_optional_float(row, "length_m", line_no),
                width_m=_parse_optional_float(row, "width_m", line_no),
                height_m=_parse_optional_float(row, "height_m", line_no),
                remarks=row.get("remarks", "").strip(),
            )
        )

    if not items:
        raise ValueError("input CSV contains no item rows")
    return items


def summarise(items: list[PackingItem]) -> PackingSummary:
    return PackingSummary(
        items=tuple(items),
        total_pieces=sum(item.qty for item in items),
        total_weight_kg=sum(item.line_weight_kg for item in items),
    )


def _fmt(value: float | None, places: int = 2) -> str:
    return "" if value is None else f"{value:.{places}f}"


def render_markdown(summary: PackingSummary, title: str = "Packing List") -> str:
    lines = [
        f"# {title}",
        "",
        "| S.No | Mark | Description | Qty | Unit wt (kg) | Line wt (kg) | Length (m) | Remarks |",
        "| ---: | --- | --- | ---: | ---: | ---: | ---: | --- |",
    ]
    for index, item in enumerate(summary.items, start=1):
        lines.append(
            f"| {index} | {item.mark} | {item.description} | {item.qty} | "
            f"{item.unit_weight_kg:.2f} | {item.line_weight_kg:.2f} | "
            f"{_fmt(item.length_m)} | {item.remarks} |"
        )
    lines += [
        "",
        f"- **Total pieces:** {summary.total_pieces}",
        f"- **Total weight:** {summary.total_weight_kg:.2f} kg "
        f"({summary.total_weight_tonnes:.3f} t)",
    ]
    heaviest = summary.heaviest_line
    if heaviest is not None:
        lines.append(
            f"- **Heaviest line:** {heaviest.mark} — {heaviest.line_weight_kg:.2f} kg"
        )
    lines += [
        "",
        "Weights as supplied in the input file. Verify unit weights against the "
        "drawing or weighbridge slip before dispatch or billing.",
        "",
    ]
    return "\n".join(lines)


def render_csv(summary: PackingSummary) -> str:
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(
        ["s_no", "mark", "description", "qty", "unit_weight_kg",
         "line_weight_kg", "length_m", "width_m", "height_m", "remarks"]
    )
    for index, item in enumerate(summary.items, start=1):
        writer.writerow(
            [index, item.mark, item.description, item.qty,
             f"{item.unit_weight_kg:.2f}", f"{item.line_weight_kg:.2f}",
             _fmt(item.length_m), _fmt(item.width_m), _fmt(item.height_m),
             item.remarks]
        )
    writer.writerow(["", "", "TOTAL", summary.total_pieces, "",
                     f"{summary.total_weight_kg:.2f}", "", "", "", ""])
    return output.getvalue()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", help="input CSV file with mark/description/qty/unit_weight_kg")
    parser.add_argument("--format", choices=("markdown", "csv"), default="markdown")
    parser.add_argument("--title", default="Packing List", help="title for Markdown output")
    parser.add_argument("-o", "--output", help="write to this file instead of stdout")
    args = parser.parse_args(argv)

    try:
        items = parse_items(Path(args.input).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    summary = summarise(items)
    rendered = (
        render_markdown(summary, title=args.title)
        if args.format == "markdown"
        else render_csv(summary)
    )
    if args.output:
        Path(args.output).write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
