# Riftloom

**Bend the road. Guard the sky.** Defend a floating island by pulling a stretch of the enemy route into a loop around one of your towers.

## Install and launch

Use Python 3.12 and Pygame-CE 2.5.x on a desktop computer. Extract the archive and open a terminal in the Riftloom folder containing `main.py`. A fresh Python environment keeps the two different packages that use the name `pygame` separate.

```bash
python --version
pip install "pygame-ce>=2.5,<2.6"
python main.py
```

The version constraint keeps the install on the requested 2.5 series. The unpinned install command is `pip install pygame-ce`. Use one install command. Pygame-CE is the only dependency. Sprites, UI lettering, terrain and sound effects are made in memory. The game runs offline and starts silently if no sound device is available.

## Your first wave

1. Select **Play**, **Sunwake**, then **Standard**. Read the two modifiers on the setup screen.
2. Build a **Volta** and a **Lance** on either side of the central road, where the two branches reunite. Keep both in reach of the dotted flight line.
3. Press **Space**. Add a **Kestrel** when you earn enough. Try turning that Kestrel into a loop next to Volta.
4. Hover over a tower card before buying. Select a built tower to see its stats and next upgrade. The bottom strip shows the next wave, units queued to spawn or survivors. Hover over the icons for enemy traits.

## Roadweave

During a wave, press **W** or click **Roadweave**. Choose a tower, then a road tile between the entrance and the core. A selected tower is already picked. Time drops to quarter speed while aiming. Right-click cancels without spending the charge.

For **8 combat seconds**, the tower stops firing or giving buffs. Each ground enemy entering that tile makes one lap around the tower, then returns to the same lane. The tower cannot be upgraded or sold while powering a loop. A foe already circling finishes its lap even after the entrance closes. Kites ignore the weave.

Recharge starts on activation and takes **22 combat seconds**, or **16** with Silk. An empty battlefield closes the entrance and pauses recharge until the next wave. A gate before a fork catches both branches. A gate after the fork catches only enemies using that lane. Try weaving a fast lane into a group of slow-firing Kilns or drawing the Regent back into range of a Lance.

## Controls

| Input | Action |
| --- | --- |
| Left click | Choose a card, place a tower, select a built tower or choose a weave endpoint |
| Right click | Cancel placement, targeting or selection |
| 1–6 | Choose the corresponding tower. On the map menu use 1–3 for islands |
| Space | Launch a wave or overlap the next wave once the current queue empties |
| W | Start or cancel Roadweave |
| U / S | Upgrade or sell the selected tower |
| T | Cycle First, Strong and Air priority on an attacking tower |
| F | Cycle 1×, 2× and 3× speed |
| P | Pause or resume. Losing window focus also pauses combat |
| Esc | Cancel an active selection, pause or go back |
| H / left and right arrows | Open or close the guide and turn its pages |
| M | Toggle sound |
| Enter | Start from the title, launch Standard from setup, resume or replay after a result |

**First** targets the least remaining route distance including a current loop. **Strong** prefers the highest current HP. **Air** prioritises Kites, then falls back to ground targets. A Kiln always fires at ground units. Lance starts on Strong. Other attacking towers start on First.

The game draws at 1152 × 648 and fits a resizable window with nearest-neighbour scaling. Clicks in the letterbox margins are ignored. Combat uses a 60 Hz simulation driven by elapsed time with a 60 FPS rendering target.

## Towers

Prices are in shards. Each upgrade price is paid once, in order. R is range in tiles. The fire rate counts volleys per second. A cyan pip indicates a Choir buff.

| Key | Tower | Base | Tier 1 | Tier 2 | Tier 3 |
| --- | --- | ---: | --- | --- | --- |
| 1 | Kestrel, rapid shots | 70 | 65, range and speed | 120, twin third volley | 215, twin fire and half armour |
| 2 | Kiln, ground splash | 115 | 85, wider blast | 145, strip 5 armour | 245, leave fire for 2s |
| 3 | Rime, slowing bolts | 85 | 70, 45% chill | 130, area chill | 205, freeze every third bolt |
| 4 | Volta, chain lightning | 130 | 100, five targets | 160, bypass armour | 270, seven targets and longer arcs |
| 5 | Lance, piercing sniper | 145 | 110, range and +50% vs air | 170, mark for 25% extra damage | 295, execute non-bosses at 25% HP or less |
| 6 | Choir, nearby fire rate | 105 | 90, add range | 145, +16% power | 225, +49% rate and +28% power |

