# One Building

A 3D block of flats you ride through by lift. Drag from empty to lived in and the neighbours move in, one home at a time. Two flats are still to let, so you can make one your own and save a picture of your front door.

**See it:** https://nchain85-boop.github.io/onebuilding/

A concept by Tidewright. The building, the neighbours and the flats are invented, and nothing is for rent. Nothing you type leaves your device unless you share your own link.

## What you can do

- **Ride the lift.** Press a floor, or tap a landing. Buttons pressed during a ride wait their turn.
- **Fill the building.** One drag moves everyone in. Inside a flat, the same drag works for that home alone.
- **Meet the neighbours.** Tap any flat, its front door, or its button beside the lift, then tap the dots.
- **Make a flat yours.** Wallpaper, front door, doormat words, name and something to stand outside. Save a picture or copy a link that brings it back.
- **Ask to view** a flat that is to let.
- **Caretaker's desk.** The other side of the counter: a key board showing which flats are free, and a book of viewings to confirm or turn down.
- English and simplified Chinese. Sound is off until you tap it.

## Run it

Any static server works: `python3 -m http.server 8080`, then open http://localhost:8080. There are no outside services.

To change the code: `npm install`, then `npm run build`, which runs the tests and bundles `js/` into `app.js`.

| Add to the address | What it does |
|---|---|
| `?lang=en` or `?lang=zh` | Choose the language |
| `?g=0.5` | How full the building is, from 0 to 1 |
| `?floor=4`, `?see=7` | Start with the lift at a floor, or inside a flat |
| `?hold` | Stop the clock; step it with `oneBuilding.step(1/30)` for filming |
| `?perf` | Show frames a second |
| `?flat` | The version without 3D |

## How it was made

| Where | What |
|---|---|
| `models/` | Everything is modelled in Blender with Python: `kit.py` (tools), `parts.py` (building, lift, flats 5 and 6), `flats.py` (the other homes, roof and ground) |
| `models/bake.py` | Works out the light on every corner and packs each part for the page. `models/all.sh` runs the lot in about half an hour |
| `tex/` | Draws the wallpapers, tiles, bricks and wood. No photographs are used |
| `js/rules.js` | The lift, the moving in, your flat and the desk, with no drawing code. Tested in `tests/` |
| `js/gl.js` | Draws the scene with plain WebGL 2 |
| `js/app.js`, `js/words.js`, `js/sound.js` | The page, its words and its sounds |

## Licences

Lettering: [Overpass](https://github.com/RedHatOfficial/Overpass) and [Noto Sans SC](https://github.com/notofonts/noto-cjk), both under the SIL Open Font License 1.1 (https://openfontlicense.org), cut down to the characters used. No other libraries are shipped.
