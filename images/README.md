# images/

Put your photos **directly in this folder**. The card uses every `.jpg` / `.png` that sits here.

**You don't have to choose your photos in advance.** Start with all of them in `images/`, build the card, and sort them out from there: move the ones you don't want into a subfolder (or delete them) and rebuild until you like it.

**All subfolders are ignored**, whatever they are called: the build never looks inside them. `ignore/` and `ignore2/` are only examples (rename them, add more, or delete them). Sorting is simply moving files:

```text
images/
  IMG_0001.jpg          used on the card
  IMG_0002.jpg          used on the card
  ignore/               example: move photos into any subfolder and they are skipped
  ignore2/              example: another one, e.g. rejects / duplicates (or just delete them)
  anything_else/        any other subfolder name works exactly the same
  placeholder_*.jpg     generic samples, skipped automatically once real photos are here
```

A handy workflow:

1. Drop all your photos in `images/`.
2. Build and look at `output/Card numbered.png`.
3. Move photos you don't want into a subfolder such as `ignore/` or `ignore2/` (or any folder name you like), or delete them, and build again. Any number of photos works (at least 4): the layout adapts automatically.

Your photos, in `images/` and in every subfolder, are never committed to git: `.gitignore` keeps everything here out of the repo except the generic `placeholder_*.jpg` samples and the example sample images.
