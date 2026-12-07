# UAVDT-M paper deliverables checklist

## Completed experiments

- [x] Train 20-epoch YOLO11n and YOLO26n baselines on the low-altitude source split. Keep checkpoints, configs, split manifests, and training metrics.
- [x] Reproduce checkpoint AP by altitude and separately for M0601 and M0701.
- [x] Analyze recall by vehicle size and frame density. Save the finer size breakdown and annotated examples.
- [x] Analyze confidence thresholds and localization misses for 16–<24 px vehicles.
- [x] Compare full-frame 640 and 960 using the same YOLO26n checkpoint.
- [x] Run targeted zoom-out augmentation and document the single-seed regression.
- [x] Compare fixed tiled 640 with full-frame 640 and 960 using one scorer. Report AP, recall, and end-to-end runtime.

## Remaining experiments

- [ ] Run a finer confidence sweep between 2 and 10 false positives per frame. Report recall, actual achieved false positives per frame, and thresholds for pooled high altitude, M0601, and M0701.
- [ ] Evaluate standard SAHI on the same frames and checkpoint with the same scorer.
- [ ] Add a full-frame baseline whose latency is close to tiled 640. Repeat timings and include cropping, tile passes, and merging.
- [ ] Freeze the settings and validate on independent sequences or a second benchmark.

## Novelty and claims

- [ ] Compare the scope against SAHI, adaptive slicing, and prior tiling-versus-resolution studies.
- [ ] Establish when tiling helps by vehicle size and altitude under comparable false-positive and latency budgets. State which findings repeat on independent data.
- [ ] If pursuing a method contribution, define a selective-tiling trigger and calibrate it on separate validation data. Compare with always tiling, full-frame inference, and a simple budget-matched policy. Look for comparable recall at lower latency or higher recall at comparable latency.

## Paper and reproducibility

- [ ] Prepare the main results table with AP50, AP50–95, size-specific recall, actual false positives per frame, and latency.
- [ ] Prepare final figures for recall by vehicle size, recall versus false positives, recall versus latency, and representative detections and misses.
- [ ] Document the negative augmentation result, differences between scorers, the two-sequence high-altitude test set, and generalization limits.
- [ ] Package notebooks, split manifests, checkpoint identifiers, configs, scoring code, raw metric tables, and run instructions.
- [ ] Complete the manuscript, references, and venue formatting.

**Next:** Run the finer confidence sweep, then the latency-matched comparison. Use those results to decide whether to pursue selective tiling or focus the paper on the empirical analysis.
