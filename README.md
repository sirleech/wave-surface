# wave-surface

A parametric thin shell, or solid block, shaped by a choice of wave patterns, for 3D
printing. The default pattern, two-source interference, follows the formula and ranges
of the Wolfram demonstration
[3D Waves](https://demonstrations.wolfram.com/3DWaves/) by Jesse Nochella.

The surface is a close approximation: a smooth spline that softens the waves a little
and does not overshoot them. The wall is at least `thickness` everywhere, measured
square to the surface, and thicker where the waves curve tightly.

For bed adhesion, the troughs have flat feet on their undersides: wherever the underside
is within `foot_height` of the bed it is filled down to Z=0, easing smoothly back to the
plain underside. This only adds material below, so the top surface is unchanged. There
are no feet within `foot_margin` of an edge, and they fade in over the next
`foot_feather`, so the cut edges are the same as a plain shell. The rest of the underside
is still raised and will need supports. With the default feet settings, the shell's feet
cover about 16% of the footprint. On parts only a few centimetres across, reduce the margin and feather or
there will be little or no flat contact.

## Shell or solid

`isShell = True` gives a thin wavy shell with flat feet. `isShell = False` (the default)
gives a solid block with the same top surface and a completely flat bottom,
`base_thickness` high under the lowest trough. `floor_percent` raises that floor further by
a share of the wave height (lowest trough to highest crest), so 100 adds a floor as tall
as the waves; the waves keep their shape. The solid needs no supports and ignores
`thickness` and the `foot_` settings.

## Patterns

Choose one with `pattern`. The amplitudes set the height of every pattern.

| `pattern` | Shape | Also uses |
|---|---|---|
| `"interference"` (default) | Two point sources, as in the demonstration | `source_1`, `source_2`, `frequency`, `phase` |
| `"fading"` | Two sources whose ripples die away with distance | the same |
| `"beats"` | Source 2 runs 15% faster, giving slow swells | the same |
| `"sharp"` | Narrow crests and broad troughs | the same |
| `"ring"` | Sources spaced round a circle in the middle | `ring_sources`, `frequency`, `phase` |
| `"quasicrystal"` | Straight waves crossing at even angles; 3 gives hexagons | `crystal_waves`, `frequency`, `phase` |
| `"spiral"` | Spiral arms from the middle | `spiral_arms`, `frequency`, `phase` |
| `"chladni"` | Figures of a vibrating plate, fitted to the part | `chladni_n`, `chladni_m` |

In `"ring"`, `"quasicrystal"`, `"spiral"` and `"chladni"` the two amplitudes are added
together (ignoring sign) to set the height, and the source positions are not used.
The feet follow the troughs, so how much of the part touches the bed depends on the
pattern.

## Settings

Edit these at the top of `wave_surface.py`.

| Setting | Default | Meaning |
|---|---|---|
| `pattern` | `"interference"` | Which wave to build, see above |
| `ring_sources` | 5 | Sources in `"ring"`, 2 to 12 |
| `crystal_waves` | 5 | Wave directions in `"quasicrystal"`, 2 to 12 |
| `spiral_arms` | 3 | Arms in `"spiral"`, 1 to 12 |
| `chladni_n` | 3 | First mode number in `"chladni"`, 1 to 12 |
| `chladni_m` | 5 | Second mode number in `"chladni"`, 1 to 12 |
| `length` | 100 | Size along X, mm |
| `width` | 180 | Size along Y, mm |
| `isShell` | `False` | `True` for a shell, `False` for a solid block |
| `thickness` | 0.5 | Shell wall, mm |
| `base_thickness` | 2 | Solid only: height under the lowest trough, mm |
| `floor_percent` | 200 | Solid only: extra floor height, % of the wave height |
| `vertical_scale` | 0.5 | 1 keeps the demonstration's height proportions |
| `foot_height` | 3 | Depth of the flat feet, mm; larger gives more contact, 0 none |
| `foot_margin` | 2 | Strip along each edge with no feet, mm |
| `foot_feather` | 5 | Distance over which feet fade in, mm |
| `amplitude_1` | 10 | Amplitude of source 1, -10 to 10 |
| `amplitude_2` | 10 | Amplitude of source 2, -10 to 10 |
| `frequency` | 5 | Radians per plot unit, 1 to 15 |
| `phase` | 1 | Radians |
| `source_1` | (-4.05, -2) | Position in plot units |
| `source_2` | (2.1, 0.8) | Position in plot units |
| `points_per_wave` | 10 | Surface detail, 8 to 40 |
| `mesh_size` | 0.4 | STL triangle size, mm, 0.1 to 2 |

The plot is 10 units along the length, with (0, 0) in the middle of the part. Waves
keep their shape when `width` differs from `length`. At the default size and scale,
an amplitude of 10 is 2 mm above and below the middle height.

## Run

```bash
mamba env create -f environment.yml
```

```bash
mamba run -n cadquery python wave_surface.py
```

```bash
mamba run -n cadquery cq-editor wave_surface.py
```

Both the script and CQ-editor's Export menu write the STL with small, even triangles
sampled from the exact surfaces, sized by `mesh_size`. At the defaults the file is about
23 MB; raise `mesh_size` for a smaller, more faceted one.

The script sets its own display precision so CQ-editor stays responsive, so the model on
screen looks coarser than the exported file. STEP export holds the exact surfaces.
Frequencies near 15 take about half a minute to draw.

## Credit and license

Based on ["3D Waves"](https://demonstrations.wolfram.com/3DWaves/) by Jesse Nochella,
[Wolfram Demonstrations Project](https://demonstrations.wolfram.com/), licensed under
CC BY-NC-SA 3.0. The formula and control ranges were rewritten in Python with CadQuery
as a printable shell, with new defaults and additional patterns.

This project is licensed under
[CC BY-NC-SA 3.0 Unported](https://creativecommons.org/licenses/by-nc-sa/3.0/):
credit the sources, no commercial use, and share adaptations under the same license.
See [LICENSE](LICENSE). Neither the demonstration's author nor Wolfram Research
endorses this project.
