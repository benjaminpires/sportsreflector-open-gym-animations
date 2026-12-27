"""Build a portable exercise library from a local SportsReflector checkout."""

import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
CATALOG = ROOT / "animations-manifest-latest.json"


def select(args):
    rows = json.loads(CATALOG.read_text(encoding="utf-8-sig"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a nonempty array of exercises")
    wanted = set(args.slug)
    selected = []
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or not all(
            isinstance(row.get(key), str) and row[key].strip()
            for key in ("slug", "exercise", "equipment", "group", "license", "credit")
        ):
            raise ValueError("incomplete exercise metadata or attribution")
        slug = row["slug"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in seen:
            raise ValueError(f"invalid or duplicate exercise slug: {slug!r}")
        seen.add(slug)
        if wanted and slug not in wanted:
            continue
        if args.equipment and row["equipment"].casefold() != args.equipment.casefold():
            continue
        if args.group and row["group"].casefold() != args.group.casefold():
            continue
        for key, path in (("video", f"videos/{slug}.mp4"), ("poster", f"posters/{slug}.jpg")):
            if row.get(key) != "/animations-media/" + path:
                raise ValueError(f"unexpected {key} path for {slug}")
            row[key] = path
        selected.append(row)
    missing = wanted - {row["slug"] for row in selected}
    if missing:
        raise ValueError("unknown or filtered out: " + ", ".join(sorted(missing)))
    if not selected:
        raise ValueError("no matching exercises (try --list without filters)")
    return selected


def write_pack(rows, output):
    names = ["LICENSE", "CREDIT.md"]
    for row in rows:
        names.extend((row["video"], row["poster"]))
    for name in names:
        path = ROOT / name
        if (
            path.parent.is_symlink()
            or path.is_symlink()
            or not path.is_file()
            or not path.stat().st_size
        ):
            raise ValueError(f"missing, empty or symlinked file: {name}")

    # Exclusive creation protects existing files. Remove only our own incomplete
    # archive on an interrupted read/write. Fixed timestamps make builds repeatable.
    stream = output.open("xb")
    try:
        with stream, ZipFile(stream, "w") as archive:
            manifest = json.dumps(rows, indent=2, ensure_ascii=False) + "\n"
            archive.writestr(ZipInfo("manifest.json"), manifest.encode("utf-8"))
            for name in names:
                archive.writestr(ZipInfo(name), (ROOT / name).read_bytes())
    except BaseException:
        output.unlink(missing_ok=True)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--equipment", help="equipment name, e.g. Dumbbell")
    parser.add_argument("--group", help="group name, e.g. Legs & Glutes")
    parser.add_argument("--slug", action="append", default=[], help="exercise slug (repeatable)")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--list", action="store_true", help="list matches without writing a ZIP")
    mode.add_argument("-o", "--output", type=Path, metavar="ZIP", help="new ZIP file")
    args = parser.parse_args()
    try:
        rows = select(args)
        if args.list:
            for row in rows:
                print(f"{row['slug']}\t{row['exercise']}\t{row['equipment']}\t{row['group']}")
        else:
            write_pack(rows, args.output)
            print(f"Packed {len(rows)} exercises into {args.output}")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
