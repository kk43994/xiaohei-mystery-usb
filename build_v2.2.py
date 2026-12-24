# -*- coding: utf-8 -*-
"""生蚝破甲 v2.2 · 打包脚本（GUI 版）
把 launcher_v2.2.py + 内嵌 ps1 + skills-pack.zip 打包成窗口程序 exe（无控制台）。
用法: python build_v2.2.py
"""
import os
import sys
import base64
import shutil
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ICON = os.path.join(HERE, "..", "生蚝破甲", "policy", "生蚝破甲.ico")
PY = r"C:/Users/24981/.venv-html-to-docx/Scripts/python.exe"
VER = "2.2.0"

if not os.path.isfile(PY):
    PY = sys.executable
if not os.path.isfile(ICON):
    ICON = os.path.join(HERE, "policy", "生蚝破甲.ico")

PS1 = os.path.join(HERE, "生蚝破甲·一键版-v2.1.ps1")
ZIP = os.path.join(HERE, "skills-pack.zip")
LOGO = os.path.join(HERE, "shenghao_logo.png")

if not os.path.isfile(PS1):
    sys.exit("缺少 " + PS1)
if not os.path.isfile(ZIP):
    sys.exit("缺少 skills-pack.zip")
if not os.path.isfile(LOGO):
    sys.exit("缺少 shenghao_logo.png（先运行 make_icon 生成）")

# 生成 _embedded.py（base64 内嵌）
def _b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")

embedded = "# -*- coding: utf-8 -*-\n"
embedded += "# auto-generated, do not edit\n"
embedded += "PS1_B64 = \"%s\"\n" % _b64(PS1)
embedded += "ZIP_B64 = \"%s\"\n" % _b64(ZIP)
embedded += "LOGO_B64 = \"%s\"\n" % _b64(LOGO)
embedded += "HAS_ZIP = True\n"
embedded_path = os.path.join(HERE, "_embedded.py")
with open(embedded_path, "w", encoding="ascii") as f:
    f.write(embedded)
print("生成 _embedded.py 完成（含 logo）")

def _u(s):
    return '"%s"' % s.encode("unicode_escape").decode("ascii")

def write_version_file(ver, exe_name, desc, path):
    parts = [int(x) for x in (ver.split(".") + ["0", "0", "0", "0"])[:4]]
    v4 = "(%d, %d, %d, %d)" % tuple(parts)
    vstr = "%d.%d.%d.%d" % tuple(parts)
    body = f"""# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers={v4}, prodvers={v4}, mask=0x3f, flags=0x0,
    OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)
  ),
  kids=[
    StringFileInfo([
      StringTable('080404b0', [
        StringStruct('CompanyName', {_u("生蚝网络")}),
        StringStruct('FileDescription', {_u(desc)}),
        StringStruct('FileVersion', {_u(vstr)}),
        StringStruct('InternalName', {_u(exe_name)}),
        StringStruct('LegalCopyright', {_u("Copyright (C) 2026 生蚝网络")}),
        StringStruct('OriginalFilename', {_u(exe_name + ".exe")}),
        StringStruct('ProductName', {_u("生蚝破甲")}),
        StringStruct('ProductVersion', {_u(vstr)}),
      ])
    ]),
    VarFileInfo([VarStruct('Translation', [2052, 1200])])
  ]
)
"""
    with open(path, "w", encoding="ascii") as f:
        f.write(body)
    return path

vf = write_version_file(VER, "生蚝破甲", "生蚝破甲 WorkBuddy 一键注入 + 技能库 v2.2", os.path.join(HERE, "_ver_v22.txt"))
print("打包 生蚝破甲 v%s（GUI 版）..." % VER)

# --windowed 无控制台，GUI 程序
cmd = [
    PY, "-m", "PyInstaller",
    "--noconfirm", "--onefile", "--windowed",
    "--icon", ICON,
    "--version-file", vf,
    "--name", "生蚝破甲-v2.2.0",
    os.path.join(HERE, "launcher_v2.2.py"),
]
print("执行:", " ".join(cmd))
r = subprocess.run(cmd, cwd=HERE)
if r.returncode != 0:
    sys.exit("PyInstaller 打包失败")

exe = os.path.join(HERE, "dist", "生蚝破甲-v2.2.0.exe")
if not os.path.isfile(exe):
    sys.exit("未找到打包产物 dist/生蚝破甲-v2.2.0.exe")

print("打包完成: %s (%.1f MB)" % (exe, os.path.getsize(exe) / 1048576))

# 清理
for junk in ("build", "__pycache__", "_embedded.py"):
    p = os.path.join(HERE, junk)
    if os.path.isdir(p):
        shutil.rmtree(p, ignore_errors=True)
    elif os.path.isfile(p):
        os.remove(p)
for jf in (os.path.join(HERE, "生蚝破甲-v2.2.0.spec"), vf):
    if os.path.isfile(jf):
        os.remove(jf)
print("完成")
