# Whiteout frame budget at the developer's display resolution: 2026-11-29

These are the same method and build as `report.md` (the unminified `build/`, served by `vite preview` on a free port, Chrome 158 headless,
`apple metal-3` with `timestamp-query`, the same flags). The only change is the viewport: **1512×982 CSS px at
`deviceScaleFactor: 2`**, the logical size of the 3024×1964 Retina panel. Headless rAF is locked to 60 Hz. The scripts are
`scripts-native/views-native.mjs` and `scripts-native/walk-native.mjs`, which are copies of `scripts/views.mjs` and `scripts/walk.mjs` with
only the viewport, output folder, view list and extra size fields changed. The raw data is in `views-native/` and `walks-native/`. Runs:
`views-native-run.log`, `walks-native.log`.

## What the engine actually renders at DPR 2

The engine sets the pixel ratio to `min(devicePixelRatio, QUALITY[tier].maxPixelRatio)`. The caps are medium 1, high 1.5 and ultra 2. The scene
pass then applies `resolutionScale` (medium 0.85) × `adaptiveScale`.

| tier | DPR | `getPixelRatio()` | `getDrawingBufferSize` | scene pass target (scale) | adaptive scale | pixels vs 1080p (2.07 M) |
|---|---|---|---|---|---|---|
| medium | 2 | 1 | 1512×982 | 1285×834 (0.85) | 1 (auto off) | 0.72× buffer (1080p medium scene pass: 1632×918) |
| **high** | 2 | **1.5** | **2268×1473** | 2268×1473 (1) | 1 (auto off) | **1.61×** |
| ultra | 2 | 2 | 3024×1964 | 3024×1964 (1) | 1 (auto off) | 2.86× |
| (1080p run, all tiers) | 1 | 1 | 1920×1080 | medium 1632×918, high 1920×1080 | 1 | 1× |

- The adaptive resolution (`AutoQuality`, which lowers `pipeline.adaptiveScale` to as low as 0.6 after 1 s of GPU-bound frames over 20 ms)
  is **disabled under `?debug=1`** unless `&autoQualitySample=1` is set (`options.enabled()` was `false` in every run).
  Every number here is therefore at a scale of 1. In the developer's normal (non-debug) play, with `qualityAuto` on, the engine would drop the scale
  when this load persists. That was not measured.
- So the developer's "~2.9× pixels" applies only at ultra. High renders 1.61× the 1080p pixels, and medium renders fewer than at 1080p.

## (a) Frame budget, native vs 1080p (stepped frames after the view settled; live rAF over 3 s)

The columns are as in `report.md` § (a). GPU after submit = serial (CPU + GPU wait) − serial CPU, median of 30. The 1080p values come from `report.md`.

