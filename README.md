# wave-surface

A parametric thin shell shaped by the interference pattern of two point sources,
for 3D printing. Formula and ranges follow the Wolfram demonstration
[3D Waves](https://demonstrations.wolfram.com/3DWaves/) by Jesse Nochella.

The surface is a close approximation: a smooth spline that softens the waves a little
and does not overshoot them. The wall is at least `thickness` everywhere, measured
square to the surface, and thicker where the waves curve tightly. The lowest points of
the underside sit at Z=0; there is no flat base, so printing it will need supports.

## Settings

Edit these at the top of `wave_surface.py`.

| Setting | Default | Meaning |
|---|---|---|
| `length` | 100 | Size along X, mm |
| `width` | 180 | Size along Y, mm |
| `thickness` | 0.5 | Shell wall, mm |
| `vertical_scale` | 0.5 | 1 keeps the demonstration's height proportions |
| `amplitude_1` | 10 | Amplitude of source 1, -10 to 10 |
| `amplitude_2` | 10 | Amplitude of source 2, -10 to 10 |
| `frequency` | 5 | Radians per plot unit, 1 to 15 |
| `phase` | 1 | Radians |
| `source_1` | (-4.05, -2) | Position in plot units |
| `source_2` | (2.1, 0.8) | Position in plot units |
| `points_per_wave` | 10 | Surface detail, 8 to 40 |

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

Above frequencies 4 and 6 the STL is meshed more coarsely to keep the export quick.

The script sets its own display precision so CQ-editor stays responsive. Because of
this, export STL and STEP by running the script with `python`, not from CQ-editor's
Export menu. Frequencies near 15 take about half a minute to draw.

## Credit and license

Based on ["3D Waves"](https://demonstrations.wolfram.com/3DWaves/) by Jesse Nochella,
[Wolfram Demonstrations Project](https://demonstrations.wolfram.com/), licensed under
CC BY-NC-SA 3.0. The formula and control ranges were rewritten in Python with CadQuery
as a printable shell, with new defaults.

This project is licensed under
[CC BY-NC-SA 3.0 Unported](https://creativecommons.org/licenses/by-nc-sa/3.0/):
credit the sources, no commercial use, and share adaptations under the same license.
See [LICENSE](LICENSE). Neither the demonstration's author nor Wolfram Research
endorses this project.
