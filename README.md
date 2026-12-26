# Tab3D: Blender on Android tablets (unofficial build)

The whole Blender desktop program as an Android app, with changes for touch, pens and Samsung tablets.
Not made, endorsed or supported by the Blender Foundation. Blender itself: https://www.blender.org

Two apps are built from the same scripts, and both can be installed side by side:

| App | Blender version |
|---|---|
| Tab3D | 5.4 alpha, the development version of 25 December 2026 |
| Tab3D LTS | 5.2.6, the long-term support version |

Blender's source is not copied into this repository. `scripts/fetch.sh` downloads it at the exact commit in
[versions.env](versions.env), and everything changed for Android is in [patches/](patches).

![An island with a lighthouse in Tab3D LTS](docs/images/tab3d-lts-layout.jpg)

*Tab3D LTS on a Galaxy Tab S11 Ultra. The scene is made by [one script](store/scene/island.py).*

![The trees of the island in geometry nodes](docs/images/tab3d-geometry-nodes.jpg)

*Tab3D on the same tablet: geometry nodes place the trees. All pictures are real screenshots.*

## What is in it

Modeling, sculpting, UV editing, texture painting, animation, geometry nodes, EEVEE and Cycles, the compositor, the video
editor, Python and its console, FBX, USD, Alembic, glTF and OBJ. Nothing was taken out to make it fit.

Added for tablets:

| | |
|---|---|
| S Pen | Tilt, and every point the pen reports, also those between two frames |
| Hand on the screen while drawing | Ignored while the pen is near |
| Trackpad and mouse wheel | Smooth scrolling and pinch |
| Size of buttons and text | Taken from the screen's real size at the first start |
| Ctrl, Shift and Alt without a keyboard | A small wheel on the screen, hidden while a keyboard is attached |
| 120 Hz screens | Asks for the fastest rate. A small scene turns at 62 to 71 frames a second on a Galaxy Tab S11 Ultra |
| Split screen and resizable windows | Tested on an emulator. Samsung DeX should work the same way but isn't tested yet |
| Files saved with several windows | Open in one window, since an Android app has only one |
| Your files | Opens and saves .blend files in your own folders, and opens them from a file manager |

Not in it yet: rendering on the graphics chip with Cycles (it renders on the processor), and in the 5.4 version the
Jolt physics engine, KTX textures and OpenTimelineIO.

## Install it

Download the APK from the Releases page on the tablet and tap it. It needs a 64-bit ARM tablet with Android 10 or later,
Vulkan graphics, and about 1 GB of free space.

## Build it

```bash
scripts/fetch.sh lts                 # or: edge. About 6 GB, mostly Blender's prebuilt libraries
scripts/build.sh lts configure
scripts/build.sh lts build
scripts/build.sh lts app             # APK, and the bundle for Google Play
```

`build.sh` says at its top which tools it needs. [How it works](docs/how-it-works.md) explains the parts with their code.

## Credits and license

The Android port is mostly the work of others: Jonas Holzman and the Blender developers (Blender's own `android` branch),
[simfeo](https://github.com/simfeo/blender), and brainzman's android-demo. This repository puts it onto the current and
the long-term version, and adds the app shell, tablet and pen changes. By Harrison Stewart.

GPL-3.0-or-later, like Blender. "Blender" is a trademark of the Blender Foundation.