Choirs support attacking towers. Only the highest tier in range applies. A tower sells for **75% of total spending**, rounded down. A launch starts with 325 shards and 18 lives before modifiers. Kills pay once each. Clearing wave N pays 39 + 5 × min(N, 15) shards before modifiers. Leaks cost lives and give no kill reward.

## Enemies

| Enemy | Core damage | What to watch |
| --- | ---: | --- |
| Skitter | 1 | Fast. Cover the end of each lane |
| Bastion | 3 | High health. Combine Strong targeting and chill |
| Kite | 2 | Flies straight to the core. Cover the dotted line |
| Bulwark | 2 | Blocks 7 damage per regular hit. Use Lance or armour stripping |
| Bloom | 2 | Splits into two fast Motes when killed |
| Mote | 1 | Can escape if a Bloom splits close to the core |
| Cantor | 2 | Heals nearby allies every 2.4 seconds |
| The Regent | 99 | Raises a 3.3s shield and calls three Kites at 70% and 35% HP |

The Regent resists chill and is immune to freezing and execution. Its shield reduces incoming damage by 68%. A leak from the Regent ends the run.

## Maps, modes and modifiers

- **Sunwake** has a central merge followed by a long bend. Defend both passes.
- **Cinderfall** has unequal lanes and craters. Cover the short lower approach.
- **Moonrift** has four possible routes. Make the most of the two pads beside the narrow bridge.
- **Standard** ends after ten cleared waves, including the Regent and all summons. Reaching zero lives takes priority over a wave clear.
- **Endless** continues past wave ten with rising health and mixed packs. The Regent returns every fifth wave. Play until the core falls.
- Between waves there is unlimited building time. Calling a wave early leaves earlier enemies alive. Each wave pays only after all of its enemies, Motes and summons have resolved.

Each setup draws one boon and one hazard. Hover over the two names in the HUD to see their effects. **Reroll** changes the pair before play. **Restart** restores the same map, mode and modifier pair with an empty board. Choose **New run** for another setup.

| Boon | Effect | Hazard | Effect |
| --- | --- | --- | --- |
| Cache | +60 starting shards | Gale | +9% ground speed |
| Silk | 16s Roadweave recharge | Shell | +10% enemy HP |
| Lens | +10% tower range | Storm | +30% flying HP |
| Mint | +15 shards per clear | Cracks | 4 fewer starting lives |

## Gameplay tuning

| File | What it controls |
| --- | --- |
| `data/balance.py` | Tower tiers, prices, base enemy stats, scaling, standard packs, effect strengths, timing and modifier labels |
| `data/lands.py` | Route bends, scenery, gaps and palettes. Roads must be continuous, axis-aligned, free of obstacles and share endpoints |
| `game/board.py` | Route validation, flight line and tile projection |
| `game/waves.py` | Spawn intervals, lane assignment, overlap accounting and Endless composition |
| `game/match.py` | Economy, modifier application, support refresh, enemy abilities and outcome order |
| `game/combat.py` and `game/towers.py` | Hits, projectiles, special attacks, target choice and support |
| `game/weave.py` | Capture threshold, cooldown, loop geometry and return progress |
| `assets_gen/` | Procedural art, palette ramps, glyphs, animation frames and synthesized tones |

## Automated tests

Run from the same folder as the launcher.

```bash
python -m compileall -q .
python -c "import main"
python main.py --smoke-test
```

The smoke test sets both SDL drivers to dummy automatically. On a POSIX shell the equivalent explicit command is `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python main.py --smoke-test`.

Success prints the campaign results and exits with status 0. A failed check raises an error and exits with a nonzero status. The tests exercise the real simulation at 1/60 second per step with no frame waits. They use deterministic purchases, automatic aiming and earned shards in full runs. Isolated regression cases set up specific positions to check edge conditions.

### Five manual checks

- [ ] **Placement**. Resize the window. Buy on open ground, then try a road, a rock and an occupied tile. Only the valid purchase should cost shards.
- [ ] **Upgrades and sales**. Max a Kestrel, check the tier art and sell it. A fully upgraded Kestrel returns 352 shards. A second sale must do nothing.
- [ ] **Roadweave**. During combat try the core, then a road. Watch the tower sleep, the foes return to their lane and recharge complete. Check that a Kite flies through.
- [ ] **Boss and victory**. Clear wave ten, watch both shield phases, and finish any Kites and Motes. Check the victory totals.
- [ ] **Defeat and restart**. Leave the board empty and send waves until the core falls. Restart and verify initial lives, shards, modifiers, an empty board and a charged weave.
