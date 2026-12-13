# Pixeloria website

The open-beta page for Pixeloria and its optional web3 layer (top heroes minted as in-game assets on the Solana testnet). A static site: `index.html` plus `assets/`. Open it through any web server (for example `py -3 -m http.server 8090` in this folder, then http://localhost:8090).

The page, top to bottom:

1. **Home**: the logo over the animated Sakura District, Play for Free (goes to How to Play) and Summon Now (goes to the Hero Showcase).
2. **How to Play** (`#howto`): the five steps of the beta.
3. **Hero Showcase + Trailer** (`#heroes`, `#trailer`): the hero roster sorted Rare, Epic, Legendary, Mythic, the five elements, and the trailer frame.
4. **Bestiary + Map Info** (`#bestiary`, `#maps`): the monsters, the bosses in their own group, then the three worlds.

Top left of the home screen: **Wiki** opens `wiki.html` (the game wiki) in a new tab; **Help Center** is shown greyed out and is not a link yet.

## Trailer

The trailer frame plays `assets/trailer.mp4`, the 60-second Pixeloria cinematic trailer (1280 × 720, about 21 MB, under GitHub's 25 MB limit for files uploaded in the browser), with `assets/trailer-poster.png` (the logo shot) showing before it plays. Both are made by `py -3 build.py video` in the `trailer` folder, which writes them here.

To show a different trailer, change one place at the top of the `<script>` in `index.html`: a video file in this folder or a YouTube link. Leave it empty for an empty frame marked "Coming soon".

```js
const TRAILER='assets/trailer.mp4';
const TRAILER_POSTER='assets/trailer-poster.png';
```

## Art made in Pixelorama

| Pixelorama project | Exported to | What it is |
|---|---|---|
| `art/logo.pxo` | `assets/logo.png`, `assets/logo-anim.png` | The PIXELORIA logo, 136 × 46, 24 frames at 12 fps (tag `shine`): a thick block font (every stroke 5 px, all letters the same size; the glyphs are in `BLOCK` in `art/make_art.py`) in soft gold with a 2 px indigo extrusion and a navy outline, and a small gold crown with pearls and a lilac gem sitting tilted on the P (drawn in `CROWN_ART`, tilted by `LOGO_TILT`). A glint sweeps across the word and the crown in frames 1–10, then three small sparkles twinkle. Layers: `word`, `crown`, `shine`, `sparkles`. The footer uses frame 1; the big logo plays the sheet. |
| `art/favicon.pxo` | `assets/favicon.png` | The tab icon, 16 × 16: a gold "P" in the logo's style (3 px strokes) with a small sparkle. Layers: `letter`, `spark`. |
| `art/keyart.pxo` | `assets/keyart.png` | The homepage background, 480 × 270, 8 frames (tag `petals`): the Sakura District with drifting sakura petals and no characters, so nothing hides behind the buttons. Layers: `bg`, `petals`. To bring the battle back, change `keyart(G)` to `keyart(G, characters=True)` in `art/make_art.py` and rerun it for `keyart`. |
| `art/beta.pxo` | `assets/beta.png` | A BETA ribbon, 72 × 28. Not shown on the page at the moment. Layers: `ribbon`, `text`. |
| `art/sign.pxo` | `assets/sign.png` | A SOON signboard, 72 × 64. Not shown on the page at the moment. Layers: `post`, `board`, `text`. |
| `art/ground.pxo` | `assets/ground.png` | A bridge strip, 480 × 56. Not shown on the page at the moment. |
| `art/icon-x.pxo`, `art/icon-discord.pxo`, `art/icon-globe.pxo` | `assets/ui/i-x.png`, `assets/ui/i-discord.png`, `assets/ui/i-globe.png` | The X, Discord and language (globe) buttons, 16 × 16, shown at 3× in the top-right corner of the first screen (2× on phones); X and Discord also appear at 2× in the footer. Layers: `tile`, `glyph`. |
| `art/flag-en.pxo`, `flag-pt`, `flag-es`, `flag-fil`, `flag-tr`, `flag-id` | `assets/ui/flag-<code>.png` | The language flags, 15 × 11 (layers `outline` and `flag`), shown at 2× next to each language in the list. |
| `art/flag-<code>-mini.pxo` | `assets/ui/flag-<code>-mini.png` | Small 10 × 7 versions of the same flags. The current language's one sits inside the globe button's bottom-right corner, at 2× (1× on phones); the globe is drawn small in the top-left corner to leave it room. English uses the US flag, Português the Brazilian flag (the translation is Brazilian Portuguese), Español the Spanish flag. |

After editing a `.pxo` in Pixelorama and saving it, export it again:

```powershell
& "$HOME\Apps\Pixelorama\Pixelorama.exe" --headless --quit -- "$PWD\art\logo.pxo" --export --frames 1 --output "$PWD\assets\logo.png"
```

```powershell
& "$HOME\Apps\Pixelorama\Pixelorama.exe" --headless --quit -- "$PWD\art\logo.pxo" --spritesheet --output "$PWD\assets\logo-anim.png"
```

```powershell
& "$HOME\Apps\Pixelorama\Pixelorama.exe" --headless --quit -- "$PWD\art\keyart.pxo" --spritesheet --output "$PWD\assets\keyart.png"
```

The favicon, ribbon, sign, ground and social icons export the same way as the logo: swap `logo` for `favicon`, `beta`, `sign`, `ground`, `icon-x`, `icon-discord`, `icon-globe` or a flag such as `flag-fil` in the first command, and the output path to match the table.

Keep both sheets as a single row. The page reads the key art as 8 frames of 480 × 270 and the logo as 24 frames of 136 × 46. Rerunning the script for `logo` rebuilds the favicon too.

`py -3 art/make_art.py <game>\sprites` rebuilds all the projects from the game's sprites; add names (`logo keyart sign ground beta social flags`) to rebuild only those. **This overwrites your edits** to those `.pxo` files.

## X and Discord links

Set them in one place, at the top of the `<script>` in `index.html`:

```js
const SOCIAL={x:'https://x.com/yourname',discord:'https://discord.gg/yourcode'};
```

The buttons in the corner of the first screen and in the footer pick them up and open in a new tab. A link left empty shows its button with a "Coming soon" tooltip and does nothing when clicked.

## Languages

The globe next to the Discord icon switches the page between English, Português, Español, Filipino, Türkçe and Bahasa Indonesia. The small flag inside the button shows the language in use.

- **English** is written in `index.html` itself: text marked with `data-t="key"` (or `data-ta` for screen-reader labels), plus the `EN` object at the top of the script for text the script builds (hero cards, foes, worlds).
- **The other languages** are `lang/pt.json`, `lang/es.json`, `lang/fil.json`, `lang/tr.json` and `lang/id.json`. Each maps the same keys to translated text, and is loaded only when picked. A missing key falls back to English.
- **Changing English text**: edit it in `index.html`, then update the same key in every `lang/*.json`.
- **Adding a language**: copy a JSON file to `lang/<code>.json`, translate the values, add `['<code>','<Native name>']` to `LANGS` in the script, and draw its flag: add the code to `flags()`, `flag_face()` and `MINI_FLAGS` in `art/make_art.py`, then run it with `flags`.
- **Names stay in English** in every language: heroes, their titles and super moves, foes and worlds.
- **Remembering the choice**: a visitor's pick is kept in their browser. On a first visit, the page uses the browser's language if it is one of the six, otherwise English.
- **Opening the page**: the JSON files load over a web server (see the top of this file). Opened straight from disk, the page stays in English.

The translations were written by Claude. Before publishing, have a native speaker check each one, above all the How to Play steps, the hero note and the footer, which state the beta's rules.

## Wiki

`wiki.html` is the PIXELORIA wiki, a page of its own (the home screen's **Wiki** link opens it in a new tab). Its banner shows the site's own animated logo (`assets/logo-anim.png`, the same sheet as the home screen), and a **Back to Home** button in its top left goes back to `index.html`. Enemies are called monsters throughout. It loads its other pictures from two folders next to it:

- `sprites/`: the game sprites it uses (heroes, enemies, backgrounds, auras, UI icons, the token art), copied from the game's `sprites/` folder with the same paths (plus `ui/s-left.png` for the Back to Home arrow). When a sprite changes in the game, copy it here again.
- `wiki/`: eight 960 × 540 screenshots of the game (`hud`, `stages`, `heroes`, `summon`, `shop`, `prem`, `pool`, `market`). The numbered pins on the battle screen in the wiki are placed for `wiki/hud.png`; if you take a new one, keep the same layout.

## The game

**Play for Free** on the home screen first asks for a wallet, then plays a short intro, then opens the game itself, `game/index.html`, in the same tab:

1. **Connect your wallet**: a window lists Phantom, Solflare and MetaMask, all real Solana wallets (`const WALLET_DEMO=false;` at the top of the `<script>` in `index.html`). A wallet installed in this browser shows **Connect**; on a phone without one, each shows **Open app**, which opens this page inside the wallet's own browser; otherwise **Install** links to the wallet's download page. Phantom and Solflare are found through `window.phantom` and `window.solflare`; MetaMask's Solana wallet announces itself through the Wallet Standard events, so the page listens for those. Set `WALLET_DEMO` to `true` for the demo instead: every button shows **Connect**, and choosing one "connects" a demo address, `7XF3..9CQA` (the game's own demo wallet), with no wallet app needed. Connecting only asks the wallet for its public address (`connect()`): nothing is signed or sent. The address is kept in this browser as `pixeloria.wallet`. `index.html#play` opens this window straight away.
2. **The intro**: `assets/play-intro.mp4`, 4 seconds, 1280 × 720, no sound. A magic circle draws itself, the Magic Fire lights, the logo slams in over "WALLET CONNECTED", and a portal opens onto the Sakura District, then it fades to the game's own background colour. It is a Pixelorama project, `trailer/pxo/play-intro.pxo`, made by `trailer/intro.py` (`py -3 intro.py pxo`, `export`, `video`). On a phone held upright it plays sideways, like the game.
3. **The game**: when the intro ends (or if the video cannot play) the page goes to `game/index.html`.

The `game/` folder is the game from `POKEMON-2026-12-11.zip` with only what it needs to run:

- `game/index.html`: the game, with four changes:
  - its tab title is **Pixeloria** (it was "Sora Shards — Demo");
  - it loads the pixelfx effects from `lib/pixelfx/src/` instead of `node_modules/pixelfx/src/`, because many hosts and `.gitignore` files leave out folders called `node_modules`;
  - it needs a wallet: with no `pixeloria.wallet` in this browser it goes back to `../index.html#play`, and its wallet button shows the connected address (short form) instead of the demo one;
  - on a phone it is always landscape: held upright, the game turns a quarter to the right and fills the screen sideways, so the player turns the phone; held sideways, it fills the screen as usual. A phone here is a touch screen under 600 px wide; tablets and computers are unchanged. The game box is also `position:fixed` now, so a phone no longer zooms the page out to fit the 960 px game.
- `game/sprites/`: the game's PNGs and GIFs, without the Pixelorama sources (`.pxo`), the old `_v1` sprites and the `-export`, `preview-` and `contact` sheets. The twelve monsters (ninja, guard, bomber, brute, skull, slime, frog, kappa, boss, tengu, tlord, shogun) are the redrawn ones from the game folder, which are newer than the zip.
- `game/lib/pixelfx/`: the pixelfx effects library (MIT, its `LICENSE` and `NOTICE.md` included), cut down to the 58 files the game loads: `core/` and the 29 effects in its `PFX_LIST`, with their category `_lib.js` helpers. If the game starts using another effect, copy that effect's file (and anything it imports) from pixelfx into the same place.

The game keeps its save in the browser, per site, so players on the website get their own save, apart from the one on `localhost:8080`. It needs to be served over http(s): opened straight from disk (`file://`) it plays without its effects and shows a warning. Any static host works, GitHub Pages included, or `py -3 -m http.server` in this folder for a local test. Keep the empty `.nojekyll` file: without it GitHub Pages skips files whose names start with `_`, such as the effects' `_lib.js`, and the game loses its effects. When the game changes, copy its `index.html` (with the same four changes: the `<title>`, the `lib/pixelfx` path, the wallet lines at the top of the script and after `walletLabel`, and the `fit()` function with its `position:fixed`) and its sprites here again.

## Art from the game

`assets/chars/*.png` (the 11-frame sprite sheets), `assets/bg-*.png` (the stage backgrounds, also used behind How to Play, the Hero Showcase and the Bestiary), `assets/shard.png` and `assets/ui/*` are copied from the game's `sprites/` folder. When you change a sprite in the game, copy its PNG here again. The page plays frames 1–3 as idle, 5–8 as walk and 9–11 as attack, the same as the game. `assets/shard-points.png` is the game's `token/02-shard-glow.png` (not shown on the page at the moment).

## Before publishing

The page states the beta's rules from `GAME_PLAN.md`: Solana testnet only, fees paid in SOL, minting optional and free of gas fees during the beta, heroes minted as in-game assets, mainnet only after an audit and legal review. If any of those change, update the hero note, the How to Play steps and the footer together.
