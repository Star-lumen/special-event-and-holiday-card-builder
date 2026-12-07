# Photo Collage Card Builder

Turn a folder of photos into a print-ready **photo-collage card** for any occasion: holiday cards, wedding save-the-dates, birthday invitations, baby showers, graduation announcements, anniversaries, thank-you cards. One Python script, one folder of photos, one small config file.

You get a card with a grid of your photos around a block of text (a big script headline, a message, names and date, and a footer line for a web address or RSVP details).

![Generic example](examples/card.jpg)

More examples: [wedding](examples/wedding.jpg) · [birthday](examples/birthday.jpg) · [save the date](examples/save_the_date.jpg) · [baby shower](examples/baby_shower.jpg) · [graduation](examples/graduation.jpg) · [anniversary](examples/anniversary.jpg) · [holiday](examples/holiday.jpg)

The photos in these examples are generic placeholders, not real pictures.

## Quick start

```bash
pip install pillow
python3 build_card.py                               # builds the generic card using the placeholder photos
python3 build_card.py --config presets/wedding.json # builds a wedding save-the-date instead
```

Output lands in `output/`:

| File | What it is |
|---|---|
| `Card.png` | The card: 7x5 in (2100x1500 px at 300 dpi). Includes a background-color margin (default 0.25 in) for trimming and printer safety. |
| `Card 4x6.png` | The same card, unscaled, centered on a 6x4 in (2250x1500 px) canvas with extra background-color bars on the left and right, so it prints on a 4x6 without any stretching. |
| `Card numbered.png` | A preview with a number on every photo, used to rearrange them (see below). |
| `Card numbers.json` | Number -> photo filename for the numbered preview. |

The file name prefix (`Card`) comes from `output_prefix` in the config.

## Make your own card

