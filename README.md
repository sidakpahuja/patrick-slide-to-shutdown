# Patrick Slide to Shutdown

Windows-inspired GTK 3 shutdown overlay for Linux Mint Cinnamon.

## Installation

```sh
git clone https://github.com/sidakpahuja/patrick-slide-to-shutdown.git
cd patrick-slide-to-shutdown
sh install.sh
~/.local/bin/patrick-slide-to-shutdown --dry-run
```

Drag down to confirm shutdown, drag up or press Escape to cancel. Dry-run never powers off. Normal mode calls `systemctl poweroff` after confirmation. Save your work first.

## Desktop shortcut

```sh
cp ~/.local/share/applications/patrick-slide-to-shutdown.desktop "$(xdg-user-dir DESKTOP)/"
chmod +x "$(xdg-user-dir DESKTOP)/patrick-slide-to-shutdown.desktop"
```

## Keyboard shortcut

In Cinnamon Keyboard settings, add a custom shortcut pointing to the absolute path of `~/.local/bin/patrick-slide-to-shutdown`. Suggested binding: Super+Shift+S.

## Options

- `--dry-run`: safe testing.
- `--threshold 0.75`: change confirmation threshold (0.3–0.95).

## Uninstall

Run `sh uninstall.sh` and manually remove any desktop copy or custom keyboard shortcut.

## Status

Initial implementation targeting Cinnamon. Desktop behavior and shutdown authorization still require testing. No background daemon or telemetry.
