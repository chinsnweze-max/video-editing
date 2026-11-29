# Example: "The Nanny" (Nov 2026)
A talking-head video with no inserts. The title "THE NANNY" is in pale yellow, tall Anton
capitals, with letters weaving in front of and behind the subject. Captions sit above the
head (from `headtop.json`, the hair top measured from the MODNet matte at 2 fps). Includes
progressive jump zooms on "oh / my god / no" and "buck up / buck up", plus stacked caption
blocks. Run `build_base_n.py`, then `track_face.py`, then measure the head top, then
`build_props_n.py`, then render `TalkingEdit`, then do a final loudness pass to -14 LUFS.
