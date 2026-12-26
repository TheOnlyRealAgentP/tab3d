# How it works

Blender is a C++ and Python desktop program. This repository doesn't fork it: it takes Blender's source at one commit,
puts the Android port and the tablet changes on it, and packs the result as an app.

```
 blender.org source ──► patches/ ──► scripts/build.sh ──► libblender.so and its libraries ──► the app
 Blender's prebuilt Android libraries ─────────┘                 Python, add-ons, fonts ──► runtime.zip
```

| Patch | From | What |
|---|---|---|
| `0001-android-port` | Blender's `android` branch, brainzman, simfeo | Builds and runs Blender on Android: windows and touch through SDL, Vulkan on mobile chips |
| The others | This repository | Own name and icons, app shell, tablet layout, pen, trackpad, packages |

## 1. Starting up

Python can't read its files from inside an app package. `SetupActivity` unpacks them once, in the background and
with a progress bar. A stamp says for which installation, so an update unpacks again and an interrupted one starts over:

```java
// release/android/app/src/main/java/org/blender/blender/SetupActivity.java
return extractDir(activity).isDirectory() && stampFile.isFile() && stamp(activity).equals(
```

After that it asks once for access to files and starts `BlenderActivity`, which loads Blender.

## 2. One package for everyone, another for Google Play

Google takes at most 200 MB in the app itself, and Blender's libraries and data are more than that. So the bundle for
Google Play has the data beside the app, in a pack that is always installed with it. The APK holds everything:

```groovy
// release/android/app/build.gradle
if (project.findProperty('tabBundle') == 'true') {
    assetPacks = [':runtime']
} else {
    sourceSets.main.assets.srcDir '../runtime/src/main/assets'
}
```

The app reads `runtime.zip` in the same way from both.

## 3. The pen

SDL, the library between Blender and Android, doesn't report how far a pen is tilted on Android. The Java side reads it
from Android and hands it to Blender, which wants left-right and up-down instead of an angle and a direction:

```java
// release/android/app/src/main/java/org/blender/blender/BlenderSurface.java
nativePenTilt((float) Math.toDegrees(Math.atan2(Math.sin(-orientation) * r, z)),
              (float) Math.toDegrees(Math.atan2(Math.cos(-orientation) * r, z)));
```

A hand rests on the screen while drawing. Fingers that land while the pen is down, or just after, are ignored:

```cpp
// intern/ghost/intern/GHOST_SystemSDL.cc
constexpr uint64_t palm_timeout_ms = 150;
if (pen_is_down_ || (pen_up_time_ms_ && event_ms < pen_up_time_ms_ + palm_timeout_ms)) {
```

A palm that landed *before* the pen is let go of at that moment, so it doesn't keep turning the view.

## 4. The screen

Tablets offer several refresh rates and give programs the slow one unless they ask. This asks for the fastest at the
same resolution, 120 Hz on a Galaxy Tab S11 Ultra:

```java
// release/android/app/src/main/java/org/blender/blender/BlenderActivity.java
&& mode.getRefreshRate() > best.getRefreshRate())
```

It asks again when the window moves to another screen.

## 5. Scenes in USD files

On Android the same C++ type in two libraries counts as two different types unless both share one record of it. USD
took values from Blender for unknown types and dropped them, so files were written without them. The patch
exports those records from Blender, and the libraries use the same ones.

## 6. Mali graphics chips

Shaders can cut away what lies outside a box, but Mali chips don't offer that, so Blender imitates it. A shader that never
sets the distance left it at a random value, and whole pieces of the model were missing. Now it starts at "keep":

```cpp
// source/blender/gpu/vulkan/vk_shader.cc
pre_main += "  for (int i = 0; i < 6; i++) { vk_ClipDistance[i] = 1.0; }\n";
```

In 5.2 the light of the world often came out pink, green or blue on the same chip. It stopped with the pool that lets
textures share memory switched off, so it is off on Android:

```cpp
// source/blender/gpu/vulkan/vk_backend.cc (LTS)
GCaps.texture_pool_workaround = true;
```

Shadows are drawn in small tiles, and a table says which tile goes where. 5.2 left old entries in it, so one light level
wrote into the tiles of another and whole areas lost their sun: 17 of 18 pictures of the island were wrong. The
development version already empties the table first, and the LTS now does too:

```cpp
// source/blender/draw/engines/eevee/eevee_shadow.cc (LTS)
GPU_storagebuf_clear(render_map_buf_, 0xFFFFFFFFu);
```

## 7. Tests

`tests/torture.sh` puts an installed app through what tablets do to it: turning, split screen, text sizes, other
languages, low memory, screen off, and thousands of random touches. It reports every crash and freeze.
