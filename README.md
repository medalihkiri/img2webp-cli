# img2webp-cli

Fast, parallel Python CLI tool for recursive batch conversion of JPEG and PNG images to WebP.

## Features

- **Multiprocessing** via `ProcessPoolExecutor` (`--no-parallel` optional)
- **EXIF Orientation Preservation** via `ImageOps.exif_transpose`
- **Smart Size Guard**: Automatically discards the `.webp` output if it is larger than the original file
- **Alpha Channel Support**: Keeps transparency for `RGBA` / `P` images

## How to Use

### 1. Install

```bash
pip install -r requirements.txt
```

### 2. Run

```bash
# Convert all JPG/PNG images recursively in one or more directories
python img2webp.py ./images ./assets

# Custom quality (0-100), effort (0-6), and overwrite existing WebP files
python img2webp.py ./images -q 85 -m 6 -f
```

### CLI Options

| Flag | Default | Description |
|---|---|---|
| `directories` | *(required)* | One or more target folders |
| `-q, --quality` | `80` | WebP quality (`0–100`) |
| `-m, --method` | `6` | Compression effort (`0–6`) |
| `-f, --force` | `False` | Overwrite existing `.webp` files |
| `--no-parallel` | `False` | Disable multiprocessing |
