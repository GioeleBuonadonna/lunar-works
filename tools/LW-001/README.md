# LW-001 F1C · Axial assembly hammer

**01 · Concept Design — experimental pre-release.** The task is to seat a 12 mm hinge pin flush in a clean workshop with no room to swing a hammer. The mechanism has no physical test results or lunar qualification. **Use only a spring-free, unloaded fit model. Omit parts 07, 08 and 09. Do not strike or load printed parts.**

[Technical brief](docs/LW-001F1C-Brief.pdf) · [A2 drawing](docs/LW-001F1C-Assembly.pdf) · [Assembly manual](docs/LW-001F1C-Manual.pdf) · [Cover](docs/LW-001F1C-Cover.png) · [CAD](source/LW-001-F1C.scad) · [Bill of materials](source/BOM.csv)

![Prescribed motion of the hammer in longitudinal section](docs/LW-001F1C-Assembly.gif)

The animation illustrates the sequence. Timing and return motion are prescribed. The cover reuses the unchanged exterior illustration and cannot establish fit.

## What changed

F1B shortened the plunger to improve withdrawal clearance. F1C replaces only striker 04 with LWC-000013 R02. Its 12.6 mm guide replaces the 12.8 mm guide. A 6.2 mm square pocket, 0.8 mm deep, keeps the spring floor at Y = −14 mm. If seated, the 5.26 mm coil base has 0.47 mm nominal lateral travel per side along X, down from 1.57 mm. Its top remains free. Reduced friction is a hypothesis.

The [nine variants](source/variants.csv) assume ±0.15 mm per guide and gate width, 0.15 mm extra spring diameter, 0.10 mm pocket eccentricity and nominally centred stem and window. The selected guide retains 0.30 mm minimum total play. The 12.4 mm alternative retains 0.10 mm. The 12.8 mm alternative permits more lateral drift. The selected pocket leaves 0.22 mm side allowance and 0.85 mm minimum shoulder. These assumed errors are separate from the axial screen.

## What would change the decision?

- The 729 axial combinations for the shortened stem give 0.45 mm minimum withdrawal gap and 23.4–25.6 mm release travel. The stem still touches the window at release. The model excludes skew, wear and thermal distortion.
- At 90% gate spring rate the predicted lift margin is 0.261 N against 0.50 N resistance and −0.039 N against 0.80 N. Compare guided rise with equal surface finish, especially over the final 0.5 mm. Record instrument uncertainty, tare and orientation in the [blank test plan](source/bench.csv). Stop if it binds.
- Seek ten consecutive guided captures in each gravity direction, positive measured clearances after uncertainty and total resistance including uncertainty at or below 0.50 N. A guided check cannot prove automatic reset. The pin force curve, hand force limits, spring retention, safe unloading, containment and durability remain unresolved.

## Reproduction

From this directory use Python 3.10+ with NumPy, Pillow, ReportLab and pypdfium2. The optional OpenSCAD check uses Node.js with openscad-wasm 0.0.4. The cover uses sharp. Use a working copy because these commands regenerate files.

```sh
cd source
python3 geometry.py
python3 study.py
python3 audit.py
python3 compare.py
node crosscheck.mjs .
python3 brief.py
python3 drawing.py
python3 manual.py
node cover.cjs
```

The geometry generator rebuilds the revised striker. The comparison checks all six supplied STL meshes against the model volumes. Dimensions are in mm. Use two copies of plate 02. The 808 sampled poses include repeated endpoints. The continuous check covers rigid boxes on the imposed linear segments. Ramp checks are sampled separately. Screw and spring collisions are excluded. [Layout B](source/layout-B.csv) uses 1.45 L versus 2.44 L in [layout A](source/layout-A.csv), including 3 mm per external face. Access and packing protection are untested.

See the [repository license guide](../../LICENSE). Hardware and underlying designs use CERN-OHL-S-2.0, editorial content uses CC BY-SA 4.0 and standalone code uses MIT. Branding is excluded.
