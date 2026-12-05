# CUBE_3Engine (V3)

Control app for the Nonstandard Sound LED cube, by Jack Plantz.

## What's here
- `CUBE_3Engine.html`: the whole app in one file. Open it in Chrome (or Edge) and it runs as a demo with a simulated cube. No install and no internet needed. Send this one to friends.
- `upload/`: the files that go on the cube's controller. Upload all of them at `http://<cube-ip>/edit`, then open `http://<cube-ip>/CUBE_3Engine.htm`.
- Firmware `CUBE_3Firmware`: attached to the GitHub release "CUBE_3Engine (V3)":
  - `CUBE_3Firmware_slim_OTA.bin`: over-the-air update on the cube's current flash layout (about 1.5 MB app slot).
  - `CUBE_3Firmware_16M_eth.bin`: the full build, for after a one-time USB re-layout to the 16 MB partitions.
  - `CUBE_3Firmware_16M_eth_full.bin`: everything switched on, 16 MB layout only.
  - `CUBE_3Firmware_16M_eth_USB_full.bin`: full USB image (flash at address 0x0). Moves the board to the 16 MB layout: 3 MB firmware slots, about 9.9 MB for files. Erases everything on the cube, so back up first.

## Browsers
- Chrome or Edge on a laptop: everything works, including the SMC-PAD (Web MIDI).
- Firefox: the app works; for the pad, Firefox asks to install a small site permission add-on first.
- Safari (Mac, iPad, iPhone): the app works, but no MIDI pad. Safari has no Web MIDI.

## Install on the cube
1. Back up presets and configuration (Config > Security & Updates).
2. Firmware: Config > Security & Updates > Manual OTA update, pick `CUBE_3Firmware_slim_OTA.bin`, update, wait for the reboot. Release name must read Dig-Octa-v4.
3. Upload everything in `upload/` at `http://<cube-ip>/edit`.
4. Open `http://<cube-ip>/CUBE_3Engine.htm`.

Earlier versions: `cube/archive/`.