| tier | view | region | CPU in frame() traced, native / 1080p | of it render(), native / 1080p | serial CPU, native / 1080p | **GPU after submit, native / 1080p** | serial CPU + GPU, native / 1080p | GPU timestamp pass sum, native / 1080p | draws, native / 1080p | triangles, native / 1080p | **live 3 s rAF median / max, native** | 1080p | frames > 33.3 ms in the 3 s, native |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | spawn | A | 3.02 / 3.18 | 2.53 / 2.72 | 3.5 / 3.5 | 4.6 / 5.3 | 8.1 / 8.8 | 42.0 / 54.3 | 366 / 376 | 1.43 M / 1.48 M | 16.7 / 16.8 | 16.7 / 16.8 | 0 |
| medium | pocket-tarn | C | 3.76 / 3.28 | 3.20 / 2.80 | 3.8 / 3.9 | 4.0 / 5.1 | 7.8 / 9.0 | 32.8 / 47.0 | 405 / 410 | 1.75 M / 1.77 M | 16.7 / 16.8 | 16.7 / 16.8 | 0 |
| medium | pass-throat | pass-x1 | 5.13 / 2.86 | 4.12 / 2.36 | 5.8 / 3.6 | 5.8 / 5.1 | 11.6 / 8.7 | 90.1 / 45.1 | 303 / 346 | 1.53 M / 1.61 M | 16.7 / 16.8 | 16.7 / 16.8 | 0 |
| medium | sightline-crown | none | 4.14 / 1.96 | 3.27 / 1.56 | 4.9 / 2.7 | 7.6 / 4.5 | 12.5 / 7.2 | 98.2 / 46.9 | 236 / 242 | 1.27 M / 1.25 M | 16.7 / 16.8 | 16.7 / 16.8 | 0 |
| high | spawn | A | 23.19 / 5.67 | 22.14 / 5.16 | 8.1 / 4.5 | **19.3** / 7.4 | 27.4 / 11.9 | 293.2 / 83.6 | 398 / 406 | 1.66 M / 1.73 M | **33.3 / 33.5** | 16.7 / 16.8 | 33 |
| high | pocket-tarn | C | 19.21 / 5.84 | 18.05 / 5.25 | 10.0 / 5.8 | **17.1** / 7.2 | 27.1 / 13.0 | 290.6 / 79.0 | 463 / 468 | 2.48 M / 2.55 M | 16.7 / 33.5 | 16.7 / 16.8 | 39 |
| high | pass-throat | pass-x1 | 18.12 / 6.56 | 16.94 / 5.98 | 9.1 / 5.4 | **17.9** / 7.9 | 27.0 / 13.3 | 256.3 / 103.4 | 406 / 433 | 2.16 M / 2.22 M | 16.7 / 33.4 | 16.7 / 16.8 | 26 |
| high | sightline-crown | none | 20.22 / 6.02 | 19.12 / 5.51 | 6.8 / 3.8 | **20.9** / 7.4 | 27.7 / 11.2 | 309.7 / 98.2 | 287 / 291 | 1.76 M / 1.72 M | 16.7 / 33.4 | 16.7 / 16.8 | 33 |
| ultra | spawn | A | 35.82 / — | 34.68 / — | 9.2 / — | **39.5** / — | 48.7 / — | 479.1 / — | 501 / — | 2.32 M / — | **83.3 / 100.1** | not run | 38 |
| ultra | pocket-tarn | C | 31.90 / — | 30.68 / — | 11.6 / — | **27.9** / — | 39.5 / — | 429.8 / — | 583 / — | 3.34 M / — | 33.4 / 50.1 | not run | 66 |
| ultra | pass-throat | pass-x1 | 40.72 / — | 39.70 / — | 8.2 / — | **38.0** / — | 46.2 / — | 597.3 / — | 534 / — | 3.02 M / — | 33.4 / 50.1 | not run | 73 |
| ultra | sightline-crown | none | 36.11 / — | 35.37 / — | 4.4 / — | **36.8** / — | 41.2 / — | 519.3 / — | 373 / — | 2.40 M / — | 49.9 / 50.1 | not run | 67 |

- Pipelined ms/frame (120 untraced frames back to back), native: medium 3.2–5.3, high 21.0–25.2, ultra 37.5–49.6
  (1080p: medium 3.7–4.3, high 5.7–6.9).
- **Read "CPU in frame() traced" at high and ultra with care.** Those 120 frames run back to back, and from about the third frame
  `render()` blocks on GPU backpressure, so the column turns into GPU time. The serial CPU column, measured with the GPU idle before every frame, is the
  CPU cost: 6.8–10.0 ms at high and 4.4–11.6 ms at ultra. It is higher than at 1080p (3.8–5.8 ms). At 1080p the two columns
  agreed.
- The four views are spawn, The Throat, Tarn Basin and Crown Rocks (the sightline over no region, where everything draws). Larch Shelf was dropped to keep four views.
  Per-view screenshots: `views-native/<tier>-<view>.png`. Medium was the cold first context, and high and ultra were warm contexts in the same browser.
- **GPU after submit passes 16.7 ms at every high view (17.1–20.9 ms, 2.3–2.6× the 1080p 7.2–7.9 ms) and at every
  ultra view (27.9–39.5 ms).** Medium stays at 4.0–7.6 ms. A whole serialised frame at high is 27.0–27.7 ms. Live at high,
  one view sits at a 33.3 ms median (every other vsync) and the rest alternate: 26–39 of about 180 frames in 3 s missed a vsync.
- The GPU timestamp pass sums are listed as measured. As in `report.md`, they are not additive wall time on this Mac.

