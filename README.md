# wave-surface

A parametric slab whose top surface is the interference pattern of two point sources,
for 3D printing. Formula, ranges and defaults follow the Wolfram demonstration
[3D Waves](https://demonstrations.wolfram.com/3DWaves/) by Jesse Nochella.

The surface is a close approximation: a smooth spline that softens the waves a little
and does not overshoot them.

## Settings

Edit these at the top of `wave_surface.py`.

| Setting | Default | Meaning |
|---|---|---|
| `length` | 100 | Size along X, mm |
| `width` | 100 | Size along Y, mm |
| `base_thickness` | 2 | Thinnest the slab can get, mm |
| `vertical_scale` | 1 | 1 keeps the demonstration's height proportions |
| `amplitude_1` | 10 | Amplitude of source 1, -10 to 10 |
| `amplitude_2` | 10 | Amplitude of source 2, -10 to 10 |
| `frequency` | 1.98 | Radians per plot unit, 1 to 15 |
| `phase` | 1 | Radians |
| `source_1` | (-4.05, -2) | Position in plot units |
| `source_2` | (2.1, 0.8) | Position in plot units |
| `points_per_wave` | 10 | Surface detail, 8 to 40 |

The plot is 10 units along the length, with (0, 0) in the middle of the part. Waves
keep their shape when `width` differs from `length`. At the default size and scale,
an amplitude of 10 is 4 mm above and below the middle height.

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

Above frequencies 4 and 8 the STL is meshed more coarsely to keep the export quick.

The script sets its own display precision so CQ-editor stays responsive. Because of
this, export STL and STEP by running the script with `python`, not from CQ-editor's
Export menu. Frequencies near 15 take about half a minute to draw.
