"""Wave surface: a thin shell shaped by the interference of two point sources.

Uses the formula and ranges of the Wolfram demonstration "3D Waves"
by Jesse Nochella, https://demonstrations.wolfram.com/3DWaves/

Open in CQ-editor and press F5, or run with python to write
wave_surface.stl / wave_surface.step. Sizes are in mm; the wave settings are in
the demonstration's own units, on a plot that is 10 units along the length.
"""
import math

import cadquery as cq
import numpy as np
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from OCP.Geom import Geom_BSplineSurface
from OCP.TColgp import TColgp_Array2OfPnt
from OCP.TColStd import TColStd_Array1OfInteger, TColStd_Array1OfReal

# Size, mm
length = 100.0          # along X
width = 180.0           # along Y
thickness = 0.5         # shell wall, measured square to the surface
vertical_scale = 0.5    # 1 = same height proportions as the demonstration
foot_height = 2.0       # underside this close to the bed is filled flat, 0 = none
foot_margin = 3.0       # strip along each edge with no feet, keeps the edges clean
foot_feather = 12.0     # distance inside that strip over which feet fade to full

# Waves, same values as the demonstration's sliders
amplitude_1 = 10        # amplitude of source 1, -10 to 10
amplitude_2 = 10        # amplitude of source 2, -10 to 10
frequency = 5           # radians per unit, 1 to 15
phase = 1.0             # radians; the slider runs from 1 to 12*pi

# Source positions in plot units: (0, 0) is the middle, x = -5 and 5 are the ends
source_1 = (-4.05, -2.0)
source_2 = (2.1, 0.8)

# Surface detail
points_per_wave = 10    # higher follows the formula more closely and is slower

if length <= 0 or width <= 0:
    raise ValueError("length and width must be greater than 0")
if thickness <= 0:
    raise ValueError("thickness must be greater than 0")
if foot_height < 0:
    raise ValueError("foot_height must be 0 or more")
if foot_margin < 0 or foot_feather <= 0:
    raise ValueError("foot_margin must be 0 or more and foot_feather greater than 0")
if vertical_scale <= 0:
    raise ValueError("vertical_scale must be greater than 0")
if not (-10 <= amplitude_1 <= 10 and -10 <= amplitude_2 <= 10):
    raise ValueError("amplitude_1 and amplitude_2 must be between -10 and 10")
if not 1 <= frequency <= 15:
    raise ValueError("frequency must be between 1 and 15")
if not 8 <= points_per_wave <= 40:
    raise ValueError("points_per_wave must be between 8 and 40")

mm_per_unit = length / 10           # across the plot; same in X and Y
# The demonstration draws heights -50..50 in a box 0.4 times as tall as it is wide
mm_per_height = 0.4 * length / 100 * vertical_scale
wavelength = 2 * math.pi / frequency * mm_per_unit
if max(length, width) / wavelength > 24:
    raise ValueError(f"width must be at most {24 * wavelength:g} at this frequency and length")


def height(x, y):
    """Top surface Z in mm at x, y (mm from the lower-left corner), around Z=0.

    Takes single numbers or numpy arrays.
    """
    u = (x - length / 2) / mm_per_unit
    v = (y - width / 2) / mm_per_unit
    wave = sum(a * np.cos(frequency * np.hypot(u - su, v - sv) - phase)
               for a, (su, sv) in ((amplitude_1, source_1), (amplitude_2, source_2)))
    return wave * mm_per_height


# Points on a ball of radius `thickness`: how far sideways, and how far down
tilt, turn = np.meshgrid(np.linspace(0, math.pi / 2, 13), np.linspace(0, 2 * math.pi, 48, False))
ball_x = (thickness * np.sin(tilt) * np.cos(turn)).ravel()
ball_y = (thickness * np.sin(tilt) * np.sin(turn)).ravel()
ball_z = (thickness * np.cos(tilt)).ravel()


def underside(x, y):
    """Z of the underside: as high as a ball rolled under the top can reach.

    This keeps the wall `thickness` thick measured square to the surface.
    """
    return float(np.min(height(x + ball_x, y + ball_y) - ball_z))


