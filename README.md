# Cartolina

A flat, postcard-like theme for [muOS](https://muos.dev) 2612 Supernova, in four colours: **Crema** (cream), **Scura** (dark),
**Grigia** (grey) and **Nera** (black).

[![Cartolina in motion: menu, moving figures, console cards and the four colours](images/cartolina.gif)](images/cartolina.mp4?raw=true)

*Drawn from the theme's own artwork, not filmed on a console. [Download the full video](images/cartolina.mp4?raw=true): 1:52, no sound, 13 MB.*

![The four colours: main menu and console list](images/colours.png)

- **93 consoles**, drawn one by one from frontal photos: each card shows the machine, its maker, the year and one fact.
- **Moving menu figures**: the magnifier, the medal, the stopwatch, the floppy, the book, the mixer, the reboot button and the TV
  each have their own little gesture. They come in a second, optional file: see [About the moving figures](#about-the-moving-figures).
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

## Licence and credits

Theme and source by Daniel Grasso Carrasco, made with the help of Claude (Anthropic) and Codex (OpenAI). GPL-3.0-or-later, see
[LICENSE](LICENSE).

- Typeface: [Jost*](https://indestructibletype.com/Jost.html) by Owen Earl, SIL Open Font License 1.1.
- Console logos: vector outlines from the Linear theme for ES-DE (MIT) and from Wikimedia Commons.

Console names and logos are trademarks of their respective owners. This is a fan-made theme, with no affiliation with or
endorsement by them or by MustardOS.
