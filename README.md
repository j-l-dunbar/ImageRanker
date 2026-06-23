# ImageRanker

A command-line tool for ranking images using an [Elo rating system](https://en.wikipedia.org/wiki/Elo_rating_system). Images are presented in pairs and you pick the better one — scores update automatically after each comparison.

---

## How It Works

Images are sampled in batches from a target folder. Within each batch, pairs are shown side-by-side in a fullscreen matplotlib window. You press a key to select the winner, and each image's Elo score is updated accordingly. Scores are saved to a `ratings.csv` file after every session.

---

## Requirements

```
matplotlib
pandas
numpy
Pillow
```

Install with:

```bash
pip install matplotlib pandas numpy Pillow
```

---

## Usage

```bash
python imageranker.py
```

By default, this will look for images in the current directory and run 150 rounds.

### Options

| Flag | Long form | Default | Description |
|------|-----------|---------|-------------|
| `-p` | `--path` | `.` | Directory containing images to rank |
| `-r` | `--rounds` | `150` | Number of batches to run before exiting |
| `-n` | `--n_pairs_checked` | `batch_size` | Number of pairs compared per round |
| `-s` | `--batch_size` | `2` | Number of images sampled per batch |
| `-u` | `--update_strength` | `64` | Max Elo score change per comparison |
| `-w` | `--windows_amp` | `None` | JSON list of `[centre, amplitude]` ranges to sample from (e.g. `"[[1000, 200]]"`) |
| `-f` | `--fullscreen` | `True` | Open in fullscreen mode |
| `-v` | `--verbose` | `True` | Print configuration on startup |

### Example

```bash
python imageranker.py -p ~/photos -r 50 -u 32
```

---

## Controls

| Key(s) | Action |
|--------|--------|
| `←` `j` `d` `-` `1` | Left image wins |
| `→` `k` `f` `=` `2` | Right image wins |
| `↑` `Backspace` `` ` `` | Skip this pair |
| `,` | Delete left image |
| `.` | Delete right image |
| Any other key | Exit |

---

## Ratings File

Scores are stored in `ratings.csv` in the target directory:

```
filename,rating
photo_001.jpg,1042.3
photo_002.jpg,983.7
...
```

- Images start with a default score of `1000`
- Scores update after every comparison using the Elo formula
- The file is saved automatically on exit
- If an `alt_ratings.csv` exists in the same directory, scores from it will be used as starting values for any matching filenames

---

## Sampling Windows (`--windows_amp`)

By default, images are sampled randomly from the entire pool. The `--windows_amp` option lets you focus comparisons on a specific score range, which is useful for fine-tuning rankings in a particular tier.

Pass a JSON list of `[centre, amplitude]` pairs:

```bash
python imageranker.py -w "[[1000, 150], [1300, 100]]"
```

This would sample images with scores between 850–1150 or 1200–1400. If too few images fall in range, the window expands automatically up to 15 times before giving up.

---

## Supported Image Formats

`.jpg` · `.jpeg` · `.png` · `.webp`
