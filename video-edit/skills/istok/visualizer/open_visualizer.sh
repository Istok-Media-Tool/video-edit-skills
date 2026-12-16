#!/bin/bash
# Open an edit visualizer folder full screen (separate Chrome window in kiosk mode).
# Close it with Cmd+Q while it is in front - this closes only this window, not the main Chrome.
DIR="$(cd "${1:-.}" && pwd)"
open -na "Google Chrome" --args --user-data-dir="$HOME/.cache/claude-edit-visualizer" --kiosk \
  --autoplay-policy=no-user-gesture-required --allow-file-access-from-files \
  --no-first-run --no-default-browser-check "file://$DIR/index.html?auto${2:+&d=$2}"
