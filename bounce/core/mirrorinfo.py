"""Sizes for the mirror-story props (builders: render/mirrorlib.py). Merged into propinfo.PROPS.
size = (x, y, z) at scale 1, base at z 0, front +y, EXCEPT mirror_glass / mirror_glass_see: their ORIGIN IS THE PIVOT
(the panel spans z -4.2 .. +4.2), so place them at the pivot height (z 5.0 on mirror_stand) and a path pitch rocks them."""

PROPS = {
    "mirror_stand":      dict(size=(6.0, 2.4, 9.9)),                 # posts at x +-2.6, pivot knobs on inner faces at z 5.0
    "mirror_glass":      dict(size=(4.8, 0.35, 8.4)),                # ORIGIN = PIVOT (z -4.2..+4.2); glass on +y, solid dark back at -y
    "mirror_glass_see":  dict(size=(4.8, 0.35, 8.4)),                # same, but open back (no board): things behind show through
    "hammer":            dict(size=(1.0, 1.9, 0.5), hand=True, grip=(0.0, -0.2, -1.5)),
    "nail":              dict(size=(0.6, 0.6, 1.3)),                 # point down at z 0, head at top
    "tear":              dict(size=(0.18, 0.18, 0.34)),
    "cloth_sheet":       dict(size=(4.0, 3.0, 1.2)),
}
