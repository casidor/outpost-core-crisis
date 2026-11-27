"""Build the sprite sheets in assets/sprites from the sprite pack.

Usage: python tools/import_sprites.py <path/to/outpost_sprites.zip>

The pack ships 256x256 PNGs that are exact 8x upscales of 32 px pixel art.
Each image is downsampled with nearest-neighbour back to TILE_SIZE and placed
into its sheet at the index given by src/ui/sprite_layout.py.
"""

import io
import sys
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.ui import sprite_layout as layout  # noqa: E402

OUT_DIR = ROOT / "assets" / "sprites"


def sheet_slot(name):
    group, stem = name.removesuffix(".png").split("/")
    parts = stem.split("_")
    if group == "terrain":
        if parts[0] == "ground":
            return "terrain", layout.ground_index(int(parts[1]))
        if parts[0] == "boulder":
            return "terrain", layout.boulder_index(int(parts[1]))
        return "rocks", layout.rock_index(int(parts[1]), int(parts[2]))
    if group == "corrosion":
        mask, stage, variant = map(int, parts)
        return "corrosion", layout.corrosion_index(mask, stage, variant)
    if group == "deposits":
        depleted = parts[-1] == "depleted"
        return "deposits", layout.deposit_index(parts[0], int(parts[1]), depleted)
    if group == "buildings":
        if stem == "drill_base":
            return "buildings", layout.building_index("drill", 0)
        if stem.startswith("drill_head_"):
            return "buildings", layout.drill_head_index(int(parts[-1]))
        kind, frame = stem.rsplit("_", 1)
        return "buildings", layout.building_index(kind, int(frame))
    raise ValueError(f"unknown sprite: {name}")


def main(zip_path):
    size = layout.TILE_SIZE
    sheets = {}
    for name, (columns, count) in layout.SHEETS.items():
        rows = (count + columns - 1) // columns
        sheets[name] = Image.new("RGBA", (columns * size, rows * size))
    placed = 0
    with zipfile.ZipFile(zip_path) as archive:
        for name in archive.namelist():
            if not name.lower().endswith(".png"):
                continue
            sheet, index = sheet_slot(name)
            columns = layout.SHEETS[sheet][0]
            image = Image.open(io.BytesIO(archive.read(name))).convert("RGBA")
            image = image.resize((size, size), Image.NEAREST)
            sheets[sheet].paste(image, ((index % columns) * size, (index // columns) * size))
            placed += 1
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, image in sheets.items():
        image.save(OUT_DIR / f"{name}.png", optimize=True)
    print(f"Placed {placed} sprites into {len(sheets)} sheets in {OUT_DIR}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
