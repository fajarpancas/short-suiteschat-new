# Example: Home Screen widget tutorial (direct opening, v5)

Reference for the **direct opening** style (no problem beat). Output was `widget-tutorial-60fps-v5.mp4` (59.9 s, 60 fps).
These are the work-copy files of that video, not a drop-in template: `gen.py` already contains this video's content
(GROUPS, TAPS, HOLDS, push callout, widget end card), so copy only the patterns you need into your own work copy.

| File | What to reuse |
|---|---|
| `narration.json` | one short line per step, `mode: end`; first line "Meet the Home Screen widget." on the `home` segment |
| `segments.json` | segment names/order; each segment has its own `src`, so several takes can be spliced (head, middle, tail) |
| `gen.py` | `GROUPS` (first group `home`, kicker `NEW`), `HOLDS` press-and-hold ring, `TAPS`, widget end card (`EW_ROWS`, count-up 6 to 9, CTA pill), push callout (`push_widget.mp4` cut from master + banners + `sfx_notif`) |
| `flows/main.yaml` | Maestro flow with marks for guide sheet, long press, Edit, Add Widget, search, sizes, place, background, tap row |

Values such as taps (62%,61%) and times are for that simulator layout and take; re-measure on your own recording.
