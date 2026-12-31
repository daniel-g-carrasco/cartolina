# Cartolina

A flat, postcard-like theme for [muOS](https://muos.dev) 2612 Supernova, in four colours: **Crema** (cream), **Scura** (dark),
**Grigia** (grey) and **Nera** (black).

[![Cartolina in motion: the main menu, the consoles, the games and the four colours](images/cartolina.gif)](images/cartolina.mp4?raw=true)

*Drawn from the theme's own artwork, not filmed on a console. [Download the full video](images/cartolina.mp4?raw=true): 2:59, no sound, 31 MB.
The gliding selection and the pictures of your saves come with an optional app: see [Smooth Selection](#smooth-selection). Box art and game
pictures belong to their publishers and are not part of the theme: see [Box art](#box-art).*

![The four colours: main menu and console list](images/colours.png)

- **93 consoles**, drawn one by one from frontal photos: each card shows the machine, its maker, the year and one fact.
- **Moving menu figures**: the magnifier, the medal, the stopwatch, the floppy, the book, the mixer, the reboot button and the TV
  each have their own little gesture. They come in a second, optional file: see [About the moving figures](#about-the-moving-figures).
- **A selection that glides**, if you want it: the frame uncovers the colours of the menu as it moves, the band slides along the lists and
  the cards roll from one console to the next. It is a small app in this repository: see [Smooth Selection](#smooth-selection).
- **Five screens**, each with its own layout: 640x480, 720x480, 720x720, 1024x768 and 1280x720.
- **Two cards**, the list and the picture, each with its own outline.
- **Your last saves**, with the same app: in History and Activity Tracker each game shows where you left it, when, and how long you have played.
- **Works out of the box**: no muOS setting to change. The cards answer to the folder names people really use (`GB`, `Game Boy`,
  `Nintendo Game Boy`…), 314 in all. With the app they also forgive underscores, dashes, numbers in front, other names and small typos.
- Boot, charging, shutdown and reboot screens in the same style, and a night-lake screensaver.

![History and Activity Tracker, with the app](images/saves.png)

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
- It is made for Cartolina **1.3**: if you have the 1.2, update both. Open the old app to turn it
  off, install the new one and turn it on again. It has not been tried with other themes, nor on consoles other than an RG34XX SP.
- When a list is **empty** it joins the two cards into one wide frame, because muOS writes its message across the middle of the screen. Without
  the app only Explore does it: elsewhere, for example in an empty Collection, the message crosses the edge of the list.
- In **History** muOS shows a picture of your last save, small and in a corner. With the app it fills the card, cropped at the edges, with the
  date of the save and your play time below. Prefer covers there? In **Configuration > Customisation** set **Save Screenshot** to **Disabled**.
- In **Activity Tracker** the list gets the play time of each game, and the card shows its last save, play time and launches. Games without a
  save keep their cover. **Screenshots** gets the same card, with date and size, and **Search** a card of its own.
- It works around a bug of the muOS 2612 menu that shows with every theme that has a moving frame or mascot: coming back to the main menu, muOS can
  delete an element of the new screen in place of the old frame, and once in a while the menu closes.
- In **Explore** and **Collection** it finds the console of folders muOS finds no picture for: `Game_Boy`, `01. Game Boy`, `Nintendo Game Boy roms`,
  `Gameboi`… When a name fits two consoles, or none, the generic card stays.

### Box art

The theme brings the consoles, not the games: covers belong to their publishers, and muOS shows the ones you put in
`MUOS/info/catalogue`, at their own size. The space beside the list, in pixels, is 286x366 on 640x480 and 720x480 screens, 320x578 on 720x720,
458x586 on 1024x768 and 429x548 on 1280x720: larger covers spill over the edges.

The game cards of the video, with outline, maker and year, are made on a PC from your own covers:

```sh
python3 source/schede_giochi.py covers/ games.tsv cards/ --di-serie
```

`covers/` holds `<system>/box/<game>.png`, with the system names of the muOS catalogue; `games.tsv` has the columns `sistema`, `nome`, `anno`,
`casa` (system, file name of the game, year, maker). For Cartolina Scura add `--variante "Catalogo Scuro"`, for Grigia `"Catalogo Grigio"`,
for Nera `"Catalogo Nero"`. The cards are 286x366, for the 480-line screens. Then copy what is in `cards/` to `MUOS/info/catalogue`.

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

The video is drawn by the same code. Without `--copertine` the games show their console and title instead of the box art:

```sh
python3 source/video_cartolina.py cartolina.mp4 --copertine path/to/libretro-thumbnails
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
