# Maintainer: Saeed Badreldin <saeed@helwanlinux.org>

pkgname=hel-2048
pkgver=1.0.0
pkgrel=1
pkgdesc="Ultimate 2048 game for Helwan Linux"
arch=('x86_64')
url="https://github.com/helwan-linux/hel-2048"
license=('MIT')
depends=('python' 'python-pygame')

source=("git+https://github.com/helwan-linux/hel-2048.git")
sha256sums=('SKIP')

package() {
    cd "hel-2048"
    
    # إنشاء المجلدات وتوزيع الملفات باحترافية
    install -Dm755 "2048.py" "$pkgdir/usr/share/hel-2048/2048.py"
    
    # ربط أمر التشغيل السريع في bin
    install -d "$pkgdir/usr/bin"
    echo -e '#!/bin/bash\npython3 /usr/share/hel-2048/2048.py' > "$pkgdir/usr/bin/hel-2048"
    chmod +x "$pkgdir/usr/bin/hel-2048"

    # الأيقونة وملف الـ Desktop
    install -Dm644 "icon.png" "$pkgdir/usr/share/pixmaps/hel-2048.png"
    install -Dm644 "hel-2048.desktop" "$pkgdir/usr/share/applications/hel-2048.desktop"
}
