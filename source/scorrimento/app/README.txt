Smooth Selection for muOS 2612 Supernova, by Daniel Grasso Carrasco, 2026. GPL-3.0-or-later, see LICENSE.txt.

The highlight glides from one row to the next, the frame of the main menu uncovers the colours as it moves, and the picture on the
right slides in, moving only the parts that change. When a list is empty the two cards of the theme become one wide frame, so the message
of muOS has room. In History, Activity Tracker and Screenshots the picture fills the card, with two facts below.
Folders whose name muOS has no picture for (Game_Boy, 01. Game Boy, Gameboi) get the card of their console.

Made for Cartolina 1.3. With other themes lists and pictures should glide too,
but nobody has tried yet; the frame of the main menu, the cards with a picture and the folder names need the theme's image/scorrimento folder.

What it does to your console:
- it adds /opt/scorrimento and one script, frontend.sh, in the folder muOS keeps for your device. No file of muOS is changed;
- it sets two options of Configuration > Customisation to Disabled, because they would cover the movement: Selection Intensity and
  Box Art Transition. Turning the app off puts back the values you had;
- it loads a small library (scorrimento.so) into the menu program only, and only if that program is the one it was made for. After a
  muOS update it switches itself off and the menu goes back to normal;
- if the menu ever closes badly with the library loaded, from the next start it is left out.

Open the app again to remove everything. Tested on an Anbernic RG34XX SP. Source: github.com/daniel-g-carrasco/cartolina
