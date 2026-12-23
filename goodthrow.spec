# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for GoodThrow.

Builds a windowed app on the current OS:
  Windows -> dist/GoodThrow.exe
  macOS   -> dist/GoodThrow.app
  Linux   -> dist/GoodThrow
"""

import sys
from pathlib import Path

ROOT = Path(SPECPATH)
IS_WIN = sys.platform.startswith("win")
IS_MAC = sys.platform == "darwin"

a = Analysis(
    [str(ROOT / "goodthrow.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

if IS_MAC:
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name="GoodThrow",
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,
        console=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=str(ROOT / "assets" / "goodthrow.icns"),
    )
    coll = COLLECT(
        exe,
        a.binaries,
        a.datas,
        strip=False,
        upx=False,
        upx_exclude=[],
        name="GoodThrow",
    )
    app = BUNDLE(
        coll,
        name="GoodThrow.app",
        icon=str(ROOT / "assets" / "goodthrow.icns"),
        bundle_identifier="io.github.cobrien2007.goodthrow",
        info_plist={
            "CFBundleDisplayName": "GoodThrow",
            "CFBundleName": "GoodThrow",
            "CFBundleShortVersionString": "1.0.0",
            "NSHighResolutionCapable": True,
            "LSApplicationCategoryType": "public.app-category.board-games",
        },
    )
elif IS_WIN:
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.datas,
        [],
        name="GoodThrow",
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=str(ROOT / "assets" / "goodthrow.ico"),
    )
else:
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.datas,
        [],
        name="GoodThrow",
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,
        console=False,
    )
