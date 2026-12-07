"""Wave surface: a slab whose top is the interference of two point sources.

Uses the formula, ranges and defaults of the Wolfram demonstration "3D Waves"
by Jesse Nochella, https://demonstrations.wolfram.com/3DWaves/

Open in CQ-editor and press F5, or run with python to write
wave_surface.stl / wave_surface.step. Sizes are in mm; the wave settings are in
the demonstration's own units, on a plot that is 10 units along the length.
"""
import math

import cadquery as cq
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from OCP.Geom import Geom_BSplineSurface
from OCP.TColgp import TColgp_Array2OfPnt
from OCP.TColStd import TColStd_Array1OfInteger, TColStd_Array1OfReal

# Size, mm
length = 100.0          # along X
width = 100.0           # along Y
base_thickness = 2.0    # thinnest the slab can get
vertical_scale = 1.0    # 1 = same height proportions as the demonstration

# Waves, same values as the demonstration's sliders
amplitude_1 = 10        # amplitude of source 1, -10 to 10
amplitude_2 = 10        # amplitude of source 2, -10 to 10
frequency = 1.98        # radians per unit, 1 to 15
phase = 1.0             # radians; the slider runs from 1 to 12*pi

# Source positions in plot units: (0, 0) is the middle, x = -5 and 5 are the ends
source_1 = (-4.05, -2.0)
source_2 = (2.1, 0.8)

# Surface detail
points_per_wave = 10    # higher follows the formula more closely and is slower

if length <= 0 or width <= 0:
    raise ValueError("length and width must be greater than 0")
if base_thickness <= 0:
    raise ValueError("base_thickness must be greater than 0")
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

# The middle of the wave, so the lowest possible trough still leaves base_thickness
mid_height = base_thickness + (abs(amplitude_1) + abs(amplitude_2)) * mm_per_height


def height(x, y):
    """Top surface Z in mm at x, y (mm from the lower-left corner)."""
    u = (x - length / 2) / mm_per_unit
    v = (y - width / 2) / mm_per_unit
    wave = sum(a * math.cos(frequency * math.hypot(u - su, v - sv) - phase)
               for a, (su, sv) in ((amplitude_1, source_1), (amplitude_2, source_2)))
    return mid_height + wave * mm_per_height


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
    controls = TColgp_Array2OfPnt(1, len(xs), 1, len(ys))
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            controls.SetValue(i + 1, j + 1, cq.Vector(x, y, height(x, y)).toPnt())
    surface = Geom_BSplineSurface(controls, xknots, yknots, xmults, ymults, 3, 3)
    top = cq.Face(BRepBuilderAPI_MakeFace(surface, 1e-6).Face())

    # Close the solid face by face: walls from each top edge down to a flat bottom.
    # (Trimming an extruded surface with a boolean failed at some settings.)
    walls, floor = [], []
    for edge in top.Edges():
        start, end = edge.startPoint(), edge.endPoint()
        below = cq.Edge.makeLine(cq.Vector(start.x, start.y, 0), cq.Vector(end.x, end.y, 0))
        walls.append(cq.Face.makeRuledSurface(edge, below))
        floor.append(below)
    bottom = cq.Face.makeFromWires(cq.Wire.assembleEdges(floor))
    solid = cq.Solid.makeSolid(cq.Shell.makeShell([top, bottom, *walls])).fix()
    if not solid.isValid():
        raise ValueError("could not build a valid solid; try other settings")
    return cq.Workplane("XY").add(solid)


part = build()

if "show_object" in globals():  # running inside CQ-editor
    # CQ-editor's default display precision locks it up on wavy surfaces from
    # about frequency 5, so give this object its own, coarser, precision.
    from OCP.AIS import AIS_Shape
    view = AIS_Shape(part.val().wrapped)
    view.SetOwnDeviationCoefficient(1e-3)
    view.SetOwnDeviationAngle(0.5 if frequency <= 5 else 1.0)
    show_object(view, name="wave_surface")
else:
    box = part.val().BoundingBox()  # measured before meshing, which loosens it
    cq.exporters.export(part, "wave_surface.step")
    # A fine mesh of many tight waves takes minutes, so coarsen it in steps
    if frequency <= 4:
        tolerance, angle = 0.05, 0.3
    elif frequency <= 8:
        tolerance, angle = 0.1, 0.5
    else:
        tolerance, angle = 0.1, 1.0
    cq.exporters.export(part, "wave_surface.stl", tolerance=tolerance, angularTolerance=angle)
    print(f"valid: {part.val().isValid()}, solids: {part.solids().size()}")
    print(f"size: {box.xlen:.2f} x {box.ylen:.2f} x {box.zlen:.2f} mm")
