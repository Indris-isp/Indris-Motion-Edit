#!/usr/bin/env bash
# Downloads the SFX this mix uses from the client's library (Drive folder 1ogoXwqB9I2h5VPQdyBIO9XPVuKtQFC1J) into audio/src/sfx/.
set -euo pipefail; D="$(dirname "$0")/src/sfx"; mkdir -p "$D"
while read -r n id; do [ -s "$D/$n.wav" ] || curl -sSL -o "$D/$n.wav" "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t"; done <<'LIST'
3005_light-pop 100K9zhC4hBiEvHBcIpWtXAQky29A-nrD
2354_message-pop 1nQmRgH52XG_V_BO0V5tKIu6tb4Hddq5H
1461_short-wind-swoosh 10bXdjFNzMHGmQAizxdkIBqhjwX7Gr6Xj
1462_quick-swoosh 1gXDW1-GTBn5BW4vxCZ4-90mqePszbL16
2299_short-bass-hit 1hbp0_VxxD23HX_mTfagcg4Pf6WQ3WgNP
2364_hard-pop-click 1aEq8Tf2pXzxoxEBJDXo1a67yN0QbKif5
3060_sparkle-hybrid 1glj8dP_92rITeQnWF37pa78SZHG2d3vE
3144_undertone-bass 1568PTBjqyzypw_7xo0fuPEWJtqyQX_3J
1109_select-click 1JiYSzfjLNHPQjFIAc97rKU3S6o2QblqI
1464_swoosh-accent 1SJRlSWDWt-Glorsi5LIe4awBLXzZXgm2
2605_air-woosh 1dNMeJq2qBMxwOXl4QSfYng7MqSonZ6a9
1120_box-check 1i865db14kbUYiAAbIWQGuodE2biqOrS_
2633_sweeping-sparkle 1xORaF8n6rR_ffCf0uKrkXT64Bdlo03am
2896_movie-intro-impact 1j22RpNRyepc_a7tljMHzspe8ySJfyQjz
2301_bass-switch 1_UrO8uXLqzMJkbxYteNCSAtYZwKcd_cm
1390_hard-typing 1M2ZPfEpDJCKOQI9N-PIHKhW8nvmlPPcW
563_drum-deep-impact 19VAYS8ji1qe05V0wsh7BnYKCCtUPpyIB
3066_arcade-glitch 12zpQ93zyihlV3Anlbp4hBVdVj7i9WIsw
LIST
