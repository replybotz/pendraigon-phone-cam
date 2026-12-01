# PendrAIgon Phone Cam — Basic Controller

| Control | Behavior |
|---|---|
| Android phone | Pick a USB phone, or Automatic when only one is authorized. |
| Camera | Pick an Android-exposed camera ID, labeled front/back/external. |
| Resolution / FPS | Values declared by the selected camera; actual support can vary. |
| Starting zoom | Saved initial zoom. Uses the reported range; unknown range defaults to 1×. |
| Zoom − / Zoom + | **Live:** click or hold; no stream restart or focus change. |
| Torch | **Live:** requests LED on/off if the selected camera supports it. |
| Bitrate | H.264 Mbps; default 8. Higher is not automatically better. |
| Rotation / Mirror | Capture transform; affects video sent to Meet/OBS. |
| Preview | Separate scrcpy preview. Closing it stops capture. |
| Virtual webcam | Discovered v4l2loopback device; physical camera devices excluded. |
| Start | Waits for selected phone, discovers modes, starts the stream. |
| Stop | Stops stream and reconnect attempts. |
| Apply & Restart | Applies all capture settings; briefly interrupts the webcam. |
| Refresh | Rechecks USB phones and available virtual webcams when idle. |
| Set up webcam (admin) | Uses the OS authorization prompt to run the bundled driver helper. No package installation. |
| Setup help | Driver, permissions, authorization and dependency guidance. |
| Copy diagnostics | Copies logs with recognized phone serials/home paths redacted. |

Only Zoom buttons and Torch change live. Starting zoom does not follow live zoom. Reconnection returns to saved starting zoom. Other capture changes require Apply & Restart.

In Meet/OBS, select the virtual webcam for video and your microphone separately. There are no color, exposure, brightness or focus controls in this release.

Optional shortcuts when the scrcpy preview is focused: Left Alt + Up/Down zoom; Alt+T torch on; Alt+Shift+T torch off; Alt+Q stop. Preview rotate/flip/pause shortcuts affect only the local preview; use the GUI's Rotation/Mirror to change the outgoing image.

For a clean baseline choose 1080p/30 if declared, H.264, 8 Mbps, zoom 1×, torch off, no added webcam buffer. If capture fails, check diagnostics and choose a smaller declared mode. This app never silently changes quality during a recording.
