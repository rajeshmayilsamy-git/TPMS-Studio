"""Write TPMS Geometry Studio: the same program without the meshing steps, in its own folder.

    python build_tools/make_geometry_studio.py <target folder>

Copies the source, sets EDITION = "geometry" in tpms_portable/edition.py, and writes its own start scripts,
README and PyInstaller spec. The packed program is then built in the target folder with
    python -m PyInstaller --distpath . build_tools/tpms_geometry_studio.spec
"""
import os
import re
import shutil
import sys

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = "TPMS_Geometry_Studio"


def main(target):
    target = os.path.abspath(target)
    if os.path.exists(os.path.join(target, "tpms_portable")):
        shutil.rmtree(os.path.join(target, "tpms_portable"))
    os.makedirs(target, exist_ok=True)
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc")
    shutil.copytree(os.path.join(SRC, "tpms_portable"), os.path.join(target, "tpms_portable"), ignore=ignore)
    shutil.copytree(os.path.join(SRC, "licenses"), os.path.join(target, "licenses"), ignore=ignore, dirs_exist_ok=True)
    for f in ("LICENSE", "THIRD_PARTY.md", "requirements.txt"):
        shutil.copy2(os.path.join(SRC, f), os.path.join(target, f))
    os.makedirs(os.path.join(target, "build_tools"), exist_ok=True)
    for f in ("launch.py", "launch_cli.py", "tested_versions.txt"):
        shutil.copy2(os.path.join(SRC, "build_tools", f), os.path.join(target, "build_tools", f))

    ed = os.path.join(target, "tpms_portable", "edition.py")
    s = open(ed, encoding="utf-8").read()
    s, n = re.subn(r'^EDITION = "full"', 'EDITION = "geometry"', s, flags=re.M)
    assert n == 1, "edition.py: EDITION line not found"
    open(ed, "w", encoding="utf-8").write(s)

    spec = open(os.path.join(SRC, "build_tools", "tpms_studio.spec"), encoding="utf-8").read()
    assert spec.count('name="TPMS_Studio"') == 1
    open(os.path.join(target, "build_tools", "tpms_geometry_studio.spec"), "w", encoding="utf-8").write(
        spec.replace('name="TPMS_Studio"', f'name="{EXE}"'))

    def text(name, old, new):
        s = open(os.path.join(SRC, name), encoding="utf-8", newline="").read()
        for a, b in zip(old, new):
            assert a in s, (name, a)
            s = s.replace(a, b)
        open(os.path.join(target, name), "w", encoding="utf-8", newline="").write(s)
    text("Start_Windows.bat", ["Starts TPMS Studio", "program\\TPMS_Studio.exe", "TPMS_Studio_env"],
         ["Starts TPMS Geometry Studio", f"program\\{EXE}.exe", "TPMS_Geometry_Studio_env"])
    text("start_linux_mac.sh", ["Starts TPMS Studio", ".tpms_studio_env"],
         ["Starts TPMS Geometry Studio", ".tpms_geometry_studio_env"])
    shutil.copy2(os.path.join(SRC, "build_tools", "geometry_README.md"), os.path.join(target, "README.md"))
    print("written:", target)


if __name__ == "__main__":
    main(sys.argv[1])