1. **Add photos.** You don't need to choose them in advance: start by dropping *all* your photos (`.jpg` / `.png`) directly into `images/`, then sort them out from there. The placeholders (`placeholder_*.jpg`) are skipped automatically once real photos are present. After a first build, move the photos you don't want into any subfolder of `images/` (or delete them). Every subfolder is skipped, whatever its name; `ignore/` and `ignore2/` are only examples. See [Sorting your photos](#sorting-your-photos).
2. **Edit the text and colors.** Copy a preset or edit `card.json` (see the config reference below).
3. **Build.** `python3 build_card.py` (or `--config presets/<name>.json`).
4. **Arrange.** Open `output/Card numbered.png`, then move photos around with `--swap` / `--move` (below).
5. **Print.** Use `Card.png` for 5x7 and `Card 4x6.png` for 4x6.

### Occasion presets

`presets/` has ready-to-edit configs. Copy one, change the words, point `--config` at it.

| Preset | Headline | Typical use |
|---|---|---|
| `holiday.json` | Happy Holidays | Christmas / New Year / year-in-review card |
| `wedding.json` | Save the Date | Wedding save-the-date, engagement announcement |
| `save_the_date.json` | Save the Date | Any event |
| `birthday.json` | Happy Birthday | Party invitation |
| `baby_shower.json` | Baby Shower | Shower invitation or birth announcement |
| `graduation.json` | Congratulations | Graduation announcement |
| `anniversary.json` | Happy Anniversary | Anniversary party or milestone card |

## Config reference

Settings live in a JSON file (`card.json`, or any file passed with `--config`). Anything you leave out uses the default.

| Key | Default | Meaning |
|---|---|---|
| `headline` | `["Celebrating", "Together"]` | Big script lines (1–3 lines). Sized automatically to fit. |
| `headline_image` | `""` | Optional white-on-transparent PNG to use instead of typed headline text (e.g. text in a font you own). |
| `message` | `"Add a short message here"` | Line under the headline. `""` for none. |
| `names` | `"Name & Name · Date"` | Names / date / who it's from. `""` for none. |
| `footer` | `"Add another message here (RSVP, example.com, etc.)"` | Small italic line: website, RSVP, address. `""` for none. |
| `background` | `"#000000"` | Background, border, gap and 4x6-bar color (hex). See [Colors](#colors). |
| `margin` | `0.25` | Inches of background color kept clear around all photos and text, measured from the edge of the 7x5 file. See [Margins](#margins-and-printer-safe-area). |
| `text_color` | `"#ffffff"` | Text color (hex). See [Colors](#colors). |
| `photo_dir` | `"images"` | Folder of photos (only files directly in it). |
| `layout` | `"layout.json"` | File that remembers the photo order. |
| `output_dir` | `"output"` | Where PNGs are written. |
| `output_prefix` | `"Card"` | Output file name prefix. |
| `layout_mode` | `"auto"` | `"auto"` (grid if the photo count fits, otherwise flow), `"grid"`, or `"flow"`. |
| `text_width`, `text_height` | `680`, `640` | Size of the text block in flow mode (px at 300 dpi). |
| `cols`, `rows` | `8`, `4` | Photo grid size (grid mode). |
| `text_block` | `{"rows":[1,2],"cols":[2,3,4]}` | Which grid cells (0-based) hold the text (grid mode). |
| `names_size` | `68` | Starting font size for the names line. |
| `fonts` | bundled fonts | Paths for `script`, `serif`, `serif_italic`, `bold`. Relative to the project, or absolute. |

## Margins and printer safe area

Printers and photo labs never print exactly to the edge of the paper. Some crop 1-3 mm, some enlarge the image slightly to avoid white edges, and home printers need a blank border. If your photos or text run right to the edge, a little of them can get cut off (print-ordering sites show this as a dashed "safe area" line).

The `margin` setting keeps everything away from the edge. It is the number of **inches of background color around the content**, measured from the edge of the card file:

```json
{ "margin": 0.25 }
```

Try one without editing the config: `python3 build_card.py --margin 0.4`.

| `margin` | Use it for |
|---|---|
| `0.125` | A lab that prints edge to edge and trims only a hair (about the old fixed trim border). Anything important touching the edge risks being clipped. |
| `0.25` (default) | Most photo labs and online print services, where the crop varies by a few millimeters, and home photo printers set to borderless. |
| `0.4` | Home inkjet/laser printers that print only inside a margin (typically 0.12-0.25 in per side, sometimes more on the bottom), or when you plan to trim by hand. |
| `0` | No margin at all. Photos run to the card edge. Only for professional printers that supply a bleed. |

The margin is only background color, so it matches the border and the 4x6 side bars. A bigger margin makes the photos and text slightly smaller. Allowed range: 0 to 1 inch. If you trim by hand, remember the margin counts from the file edge, so the visible border after trimming 0.125 in is `margin - 0.125`.

## Colors

Two settings control the colors, both in the config file (`card.json` or a preset):

```json
{ "background": "#14213d", "text_color": "#ffffff" }
```

* **`background`** is any hex color (default black, `#000000`). It fills the trim border around the card, the thin gaps between photos, and the area behind the text. The 4x6 version uses the same color for the extra bars on its left and right, so the whole print stays one color.
* **`text_color`** is the color of the headline, message, names and footer (default white). Keep it light on a dark background, or dark on a light one, for readability.
* Photos are never tinted. Only the space around them changes.

The presets each choose their own background: `holiday` is black, `wedding` navy (`#14213d`), `birthday` plum (`#2b1b3d`), `save_the_date` deep green (`#0b3d2e`), `baby_shower` slate blue (`#1f3a4d`), `graduation` burgundy (`#3a0d14`) and `anniversary` charcoal (`#1c1c1c`). Pick one as a starting point or set your own. A quick way to try colors: `python3 build_card.py --config presets/wedding.json --out-dir /tmp/try`, then look at the PNG there. If you leave `background` out, the default black in `DEFAULTS` at the top of `build_card.py` is used. Change it there to make every card default to a different color. The numbered preview always draws its number circles in black with a white outline, whatever the background.

## Sorting your photos

You don't have to pick your photos up front. **Start with all of your pictures in `images/`, build, and sort them out from there** by moving files (not by editing any settings):

```text
images/
  IMG_0001.jpg          used on the card
  IMG_0002.jpg          used on the card
  ignore/               example: move photos into any subfolder to skip them for now
  ignore2/              example: another one, e.g. rejects and duplicates (or just delete them)
  anything_else/        any other subfolder name works exactly the same
  placeholder_*.jpg     generic samples, skipped once real photos are present
```

Only files directly in `images/` count. **All subdirectories are ignored, whatever they are called**: the build never looks inside them, and git never tracks your photos in them. The `ignore/` and `ignore2/` folders in this repo are only examples to show the idea (they hold a few gray "IGNORED" sample images); you can rename them, add more, or delete them. Rebuild after each round of moving and check `output/Card numbered.png`. The layout adapts to the new count automatically (see below). Git ignores all of your photos, including those in the ignored folders. Details are in [`images/README.md`](images/README.md).

## How many photos do I need?

**Any number, from 4 up.** The layout adapts to however many photos are in `images/`:

| Photos | What you get |
|---|---|
| Exactly fits the grid | A tidy grid (default 8 columns x 4 rows around a 3x2 text block = 26 cells). A portrait photo takes 1 cell and a landscape photo takes 2, so for example 26 portraits, or 14 portraits + 6 landscapes = 20 photos. The example cards above use that 20-photo mix. |
| Any other count | An automatic **flow layout**: rows of photos with the text block in the middle. The script picks the number of rows so tiles stay close to a 3:4 portrait shape, splits the photos across the rows, and sizes tiles in each row to fill it edge to edge (landscape photos come out wider). Nothing is left empty. |
| 4 to about 8 | A compact version with the text in the center and a few large photos on each side. |

![12 photos](examples/flow_12_photos.jpg) ![5 photos](examples/flow_5_photos.jpg)

You don't have to pick a mode; `"layout_mode": "auto"` (the default) uses the grid when the count fits and the flow layout otherwise. Force one with `"layout_mode": "grid"` or `"flow"`. In flow mode, `text_width` and `text_height` (pixels at 300 dpi, defaults 680 x 640) set the size of the text block. The grid is controlled with `cols`, `rows` and `text_block`. For example, a smaller grid card:

```json
{ "layout_mode": "grid", "cols": 6, "rows": 3, "text_block": { "rows": [1], "cols": [2, 3] } }
```

(6x3 = 18 cells, minus a 2-cell text block = 16 photo cells. In forced `grid` mode the photo count must match the cells exactly, and the script says how far off you are.) With very many photos (50+) the tiles get small, so consider printing larger or choosing fewer photos. Photos are never stretched: each is scaled uniformly and center-cropped to its tile, biased slightly upward so heads stay in frame. Portrait phone photos (3:4) fit best.

## Arranging photos

The photo order is saved in `layout.json` (an ordered list of file names). The first build creates it with a color-balanced shuffle.

```bash
python3 build_card.py --shuffle         # new color-balanced order (overwrites layout.json)
python3 build_card.py --swap 21 4       # swap photos 21 and 4
python3 build_card.py --move 19 22      # move photo 19 to just after photo 22
```

Numbers are the ones printed on `Card numbered.png` (left to right, top to bottom; the wide photo counts as one number). Each command rebuilds all three images and **renumbers** the photos, so look at the new numbered preview before the next change. A three-way rotation is just two swaps, or edit `layout.json` by hand.

`--shuffle` tries to keep similar colors apart (no corner that is all sand or all green) and keeps every region of the card near the overall average color.

## Keeping photos private (git)

This project is set up to be shared without sharing your photos:

* `.gitignore` ignores everything in `images/` (including every subfolder you create) except the generic `placeholder_*.jpg` samples, the example sample images in `images/ignore/` and `images/ignore2/`, and `images/README.md`. It also ignores `output/`.
* Files named `*.local.json` / `*.local.png` are ignored. If `card.local.json` exists it is used automatically instead of `card.json`, so you can keep your real names, dates and photo order out of version control. In `card.local.json`, set `"layout": "layout.local.json"` so your real photo order is not committed either.

Typical private setup:

```text
images/                  your real photos (ignored)
card.local.json          your real text (ignored)
layout.local.json        your real photo order (ignored)
```

## Project layout

```text
build_card.py            the builder (all logic lives here)
make_placeholders.py     regenerates the generic placeholder photos in images/
card.json                generic default text and settings
layout.json              photo order for the placeholder photos
presets/                 occasion configs (wedding, birthday, ...)
images/                  photos (placeholders are checked in); the example subfolders ignore/ and ignore2/ show how to set photos aside (any subfolder is ignored)
assets/fonts/            bundled open fonts (Great Vibes, Crimson Text) and their licenses
examples/                preview images used in this README
output/                  generated cards (ignored by git)
```

## Requirements

* Python 3.8+ and [Pillow](https://pypi.org/project/Pillow/) (`pip install pillow`). Nothing else.
* Fonts are bundled, so it runs the same on Linux, macOS and Windows.

## Tips

* **Print sizes:** at 300 dpi the card is 7x5 in. Trim at the border for 5x7; use the 4x6 file as-is for a 4x6 print. If an ordering site crops your edges, raise `margin` (see [Margins](#margins-and-printer-safe-area)).
* **Colors:** a dark navy or deep green background (`"background": "#14213d"`) looks good for weddings and parties; keep `text_color` light for contrast.
* **Different fonts:** replace the paths under `fonts` (any TrueType/OpenType file). A script/handwriting font works best for `script`.
* **Own headline lettering:** export your headline as white text on a transparent PNG and point `headline_image` at it.
* **Social / digital version:** the 7x5 PNG scales down well; the examples in `examples/` are 1050x750 JPEGs made that way.
* **Other layouts:** the grid, the text block and the flow layout are config settings; the border is the `margin` setting and the gap between photos is a constant near the top of `build_card.py`.

## Fonts and licenses

The code in this project is released under the [MIT License](LICENSE). The bundled fonts keep their own licenses.

Great Vibes and Crimson Text are bundled under the SIL Open Font License; the license texts are in `assets/fonts/`.
