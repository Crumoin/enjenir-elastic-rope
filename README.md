# Elastic Rope mod for The Enjenir

A Blueprint mod for **The Enjenir** (Unreal Engine 4.27) that adds:

- **Elastic Rope**: a second rope type in the game's own build menu. It's black, stretchy and springs back to shape, with its own Stiffness, Damping and Stretch settings.
- **Unbreakable ropes**: a tick box that stops a rope (normal or elastic) from ever snapping.
- **Per-rope settings**: select any rope in build mode to change its settings, just like the game's other objects.
- **Copy Settings support**: the game's Copy Settings tool also copies the elastic values and the Unbreakable setting.

The normal rope is not changed. Settings are stored on each rope, so they survive Build, saving and loading.

## Installing (players)

1. Install [UE4SS](https://github.com/UE4SS-RE/RE-UE4SS) for The Enjenir, with its **BPModLoaderMod** turned on.
2. Copy `Download/EnjenirElastic.pak` into
   `The_Enjenir/Content/Paks/LogicMods/` (create the `LogicMods` folder if it doesn't exist).
3. Start the game.

## Using it

**Placing ropes:** pick the rope tool. A small pop-out appears above the rope button:

- **Rope / Elastic Rope**: choose which kind of rope to place.
- **Unbreakable**: tick it and every rope you place can't break.
- **Elastic settings (new ropes)**: the sliders used for new elastic ropes.

**Changing a placed rope:** select it. A **Rope settings** box appears next to the game's own rope settings, with the Unbreakable tick box and, for elastic ropes, the three sliders.

### What the elastic settings do

The rope is a chain of short pieces with a spring between each pair.

| Setting | Meaning | Low | High |
|---|---|---|---|
| **Stiffness** (200–10000) | How hard each spring pulls the rope back to shape | Soft bungee, sags a lot | Tight band, barely stretches |
| **Damping** (0–500) | How quickly bouncing dies down | Bouncy, yo-yos | Sluggish, settles without bouncing |
| **Stretch** (5–100) | How far each gap between pieces may open, in cm. The whole rope can stretch much more | Stretches a little, then stops | Can get very long |

For a crossbow-style launcher, try **9000 / 5 / 40**.

### Known limits

- Unticking **Unbreakable** takes effect once the rope is rebuilt, for example after reloading the level. The game gives no way to read back a rope's original break strength.
- Only the rope itself is unbreakable. Beams or logs it is tied to can still break at their own joints.
- The selection box appears when you **click** a rope. Box-selecting ropes doesn't show it.
- Copying settings from a normal rope onto an elastic rope leaves the target elastic.

## How it works

- `ModActor` is spawned by BPModLoader. It finds the player and checks the ropes four times a second.
- New ropes placed with **Elastic Rope** chosen get the actor tag `Elastic`, plus a settings tag `ES_<stiffness>_<damping>_<stretch>`. **Unbreakable** adds the tag `Unbreakable`. The game already saves actor tags, so the settings are saved too.
- For elastic ropes, the mod paints the rope black and sets a limited linear range and a position drive (the spring) on every physics constraint in the rope, using the numbers from the settings tag. This is re-applied after every Build.
- For unbreakable ropes, the mod turns off linear and angular breaking on every physics constraint in the rope.
- Selection and Copy Settings are detected with a left-click hit test under the cursor. For Copy Settings, the mod also reads the player pawn's `Copy_Properties_Actor`.
- Logging goes through BPModLoader's `PrintToModLoader` into `UE4SS.log`, with lines prefixed `[EnjenirElastic]`.

## What's in this repository

| Folder | Contents |
|---|---|
| `UnrealProject/` | The UE 4.27 Blueprint-only project. The mod lives in `Content/Mods/EnjenirElastic/` (`ModActor`, `ElasticMenu`, and a PrimaryAssetLabel putting them in pak chunk 100). |
| `UnrealProject/Content/Blueprint`, `FirstPersonBP`, `Widgets`, `Materials` | **Stand-ins** for game classes. Empty Blueprints with the same names, paths and the few variables the mod uses, so the mod compiles. They are never cooked (`DirectoriesToNeverCook` in `DefaultGame.ini`), so in game the mod links to the real classes. They contain none of the game's content. |
| `GraphText/` | Plain-text copies of the Blueprints. `ModActor_EventGraph.t3d` is the full ModActor event graph in Unreal's copy/paste format. Paste it into a Blueprint graph in UE 4.27, or into [blueprintue.com](https://blueprintue.com) to view it in a browser. The two `.txt` files are the menu widget layouts (UMG designer copy/paste format). |
| `Tools/` | The Python scripts that generated the graphs and widgets. See `Tools/README.md`. |
| `Download/` | The built mod, `EnjenirElastic.pak`. |

## Rebuilding the mod

1. Open `UnrealProject/The_Enjenir.uproject` in **Unreal Engine 4.27**.
2. Package for Windows. With chunking on, the mod ends up in `pakchunk100-WindowsNoEditor.pak`.
3. Rename that file to `EnjenirElastic.pak` and put it in the game's `Content/Paks/LogicMods/`.

## License

MIT. See [LICENSE](LICENSE). This covers the mod's own files only. The Enjenir and its assets belong to their owners and are not included here.
