pkgname=valty-ai
pkgver=${VER:-1.0}
pkgrel=1
pkgdesc="Asistente de VALT OS"
arch=('any')
depends=('python' 'python-gobject' 'python-cairo' 'gtk3' 'ollama' 'polkit' 'librsvg')
options=('!debug')
install=valty-ai.install
backup=('etc/valty-ai.conf')

package() {
  cd "$startdir"
  install -Dm755 src/valty-ai.py "$pkgdir/usr/bin/valty-ai"
  install -Dm755 src/valty-update "$pkgdir/usr/bin/valty-update"
  install -Dm755 src/valty-assistant.py "$pkgdir/usr/lib/valty-ai/valty-assistant.py"
  echo "$pkgver" > "$pkgdir/usr/lib/valty-ai/VERSION"
  install -Dm644 assets/valty-ai.svg "$pkgdir/usr/share/icons/hicolor/scalable/apps/valty-ai.svg"
  install -Dm644 assets/valty-ai.desktop "$pkgdir/usr/share/applications/valty-ai.desktop"
  install -Dm644 assets/valty-ai.conf "$pkgdir/etc/valty-ai.conf"
  install -Dm755 src/valty-setup "$pkgdir/usr/bin/valty-setup"
  install -Dm644 assets/valty-setup.desktop "$pkgdir/etc/xdg/autostart/valty-setup.desktop"
  local ext=valty-dock-button@valtos.local
  install -Dm644 -t "$pkgdir/usr/share/gnome-shell/extensions/$ext" gnome-ext/$ext/*
}