## (b) 90 s live walk at high, route A2 (same as `w2`)

The walk ran from the spawn in Alder Ford (A) through The Throat (pass-x1) and Weir Hollow (B), across the no-region gap, into Fir Gap (pass-x3). It covered 534 m in 90 s, reached waypoint 8/12
and did not stick. It was the only page in a fresh browser, with no CDP trace (like `w2`), the engine trace on, and a 33.3 ms long-frame floor.
At the end of the walk the render size was DPR 2, pixel ratio 1.5, buffer 2268×1473, scene pass 2268×1473 at scale 1, and adaptive scale 1 (auto off).

| walk | frames | median | p99 | max | **> 33.3 ms** | of it 33.3–49.8 | **≥ 50 ms** | of it ≥ 100 ms | engine long frames (render / outside frame) |
|---|---|---|---|---|---|---|---|---|---|
| **nw2-high-nocdp, 1512×982 @2** | 4026 | 16.7 | 33.4 | 116.7 | **1014** | 999 | **15** | 3 | 124 (79 / 45) |
| w2-high-nocdp, 1920×1080 @1 | 5190 | 16.7 | 33.4 | 83.3 | 146 | 128 | 18 | 0 | 54 |

- Frames over 33.3 ms per 10 s, native: 105, 59, 32, 73, 77, 104, 162, 208, 194. At 1080p the same route gave 0 in each of the first
  70 s, then 4 and 142. At native resolution the missed vsyncs run through the whole walk, not just the dense Weir Hollow exit and Fir Gap stretch.
  25 % of intervals were longer than 33.3 ms. The walk produced 4026 frames in 90 s, against 5400 at 60 Hz, so about 25 % of vsyncs showed no new frame.
- Frames of 50 ms or more are no more common than at 1080p (15 vs 18; both counted from the rAF intervals with the same ≥ 49.9 ms
  rule). However, the three worst frames are longer (100–117 ms vs a max of 83 ms).

Top 3 slow frames (rAF interval, matched to the engine trace's long frame within 15 ms):

| # | at | rAF interval | position (x, z) | engine trace | cause |
|---|---|---|---|---|---|
| 1 | 63.3 s | 116.7 ms | 378, 947 (Weir Hollow, B) | frame 3766: interval 124.5, `frame()` 120.0, `render` 116.3 ms; 451 draws, 2.08 M tris, +0 geometries, +0 programs; `ScatterRuntime.update` 2.3 ms (grow birch-river 0.6) | render 116 ms, with no new geometry or program |
| 2 | 69.2 s | 116.7 ms | 413, 949 (Weir Hollow, B) | frame 3995: interval 117.0, `frame()` 105.5, `render` 103.3 ms; 523 draws, 2.45 M tris, +0 / +0; scatter cells spruce-1/-2, grow willow-water 0.6 ms | render 103 ms, with no new geometry or program |
| 3 | 81.8 s | 100.0 ms | 485, 962 (leaving B into the no-region gap) | frame 4442: interval 73.5, `frame()` 14.4, `render` 12.0 ms; 512 draws; script `update` (three.js rAF callback) 15 ms | outside frame 59 ms: time spent outside `frame()`, not in JS of the engine |

- None of the top three adds geometries or programs. The two worst are `render()` CPU time of 103–116 ms at ordinary draw counts.
  This is consistent with `render()` blocking on a GPU queue that is already over budget, but it was not confirmed, because there was no CDP trace in this run. The
  next-worst frames (73 ms at 34.1 s, `render` 62 ms; 70 ms at 76.8 s, `render` +3 geometries 54 ms) match the 1080p
  render-spike class.

## Not covered

- The adaptive resolution at native size (`&autoQualitySample=1`, or a non-debug URL) was not run, so it is unknown how far
  `adaptiveScale` would drop at high and whether that removes the missed vsyncs.
- No CDP trace was taken for the native walk, so the cause of the 100+ ms `render()` frames (GPU wait vs CPU) is inferred and not measured.
- Real Chrome on the panel runs rAF at the panel's refresh rate (ProMotion up to 120 Hz), not the 60 Hz locked here.
