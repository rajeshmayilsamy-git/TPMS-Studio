# TPMS Studio

Makes gyroid and other lattice geometries, and turns them into clean CAD (STEP), a surface mesh and a volume mesh.
Works without Ansys. If Ansys Fluent is on the computer, it can also be used for the meshing.

## Start

| Computer | What to do |
|---|---|
| Windows, with the zip from [Releases](https://github.com/rajeshmayilsamy-git/TPMS-Studio/releases) | Unzip the whole folder, then double-click `Start_Windows.bat`. Nothing to install. |
| Windows, from the source code | Double-click `Start_Windows.bat`. Needs Python 3.10 or newer, and internet the first time. |
| Linux, Mac | Run `sh start_linux_mac.sh`. Needs Python 3.10 or newer, and internet the first time. |

Windows may show "Windows protected your PC" the first time, because the program is not signed: *More info*, *Run anyway*.

## Steps in the window

1. **Geometry.** Lattice (gyroid, diamond, Schwarz P, IWP, Neovius, lidinoid, or struts), sheet or network, cell size,
   porosity, and the shape: round tube, rectangular duct, ring, or a sphere in a box. The preview follows every change.
2. **Clean CAD.** Writes `lattice.step` and `fluid.step`: smooth faces, closed solids, millimetres.
3. **Surface mesh.** Three ways:
   - *Fast*: triangles straight from the formula. Seconds. Good for a first look and for printing.
   - *Gmsh on the clean CAD*: follows the exact shape, the triangle size is free.
   - *Fluent Meshing*: remeshes the fast surface to one even size.
4. **Volume mesh.** Tetrahedra with Gmsh, or polyhedra / poly-hexcore with prism layers in Fluent Meshing.
5. **Save files.** STL, zoned surface mesh (Fluent `.msh`, STL, NASTRAN), volume mesh (Fluent `.msh` or `.cas.h5`, VTU),
   report and project.

Zones: `inlet`, `outlet`, `wall_domain`, `wall_lattice`.

**Fluent mesh not fit to solve?** Where the lattice meets the wall in a thin wedge, prism layers can be crushed flat. The
program then tries up to five more times with finer triangles (down to 0.8 of your size, fast surface only) and
fewer prism layers. Your settings stay as they are; the results say what was used. Each try takes one to three minutes
on a small tube, and Stop works at any time. With fewer layers, be careful with heat transfer or fast flow.

**No Fluent here, but on another computer?** Step 5 also writes `fluent_meshing_kit`: the surface and a ready journal.
`HOW_TO.txt` in that folder has the command.

## New shapes (experimental)

The Lattice list also has 42 new shapes, at the bottom in five families (A to E): blends of two TPMS, hybrids that
change from one type to another along the flow, Fourier mixes, warped (bent or twisted) cells, and combinations.
Hover over a name to see the idea. After you pick one, the info line says how it did in the tests.

- Each one was tested in a 20 mm tube, cell 10 mm, 75 % porosity, sheet and network (84 cases).
- All 84 give a closed fast surface and a Gmsh volume mesh without inside-out cells. Gmsh's fast mesher (HXT) sometimes
  crashes or turns a few cells inside out (seen on E07, B01 and E09 networks). The program notices and meshes again with
  Gmsh's Delaunay mesher, which is slower.
- 41 of 84 give clean CAD. The others have detail too fine for the smooth patches, so clean CAD stops with a message.
  Use the fast surface for those, or try another porosity or cell size.
- The program warns when walls are too thin for the triangle size, and when more than 1 % of the open space is closed off
  (2 % or less in these 84 cases).
- Eight more shapes (A03, B05, B06, B07, C01, C03, C10, E08) were taken out because their sheet form did not mesh
  properly or closed off a large part of the open space. So the numbering has gaps.
- A05, C09 and E05 networks come out as separate lattice pieces.
- **Good flow:** 9 shapes are marked "(good flow)" in the list: C05, C06, C09, D03, D09, D10, E04, E06 and E07. All 42
  networks were solved in Fluent (tube 20 mm, cell 10 mm, 75 %, water at 0.5 and 5 mm/s, laminar). These 9 beat both
  the gyroid and the diamond network by more than 10 % in permeability x (area per volume)^2, so less pressure drop
  for the same area. Mixing, heat transfer, other tube sizes and the sheet form were not compared (only A08 sheet was
  solved, it did not beat the gyroid sheet). The score favours shapes with straight open holes, and D09 and D10 have one
  wide channel of about 10 mm, so check them for your own size.
- **Fluent meshes:** at 0.3 mm triangles and 3 prism layers, 30 of the 42 networks give a good polyhedral mesh at once.
  Nine need slightly finer triangles and three (E05, E07, E09) also fewer prism layers. The program tries this by itself, see below.
- The porosity is solved for the real tube or duct, also where the wall cuts the cells: 74.0 to 75.8 % for 75 % asked, in 92
  cases. The results show the real value.
- In Fluent Meshing only A08 sheet and D03 network were tried (poly mesh, works). No flow was solved on any of them.

## How the clean CAD is made

- The exact surface is covered with smooth patches (degree 4) that share their edges, so there are no gaps.
- The CAD kernel inside Gmsh (OpenCASCADE) trims them to the shape and builds the solids. Fluid = duct minus lattice.
- Every file is checked: distance to the exact surface, porosity against the formula, volume after reading it back.
  If a check fails the program tries another patch layout, and stops with a message if none works.

## Limits

- Clean CAD is for the TPMS lattices. Strut lattices: mesh and STL only.
- Clean CAD is refused when the surface is about to pinch (very thin necks), for example Neovius and lidinoid sheets at
  75 % porosity. Change the porosity, or use the fast surface.
- CAD time grows faster than the size: about 30 s for a 20 x 20 mm tube with 10 mm cells, 3 minutes for 25 x 40 mm
  with 8 mm cells (38 cells, 10,000 patches).
- Triangle size: about cell size / 25 for the fast surface. Half the size needs 8 times the memory.
- The worst cells sit where the lattice meets the duct wall at a sharp angle. The window shows Fluent's own quality
  measure. Gmsh tetrahedra have a few flat cells there (2 to 12 of 300,000 below 0.01). In Fluent, run
  `/mesh/polyhedra/convert-domain` first: in the test this raised the minimum from 0.0015 to 0.126.
- Gmsh can stop with "Two facets intersect" when the lattice touches the duct wall at a grazing angle (seen for
  diamond network in a 15 x 15 mm duct at triangle size 0.3). A slightly smaller triangle size (0.25) fixed it.
- The program makes the mesh. It does not set up or run the flow solution.

## Command line

`program\tpms_cli.exe` (or `python -m tpms_portable cli`) does the same without a window:

    tpms_cli --out D:\results --kind gyroid --cell 10 --porosity 0.75 --shape cylinder --size 20 20
    tpms_cli --project project.json --set volume.mesh_type=fm-poly --set fluent.fm_layers=5

## Check a new computer

`program\TPMS_Studio.exe --selftest C:\temp\test` presses every button once and writes `selftest.txt` with PASS or FAIL.

## Build the Windows program again

    python -m venv env
    env\Scripts\pip install -r build_tools\tested_versions.txt
    env\Scripts\python -m PyInstaller --distpath . build_tools\tpms_studio.spec

## Tested (December 2026, Windows 11, Gmsh 4.15.2, Fluent 2024 R1)

Cell 10 mm, shapes of 15 to 25 mm, porosity 60 to 85 %. Also a gyroid tube 25 x 40 mm with 8 mm cells.

| What | Result |
|---|---|
| Clean CAD, 6 TPMS types, sheet and network | works, within 1 to 8 micrometres, porosity equal to the formula within 0.2 % |
| Tube, duct, ring, sphere, gap to the wall, graded, rotated | clean CAD and Gmsh mesh work |
| `lattice.step` and `fluid.step` in SpaceClaim 2024 R1 | open as closed solids with the same volume |
| Fluent poly, 3 prism layers | min orthogonal quality 0.03 to 0.10 |
| Fluent poly-hexcore, 3 prism layers | 0.11 |
| 42 new shapes, sheet and network (84 cases) | 84 mesh with Gmsh, 41 give clean CAD |
| 42 new shapes, network, Fluent poly | all mesh (12 need the automatic retry) and give a converged laminar flow |
| Packed Windows program, no Python, folder name with spaces and accents | all steps pass, with and without Fluent meshing |

Not tested: Linux and Mac, a second physical computer, other Ansys versions, SolidWorks, larger lattices as clean
CAD, turbulent flow or heat transfer on these meshes, new shapes in sheet form in Fluent (except A08).

## Licence

Copyright (C) 2026 Rajesh Mayilsamy. GNU General Public License, version 3 (GPL-3.0), see `LICENSE`. There is no warranty.
The program uses Gmsh (GPL 2 or later) and other open libraries, listed in `THIRD_PARTY.md`.
The geometry, CAD and mesh files you make with it are yours and are not covered by this licence.
