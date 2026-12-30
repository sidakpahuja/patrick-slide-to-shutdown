#!/bin/sh
set -eu
cd "$(dirname "$0")"
sudo apt-get install -y python3-gi python3-gi-cairo gir1.2-gtk-3.0
mkdir -p "$HOME/.local/bin" "$HOME/.local/share/applications"
install -m 755 slide.py "$HOME/.local/bin/patrick-slide-to-shutdown"
cat > "$HOME/.local/share/applications/patrick-slide-to-shutdown.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Patrick Slide to Shutdown
Exec="$HOME/.local/bin/patrick-slide-to-shutdown"
Icon=system-shutdown
Terminal=false
Categories=System;
EOF
echo "Installed. Test with: ~/.local/bin/patrick-slide-to-shutdown --dry-run"
echo "Set your shortcut in Cinnamon Keyboard > Shortcuts > Custom Shortcuts."
