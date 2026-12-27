# SportsReflector Open 3D Gym Animations (v1.0)

**108 free, open-source 3D gym & strength exercise animations** (720x1280 looping MP4s, matching JPG posters, and structured primary/secondary muscle metadata) licensed under **CC BY 4.0**.

- **Browse, preview & grab 1-line iframe embeds:** [sportsreflector.com/animations](https://sportsreflector.com/animations)
- **Download full v1.0 bundle (ZIP):** [Latest Release](https://github.com/benjaminpires/sportsreflector-open-gym-animations/releases)
- **AI-Score your own reps on iPhone:** [SportsReflector AI Coach (iOS)](https://sportsreflector.com/go/score-lift?utm_source=github&utm_medium=readme)

## What's Included (Release v1.0)

| Equipment | Count | Examples |
| :--- | :---: | :--- |
| **Dumbbell** | 41 | Goblet Squat, Arnold Press, Bulgarian Split Squat, RDL |
| **Machine** | 24 | Hack Squat, Leg Press, Lat Pulldown, Pec Deck |
| **Cable** | 18 | Face Pull, Bayesian Curl, High-to-Low Fly, Woodchop |
| **Barbell** | 17 | Back Squat, Deadlift, Bench Press, Clean & Jerk, Snatch |
| **Bodyweight** | 8 | Pull-Up, Push-Up, Dip, Burpee, Plank |

Every exercise includes:
- Web-optimized looping .mp4 (H.264, yuv420p, +faststart, muted)
- Matching .jpg poster frame (720x1280)
- Clean metadata in [animations-manifest-v1.0.json](animations-manifest-v1.0.json) and [manifest-108.csv](manifest-108.csv) (equipment, group, camera, primary_highlight, secondary_highlight)

*Coming in v2.0: Multi-sport 3D animation pack (Basketball, Soccer, Boxing, Golf, Tennis & more).*

## Build an offline exercise pack

Use Python 3.9+ in a checkout or extracted source archive. No extra packages
or network access are needed. To list the five dumbbell chest exercises and
pack just those videos and posters, run:

```sh
python3 pack.py --equipment Dumbbell --group Chest --list
python3 pack.py --equipment Dumbbell --group Chest -o chest.zip
```

Run `python3 pack.py --list` to see every slug, exercise, equipment and group.
Equipment and group names are case-insensitive. Combine filters to narrow the
selection or repeat `--slug` to pick individual exercises:

```sh
python3 pack.py --slug bw-pushup --slug bw-plank -o bodyweight.zip
python3 pack.py -o full-library.zip
```

Extract the ZIP and resolve `video` and `poster` relative to `manifest.json`.
For example, `bw-plank` uses `videos/bw-plank.mp4` and `posters/bw-plank.jpg`.
The source manifest uses the website's `/animations-media/` prefix and stays
unchanged. Each entry retains its credit and page URL. Every pack includes
`LICENSE` and `CREDIT.md`. Display the attribution below when publishing.

Choose a new output filename. An existing file, an empty selection, an
unmatched slug or missing media stops the export. To test the packer, run
`python3 -m unittest discover -s tests -v`.

## Required Attribution (CC BY 4.0)

Free for **personal or commercial projects** (apps, websites, client workout plans, YouTube videos) as long as you credit **SportsReflector**:

- **Websites, Blogs & Notion:** 3D Exercise Animations by SportsReflector (https://sportsreflector.com/animations) -- CC BY 4.0
- **Mobile / Web Apps & Games:** Credit "3D Exercise Animations by SportsReflector (sportsreflector.com) -- CC BY 4.0" in your app's Credits/About screen and store listing.
- **YouTube / TikTok / Reels:** Include "3D Animations: SportsReflector.com (CC BY 4.0)" in the description or keep the bottom-right corner badge visible.

See [CREDIT.md](./CREDIT.md) and [LICENSE](./LICENSE) for full terms.

## Need Clean, Unbranded Commercial Files?
For unbranded master MP4s without visible credit or attribution requirements, email **benjamin_pires@sportsreflector.com**.