def fade(t):
    """0 below t=0, 1 above t=1, with a smooth S-shaped change between."""
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def spline_axis(size, spans):
    """Knots, multiplicities and control point positions of a cubic B-spline."""
    knots = TColStd_Array1OfReal(1, spans + 1)
    mults = TColStd_Array1OfInteger(1, spans + 1)
    for i in range(spans + 1):
        knots.SetValue(i + 1, size * i / spans)
        mults.SetValue(i + 1, 4 if i in (0, spans) else 1)
    full = [0.0] * 3 + [size * i / spans for i in range(spans + 1)] + [size] * 3
    # With controls at these positions, X and Y stay exactly linear
    positions = [sum(full[i + 1:i + 4]) / 3 for i in range(spans + 3)]
    return knots, mults, positions


def build():
    xknots, xmults, xs = spline_axis(length, max(16, math.ceil(length / wavelength * points_per_wave)))
    yknots, ymults, ys = spline_axis(width, max(16, math.ceil(width / wavelength * points_per_wave)))
    # The wave heights are used as control points, so the surface is a close,
    # slightly softened version of the formula that can never overshoot it.
    z_top = np.array([[float(height(x, y)) for y in ys] for x in xs])
    z_under = np.array([[underside(x, y) for y in ys] for x in xs])
    bed = z_under.min()
    z_top -= bed
    z_under -= bed

    # Flat feet: drop the low parts of the underside onto the bed, easing back up
    # to the true underside by twice foot_height. Material is only added, so
    # the top surface is unchanged, the wall is never thinner and nothing crosses.
    if foot_height > 0:
        flattened = z_under * fade(z_under / foot_height - 1)
        # Fade the feet out towards the edges, so the cut edges stay a plain shell
        x, y = np.meshgrid(xs, ys, indexing="ij")
        from_edge = np.minimum.reduce([x, length - x, y, width - y])
        z_under -= fade((from_edge - foot_margin) / foot_feather) * (z_under - flattened)

    upper = TColgp_Array2OfPnt(1, len(xs), 1, len(ys))
    lower = TColgp_Array2OfPnt(1, len(xs), 1, len(ys))
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            upper.SetValue(i + 1, j + 1, cq.Vector(x, y, float(z_top[i, j])).toPnt())
            lower.SetValue(i + 1, j + 1, cq.Vector(x, y, float(z_under[i, j])).toPnt())
    top, bottom = (
        cq.Face(BRepBuilderAPI_MakeFace(
            Geom_BSplineSurface(points, xknots, yknots, xmults, ymults, 3, 3), 1e-6).Face())
        for points in (upper, lower))

    # Close the edge with a wall between each pair of matching edges
    walls = [cq.Face.makeRuledSurface(a, b) for a, b in zip(top.Edges(), bottom.Edges())]
    solid = cq.Solid.makeSolid(cq.Shell.makeShell([top, bottom, *walls])).fix()
    if not solid.isValid():
        raise ValueError("could not build a valid solid; try other settings")
    return cq.Workplane("XY").add(solid)


part = build()

if "show_object" in globals():  # running inside CQ-editor
    # CQ-editor's default display precision locks it up on wavy surfaces from
    # about frequency 5, so give this object its own, coarser, precision.
    from OCP.AIS import AIS_Shape

    class Preview(AIS_Shape, cq.Shape):
        """A display object that is also a cq.Shape, so the Export menu accepts it."""

        def __init__(self, shape):
            AIS_Shape.__init__(self, shape)
            self.wrapped = shape

    view = Preview(part.val().wrapped)
    view.SetOwnDeviationCoefficient(1e-3)
    view.SetOwnDeviationAngle(0.5 if frequency <= 5 else 1.0)
    show_object(view, name="wave_surface")
else:
    box = part.val().BoundingBox()  # measured before meshing, which loosens it
    cq.exporters.export(part, "wave_surface.step")
    # A fine mesh of many tight waves takes minutes, so coarsen it in steps
    if frequency <= 4:
        tolerance, angle = 0.05, 0.3
    elif frequency <= 6:
        tolerance, angle = 0.1, 0.5
    else:
        tolerance, angle = 0.1, 1.0
    cq.exporters.export(part, "wave_surface.stl", tolerance=tolerance, angularTolerance=angle)
    print(f"valid: {part.val().isValid()}, solids: {part.solids().size()}")
    print(f"size: {box.xlen:.2f} x {box.ylen:.2f} x {box.zlen:.2f} mm")
