# Maintainer: Saeed Badreldin <helwanlinux@gmail.com>

pkgname=hel-2048
pkgver=2.0.0
pkgrel=1
pkgdesc="Helwan 2048 Special Edition - A proprietary 2048 game for Helwan Linux"
arch=('x86_64')
url="https://github.com/helwan-linux/hel-2048"
license=('custom')
depends=('python' 'python-pygame')

source=("git+https://github.com/helwan-linux/hel-2048.git")
sha256sums=('SKIP')

package() {
    cd "$srcdir/hel-2048"

    # Main game
    install -Dm755 "2048.py" \
        "$pkgdir/usr/share/hel-2048/2048.py"

    # Tile system
    install -Dm644 "helwan_tiles.py" \
        "$pkgdir/usr/share/hel-2048/helwan_tiles.py"

    # Game icon used by Pygame
    install -Dm644 "icon.png" \
        "$pkgdir/usr/share/hel-2048/icon.png"

    # Launcher
    install -Dm755 /dev/stdin \
        "$pkgdir/usr/bin/hel-2048" <<'EOF'
#!/bin/sh
exec /usr/bin/python3 /usr/share/hel-2048/2048.py "$@"
EOF

    # Application icon
    install -Dm644 "icon.png" \
        "$pkgdir/usr/share/icons/hicolor/48x48/apps/hel-2048.png"

    # Desktop entry
    install -Dm644 "hel-2048.desktop" \
        "$pkgdir/usr/share/applications/hel-2048.desktop"

    # Proprietary license
    install -Dm644 "LICENSE" \
        "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
}
