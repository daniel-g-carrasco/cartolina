# Cartolina

A flat, postcard-like theme for [muOS](https://muos.dev) 2612 Supernova, in four colours: **Crema** (cream), **Scura** (dark),
**Grigia** (grey) and **Nera** (black).

[![Cartolina in motion: menu, moving figures, console cards and the four colours](images/cartolina.gif)](images/cartolina.mp4?raw=true)

*Drawn from the theme's own artwork, not filmed on a console. [Download the full video](images/cartolina.mp4?raw=true): 2:04, no sound, 17 MB.
The gliding selection comes with an optional app: see [Smooth Selection](#smooth-selection).*

![The four colours: main menu and console list](images/colours.png)

- **93 consoles**, drawn one by one from frontal photos: each card shows the machine, its maker, the year and one fact.
- **Moving menu figures**: the magnifier, the medal, the stopwatch, the floppy, the book, the mixer, the reboot button and the TV
  each have their own little gesture. They come in a second, optional file: see [About the moving figures](#about-the-moving-figures).
- **A selection that glides**, if you want it: the frame uncovers the colours of the menu as it moves, the band slides along the lists and
  the cards roll from one console to the next. It is a small app in this repository: see [Smooth Selection](#smooth-selection).
- **Five screens**, each with its own layout: 640x480, 720x480, 720x720, 1024x768 and 1280x720.
- **Works out of the box**: no muOS setting to change. The cards answer to the folder names people really use (`GB`, `Game Boy`,
  `Nintendo Game Boy`…), 220 in all.
- Boot, charging, shutdown and reboot screens in the same style, and a night-lake screensaver.

![The five screens](images/screens.png)

![All the consoles](images/consoles.png)

## Install

1. From the [releases](../../releases) download the `.muxthm` of the colour you like and, if you want the figures to move, the
   `-Animated.muxzip` of the **same colour**.
2. Copy both to the `ARCHIVE` folder of your SD card.
3. On the console open **Applications > Archive Manager** and install them.
4. Choose the theme in **Configuration > Customisation > Theme Picker**.

The screensaver is optional: set **Configuration > Power > Screensaver Type** to **Video Wallpaper**.

### About the moving figures

muOS looks for the video of each menu item outside the themes, in `MUOS/theme/override/<screen>/muxlaunch`, and plays it with
**any** theme. So:

- **Changing colour?** Install the `-Animated.muxzip` of the new colour: it replaces the old one.
- **Moving to another theme?** Delete the `muxlaunch` folder of your screen from there, or the figures will show up in its menu too.
- **They look cut or shifted?** The videos follow the screen, not the theme: they line up when the theme runs at the size of your
  screen, as muOS does by itself. If you forced another size in **Configuration > Customisation > Theme Resolution**, use the still figures:
  delete the same folder. Not tested on a TV yet.
- **They do not move?** In **Configuration > Customisation**, under **Background**, set **Video Wallpaper** to **Animated**, which is
  how muOS comes. Without the videos the figures simply stay still.

### Smooth Selection

On its own muOS moves the selection in one jump. This optional app makes it glide in the main menu, in the lists and in the cards, as
in the video.

1. Download `Smooth-Selection.muxapp` from the [releases](../../releases), copy it to `ARCHIVE` and install it from the Archive Manager.
2. Open **Applications > Smooth Selection**: it turns on and the menu restarts. The first time muOS shows its notice about third
   party applications.
3. Open it again to turn it off: it removes what it added and puts your settings back.

What it does to your console:

- It loads a small library into the menu, and only there. No file of muOS is changed: it adds `/opt/scorrimento` and one start script,
  `frontend.sh`, in the folder muOS keeps for your device.
- It is made for the menu of **muOS 2612 Supernova**, and checks it. On any other version it says so and changes nothing; after a muOS
  update it steps aside and the menu goes back to normal.
- It sets **Selection Intensity** and **Box Art Transition** to Disabled, because they would cover the movement.
- It needs Cartolina **1.2**. It has not been tried with other themes, nor on consoles other than an RG34XX SP.

## Good to know

- Tested on an Anbernic RG34XX SP (720x480). The other four layouts were checked on the same console, scaled to its screen. If
  something looks wrong on yours, please open an issue with a screenshot.
- Computers (Amiga, C64, MSX…), fantasy consoles (PICO-8, TIC-80…) and Ports have no drawing yet: they show a generic card.
- The typeface covers Latin and Cyrillic. Other alphabets fall back to the fonts of muOS.

## Build it yourself

The drawings are code: everything is in `source/` (comments are in Italian). You need Python 3 with Pillow, pycairo, PyGObject,
Pango and librsvg, `ffmpeg`, and the `MustardOS` theme folder of muOS 2612, for its `theme.json` files.

```sh
python3 source/cartolina.py path/to/opt/muos/share/theme/MustardOS build/ --tema "Cartolina Crema"
```

The app is in `source/scorrimento/`: `compila.sh` builds the library in a Podman container, `applicazione.py` packs it, and
`prova_figura.sh` runs its tests on a PC.

```sh
source/scorrimento/compila.sh && python3 source/scorrimento/applicazione.py build/
```

## Licence and credits

Theme, app and source by Daniel Grasso Carrasco, made with the help of Claude (Anthropic) and Codex (OpenAI). GPL-3.0-or-later, see
[LICENSE](LICENSE).

- Typeface: [Jost*](https://indestructibletype.com/Jost.html) by Owen Earl, SIL Open Font License 1.1.
- Console logos: vector outlines from the Linear theme for ES-DE (MIT) and from Wikimedia Commons.

Console names and logos are trademarks of their respective owners. This is a fan-made theme, with no affiliation with or
endorsement by them or by MustardOS.
