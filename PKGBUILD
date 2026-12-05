pkgname=catyos-focus
pkgver=0.1.0
pkgrel=1
pkgdesc="A lightweight floating Pomodoro timer for CatyOS Linux"
arch=('any')
url="https://github.com/CatyOS/catyos-focus"
license=('MIT')
depends=('python' 'pyside6')
source=("$pkgname-$pkgver.tar.gz::https://github.com/CatyOS/catyos-focus/archive/refs/tags/v$pkgver.tar.gz")
sha256sums=('SKIP')

package() {
    local app_dir="$pkgdir/usr/lib/catyos-focus"

    install -d "$app_dir" "$pkgdir/usr/bin" \
        "$pkgdir/usr/share/applications" \
        "$pkgdir/usr/share/licenses/$pkgname" \
        "$pkgdir/usr/share/doc/$pkgname"
    cp -r "$srcdir/catyos-focus-$pkgver/src" "$app_dir/"
    install -Dm644 "$srcdir/catyos-focus-$pkgver/packaging/catyos-focus.desktop" \
        "$pkgdir/usr/share/applications/catyos-focus.desktop"
    install -Dm644 "$srcdir/catyos-focus-$pkgver/LICENSE" \
        "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
    install -Dm644 "$srcdir/catyos-focus-$pkgver/README.md" \
        "$pkgdir/usr/share/doc/$pkgname/README.md"

    cat > "$pkgdir/usr/bin/catyos-focus" <<'EOF'
#!/bin/sh
PYTHONPATH=/usr/lib/catyos-focus exec /usr/bin/python -m src.main "$@"
EOF
    chmod 755 "$pkgdir/usr/bin/catyos-focus"
}