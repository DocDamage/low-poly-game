class_name GridMath
extends RefCounted
## Footprint-aware grid snapping. ONE function (compute) is used for the drag
## preview, stamping, moving and the committed placement, so they always agree.
##
## Grid: square cells on the XZ plane, `spacing` metres, lines at origin + k*spacing.
## An object's footprint is the XZ extent of its rotated+scaled bounds (or a per-asset
## footprint override). It covers N x M cells (N = ceil(extent/spacing), with a small
## tolerance so a 10.00 m building is 10 cells, not 11). The footprint centre snaps to:
##   * a cell centre on axes where the cell count is odd,
##   * a grid line on axes where the cell count is even.
## Using floor() for both keeps negative coordinates consistent with positive ones.

const OVERHANG_TOLERANCE := 0.02   # fraction of a cell ignored when counting cells


static func cells_for(extent: float, spacing: float) -> int:
	if spacing <= 0.0:
		return 1
	return maxi(1, ceili(extent / spacing - OVERHANG_TOLERANCE))


static func snap_axis(v: float, origin: float, spacing: float, cells: int) -> float:
	var t := (v - origin) / spacing
	if cells % 2 == 1:
		return (floorf(t) + 0.5) * spacing + origin
	return floorf(t + 0.5) * spacing + origin


## The asset's natural bounds in its own space: bottom-centre at the origin.
static func natural_aabb(size: Vector3) -> AABB:
	return AABB(Vector3(-size.x * 0.5, 0.0, -size.z * 0.5), size)


## Bounds used for the footprint (size override replaces X/Z extents).
static func footprint_aabb(size: Vector3, override_fp: Vector2 = Vector2.ZERO) -> AABB:
	var s := size
	if override_fp.x > 0.0:
		s.x = override_fp.x
	if override_fp.y > 0.0:
		s.z = override_fp.y
	return natural_aabb(s)


static func rotated_aabb(local: AABB, basis: Basis) -> AABB:
	return Transform3D(basis, Vector3.ZERO) * local


## cursor: desired footprint centre (world). basis: rotation*scale of the object.
## target_y: height for the object's bottom. Returns:
##   position  - object origin to use (Vector3)
##   center    - footprint centre (Vector2, XZ)
##   cells     - Vector2i cell counts
##   rect      - occupied rectangle on XZ (Rect2; cells when snapping, exact footprint otherwise)
##   footprint - Vector2 exact footprint size in metres
static func compute(cursor: Vector3, size: Vector3, basis: Basis, spacing: float, origin: Vector2,
		snap: bool, target_y: float, override_fp: Vector2 = Vector2.ZERO) -> Dictionary:
	var fp_box := rotated_aabb(footprint_aabb(size, override_fp), basis)
	var vis_box := rotated_aabb(natural_aabb(size), basis)
	var fp := Vector2(fp_box.size.x, fp_box.size.z)
	var c_off := Vector2(fp_box.get_center().x, fp_box.get_center().z)
	var cells := Vector2i(cells_for(fp.x, spacing), cells_for(fp.y, spacing))
	var center := Vector2(cursor.x, cursor.z)
	if snap and spacing > 0.0:
		center = Vector2(snap_axis(cursor.x, origin.x, spacing, cells.x), snap_axis(cursor.z, origin.y, spacing, cells.y))
	var rect_size := Vector2(cells.x * spacing, cells.y * spacing) if snap else fp
	return {
		"position": Vector3(center.x - c_off.x, target_y - vis_box.position.y, center.y - c_off.y),
		"center": center,
		"cells": cells,
		"rect": Rect2(center - rect_size * 0.5, rect_size),
		"footprint": fp,
	}


## Cell index containing a world point (for the status bar).
static func cell_of(p: Vector3, spacing: float, origin: Vector2) -> Vector2i:
	return Vector2i(floori((p.x - origin.x) / spacing), floori((p.z - origin.y) / spacing))


static func snap_value(v: float, step: float) -> float:
	if step <= 0.0:
		return v
	return floorf(v / step + 0.5) * step
