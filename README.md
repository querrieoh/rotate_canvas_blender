# Rotate Canvas

Rotate the view of the image in Blender's Image Editor while painting, like in a drawing program.
The image pixels are never rotated or copied. Only the display is rotated, and your strokes are
mapped back so they land under the cursor.

Developed and tested on Blender 5.3.1 (Linux).

## Install
1. Edit > Preferences > Get Extensions.
2. Open the arrow at the top right and choose **Install from Disk...**, then pick the zip.
3. Tick the extension. Restart Blender after installing or updating.

## Use
1. Open the **Texture Painting Tab*, open the *image editor viewport* create or open an image, and set the mode to **Paint**. (won't work without an image!)
2. Click the **Rotate Canvas** button in the header bar, pick the **Rotate Canvas** tool on the left toolbar, or press **N**, open the **Rotate** tab, and click **Rotated Canvas**.
3. Set the angle with the slider, drag with the Rotate Canvas tool, or use the -90 / -15 / +15 / +90 buttons. **Reset** returns to 0.
4. Toggle **Show UV Overlay** in the sidebar or tool settings to keep active mesh UV wireframes visible and rotating with the canvas.

Shortcuts (active while **Rotated Canvas** is on and mouse is over the image):
- `4` / `6` (or Numpad `4` / `6`): rotate by 15 degrees (Krita-style; in View mode while rotated, replaces the `4` zoom preset)
- `5` (or Numpad `5`): reset to 0 degrees (Krita-style)
- `Ctrl+Left` / `Ctrl+Right`: rotate by 15 degrees (legacy)
- `Ctrl+Up`: reset to 0 (legacy)
- Hold `R` and drag (or drag with the **Rotate Canvas** toolbar tool): rotates around the center. Hold `Shift` or `Ctrl` to snap to 15 degrees. `Esc` or right-click cancels.
- `S`: eyedropper,  <-- Currently Broken, might conflict with exis hotkey , use `Shift+X` 
- `Shift+drag`: smooth (blur) stroke while rotated
- `Ctrl+drag`: draw with alternate color (needs to be changed to 'erase')

At 0 degrees the extension steps aside and Blender paints normally.

## Works while rotated
UV layout wireframe overlay (active and selected mesh objects); Brush, Blur, Smear, Fill and Mask tools;
eyedropper (`S`); `Shift+drag` smooth; `Ctrl+drag` erase; pen pressure (size & strength) and interpolated
tilt; undo and redo; pan and zoom; brush size matches Blender's own strokes; non-square images; save and
reopen (rotation resets).

## Known limits
- Clone does not work while the view is rotated. Selecting it shows the view unrotated.
- Annotations (blue pen lines) are hidden while rotated. They return at 0 degrees. Nothing is deleted.
- Alt+click is ignored while rotated.
- Rotation is always around the image center, not around the cursor.
- The rotated view may look slightly rougher than Blender's own display. The painted pixels are not affected.
- Tested with a huion drawing tablet
- Paint samples are batched at 60 Hz to reduce operator overhead; this can add up to one frame of update latency.
- Not tested: , symmetry painting, very large images, other operating systems and Blender versions.

## Goals for the next version
Upgrade the UI and add snazzy images to the github.
