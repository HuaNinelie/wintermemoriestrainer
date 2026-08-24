# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['D:/deepseek-harnsess/winter_memories_trainer/trainer_gui.py'],
    pathex=['D:/deepseek-harnsess/winter_memories_trainer/vendor'],
    binaries=[],
    datas=[
        ('D:/deepseek-harnsess/winter_memories_trainer/zuoshangjiao.ico', '.'),
        ('D:/deepseek-harnsess/winter_memories_trainer/vendor/lzstring', 'vendor/lzstring'),
        ('D:/deepseek-harnsess/winter_memories_trainer/vendor/future', 'vendor/future'),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='WinterMemoriesTrainer',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    uac_admin=True,
    icon=['D:/deepseek-harnsess/winter_memories_trainer/tubiao.ico'],
)
