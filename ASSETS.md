# Banner assets

The optional [189-banner game-art ZIP](game-art-pack.zip) is described in [its own artwork credits](docs/game-art-credits.md) and is not licensed under this repository’s MIT license. The material below describes the original fallback pack only.

The public pack contains 189 original, cinematic-style illustrations with custom title lettering. Each existing title, filename, and alias is preserved. The catalog includes titles from the public [PlayStation Store download charts](https://blog.playstation.com/2026/12/07/playstation-store-november-2026s-top-downloads/) and all 100 ranked entries in the [December 9, 2026 Metacritic snapshot](docs/metacritic-ps5-top-100.json), including separately ranked editions and expansions.

The redesigned banners use original, layered scenes, shaped light and shadow, and lettering optimized for the Scroll. The Grand Theft Auto VI banner depicts an original sunset cityscape. These are project illustrations, not publisher key art, game screenshots, or official logos. No private library exports, account data, fonts, or home overlays are included. Game names and marks belong to their respective owners; the project is independent and not endorsed by Sony, Glance, or game publishers.

The bundled PNGs are metadata-free, still RGB images at exactly 192 × 32. The downloadable ZIP includes those same PNGs, the public title/alias manifest, these notes, and the license. The fallback gallery previews those shipped PNGs directly.

## Regenerate artwork

With Pillow installed, run this from the repository root, writing to a separate directory:

```sh
python render-pack.py --manifest banners/manifest.json --output /path/to/new-banners
```

The renderer uses installed system fonts (default paths are for macOS). On other systems supply paths to a condensed bold sans, bold serif, and italic sans with `--sans`, `--serif` and `--italic`. Different fonts can change the pixels. The earlier pixel-art generators are retained for reference; they do not reproduce this pack.

For your own local overrides, see the [Docker artwork guide](docs/docker-setup.md#custom-cinematic-banners).
