#!/usr/bin/env bash
# ==============================================================================
# GearCraft 3D - Automated Debian/Ubuntu (.deb) Package Builder
# ==============================================================================
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

PKG_NAME="gearcraft-3d"
PKG_VERSION="5.4.0"
PKG_ARCH="amd64"
DEB_DIR_NAME="${PKG_NAME}_${PKG_VERSION}_${PKG_ARCH}"
BUILD_ROOT="$SCRIPT_DIR/build_deb/$DEB_DIR_NAME"
OUTPUT_DEB="$SCRIPT_DIR/${DEB_DIR_NAME}.deb"

echo "=========================================================="
echo " Building Debian Package: ${DEB_DIR_NAME}.deb"
echo "=========================================================="

# 1. Ensure compiled standalone binary exists
if [ ! -f "dist/gearcraft/gearcraft" ]; then
    echo "[*] Compiled binary not found in dist/gearcraft. Running PyInstaller..."
    if command -v pyinstaller >/dev/null 2>&1; then
        PYINSTALLER_BIN="pyinstaller"
    elif [ -f "$SCRIPT_DIR/../gear_env314/bin/pyinstaller" ]; then
        PYINSTALLER_BIN="$SCRIPT_DIR/../gear_env314/bin/pyinstaller"
    elif [ -f "$SCRIPT_DIR/../gear_env/bin/pyinstaller" ]; then
        PYINSTALLER_BIN="$SCRIPT_DIR/../gear_env/bin/pyinstaller"
    elif [ -f "$SCRIPT_DIR/venv/bin/pyinstaller" ]; then
        PYINSTALLER_BIN="$SCRIPT_DIR/venv/bin/pyinstaller"
    elif [ -f "$HOME/.local/bin/pyinstaller" ]; then
        PYINSTALLER_BIN="$HOME/.local/bin/pyinstaller"
    else
        PYINSTALLER_BIN="pyinstaller"
    fi
    "$PYINSTALLER_BIN" --noconfirm gearcraft.spec
fi

# 2. Clean up previous packaging directory
echo "[*] Preparing package filesystem in $BUILD_ROOT ..."
rm -rf "$SCRIPT_DIR/build_deb"
mkdir -p "$BUILD_ROOT/DEBIAN"
mkdir -p "$BUILD_ROOT/opt/gearcraft"
mkdir -p "$BUILD_ROOT/usr/bin"
mkdir -p "$BUILD_ROOT/usr/share/applications"
mkdir -p "$BUILD_ROOT/usr/share/icons/hicolor/256x256/apps"
mkdir -p "$BUILD_ROOT/usr/share/doc/$PKG_NAME"

# 3. Copy application files into /opt/gearcraft/
echo "[*] Copying application bundle to /opt/gearcraft/ ..."
cp -a dist/gearcraft/* "$BUILD_ROOT/opt/gearcraft/"

# 4. Create launcher symlink in /usr/bin/gearcraft
echo "[*] Creating command launcher in /usr/bin/ ..."
cat << 'EOF' > "$BUILD_ROOT/usr/bin/gearcraft"
#!/bin/sh
exec /opt/gearcraft/gearcraft "$@"
EOF
chmod 755 "$BUILD_ROOT/usr/bin/gearcraft"

# 5. Create desktop menu entry
echo "[*] Creating Desktop integration entry..."
cat << EOF > "$BUILD_ROOT/usr/share/applications/gearcraft-3d.desktop"
[Desktop Entry]
Version=1.0
Name=GearCraft 3D
GenericName=Parametric Gear CAD Generator
Comment=Precision Parametric Gear Generator & Native STEP/STL Exporter
Exec=/usr/bin/gearcraft
Icon=gearcraft-3d
Terminal=false
Type=Application
Categories=Engineering;Development;Graphics;Science;3DGraphics;
Keywords=cad;gear;step;stl;involute;helical;planetary;3d;
StartupNotify=true
EOF
chmod 644 "$BUILD_ROOT/usr/share/applications/gearcraft-3d.desktop"

# 6. Copy application icon
if [ -f "GearCraft3D.png" ]; then
    cp "GearCraft3D.png" "$BUILD_ROOT/usr/share/icons/hicolor/256x256/apps/gearcraft-3d.png"
    chmod 644 "$BUILD_ROOT/usr/share/icons/hicolor/256x256/apps/gearcraft-3d.png"
fi

# 7. Copy documentation and license
cp README.md "$BUILD_ROOT/usr/share/doc/$PKG_NAME/"
cp LICENSE "$BUILD_ROOT/usr/share/doc/$PKG_NAME/copyright"

# 8. Create DEBIAN/control file
INSTALLED_SIZE=$(du -sk "$BUILD_ROOT" | awk '{print $1}')
cat << EOF > "$BUILD_ROOT/DEBIAN/control"
Package: $PKG_NAME
Version: $PKG_VERSION
Section: science
Priority: optional
Architecture: $PKG_ARCH
Maintainer: OpenMechLab <https://github.com/OpenMechLab/GearCraft-3D>
Installed-Size: $INSTALLED_SIZE
Depends: libc6 (>= 2.31), libgl1, libx11-6
Description: Precision parametric gear CAD generator & native STEP/STL exporter
 GearCraft 3D is a standalone engineering CAD application for generating
 precision gear geometries with native STEP (.step / .stp) and STL output.
 Powered by OpenCASCADE and build123d, GearCraft generates watertight
 B-Rep solids in seconds without requiring FreeCAD or commercial CAD installations.
EOF

# 9. Create DEBIAN/postinst and postrm maintainer scripts
cat << 'EOF' > "$BUILD_ROOT/DEBIAN/postinst"
#!/bin/sh
set -e
if [ -x /usr/bin/update-desktop-database ]; then
    /usr/bin/update-desktop-database -q /usr/share/applications 2>/dev/null || true
fi
if [ -x /usr/bin/gtk-update-icon-cache ]; then
    /usr/bin/gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor 2>/dev/null || true
fi
exit 0
EOF
chmod 755 "$BUILD_ROOT/DEBIAN/postinst"

cat << 'EOF' > "$BUILD_ROOT/DEBIAN/postrm"
#!/bin/sh
set -e
if [ -x /usr/bin/update-desktop-database ]; then
    /usr/bin/update-desktop-database -q /usr/share/applications 2>/dev/null || true
fi
if [ -x /usr/bin/gtk-update-icon-cache ]; then
    /usr/bin/gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor 2>/dev/null || true
fi
exit 0
EOF
chmod 755 "$BUILD_ROOT/DEBIAN/postrm"

# Fix permissions
chmod 755 "$BUILD_ROOT"
chmod 755 "$BUILD_ROOT/DEBIAN"
chmod 755 "$BUILD_ROOT/DEBIAN/control"
chmod 755 "$BUILD_ROOT/DEBIAN/postinst"
chmod 755 "$BUILD_ROOT/DEBIAN/postrm"
find "$BUILD_ROOT/opt" -type d -exec chmod 755 {} +
find "$BUILD_ROOT/usr" -type d -exec chmod 755 {} +
chmod 755 "$BUILD_ROOT/opt/gearcraft/gearcraft"

# 10. Build the .deb package
echo "[*] Compiling ${DEB_DIR_NAME}.deb with dpkg-deb..."
dpkg-deb --build -Zxz "$BUILD_ROOT" "$OUTPUT_DEB"

echo "=========================================================="
echo " SUCCESS! Debian package generated:"
echo " $OUTPUT_DEB"
echo "=========================================================="
ls -lh "$OUTPUT_DEB"
