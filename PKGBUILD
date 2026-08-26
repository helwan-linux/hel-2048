# Maintainer: Saeed Badreldin <saeed@helwanlinux.org>

pkgname=hel-2048
pkgver=1.0.0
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

    # Launcher
    install -d "$pkgdir/usr/bin"

    cat > "$pkgdir/usr/bin/hel-2048" <<'EOF'
#!/bin/sh
exec /usr/bin/python3 /usr/share/hel-2048/2048.py "$@"
EOF

    chmod 755 "$pkgdir/usr/bin/hel-2048"

    # Application icon
    install -Dm644 "icon.png" \
        "$pkgdir/usr/share/pixmaps/hel-2048.png"

    # Desktop entry
    install -Dm644 "hel-2048.desktop" \
        "$pkgdir/usr/share/applications/hel-2048.desktop"

    # Proprietary license
    install -Dm644 "LICENSE" \
        "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
}
