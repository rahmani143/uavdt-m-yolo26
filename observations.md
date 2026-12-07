# UAVDT-M experiment observations

This record follows the completed experiments in order. AP and recall are percentages. Differences between percentages are reported in percentage points (pp). Small-object size is the square root of the ground-truth box area in original-image pixels. FP/frame counts false-positive vehicle detections across all vehicle sizes, even when recall is reported for a single size band.

## 1. Source-only dataset and training baselines

- Trained YOLO11n and YOLO26n on nine labeled low-altitude videos, with low-altitude video `M0202` reserved for checkpoint selection. Both 20-epoch runs used seed 42, input size 640, global batch size 16, and two Tesla T4 GPUs.
- The held-out test set has 6,987 low-, 7,925 medium-, and 1,680 high-altitude frames. The high-altitude split contains `M0601` (372 frames) and `M0701` (1,308 frames).
- The original-label audit found that 41.99% of boxes in the ten-sequence source pool, which includes the validation sequence, and 94.49% of high-altitude test boxes were below 32² px² in area.
- The three-epoch pilots established the altitude gap. High-altitude AP50–95 rose from 4.45% to 8.46% for YOLO11n and from 8.69% to 11.61% for YOLO26n between the pilot and the 20-epoch experiment. Both 20-epoch runs evaluated the checkpoint selected on source validation. Peak validation AP50–95 occurred at epoch 6 for YOLO11n and epoch 3 for YOLO26n.
- Measured 20-epoch training time was 22 min 51 sec for YOLO11n and 26 min 20 sec for YOLO26n. Each model was run once at seed 42.

| Test split | YOLO11n AP50 | YOLO11n AP50–95 | YOLO26n AP50 | YOLO26n AP50–95 |
|---|---:|---:|---:|---:|
| Low | 74.25 | 44.96 | 77.80 | 48.43 |
| Medium | 58.64 | 27.13 | 60.95 | 28.07 |
| High | 18.00 | 8.46 | 25.40 | 11.61 |
| M0601 | 5.55 | 1.79 | 19.31 | 6.47 |
| M0701 | 19.01 | 9.01 | 26.55 | 12.31 |

Sources: [YOLO11n 20-epoch archive](phase_1/yolo11n/yolo11n_source_20epoch_train_20261206_022642_437208_results.zip), [YOLO26n 20-epoch archive](phase_1/yolo26n/yolo26n_source_20epoch_train_20261206_023025_999499_results.zip).

## 2. Checkpoint reproduction, scene density, and detection cap

- All ten AP evaluations reproduced the original reported precision. The archive includes prediction JSONs, metrics, split manifests, and three annotated previews. The notebook measured 13 min 34 sec through the start of packaging on one Tesla T4.
- Median labeled vehicle counts per frame were 12 at low altitude, 17 at medium altitude, 30 on M0601, and 73 on M0701. High-altitude frames were generally denser, but M0601 had lower AP than the denser M0701 for both models. Labeled count alone does not explain the sequence difference.
- At confidence ≥0.25 and matching IoU ≥0.50, YOLO26n recall for boxes below 32² px² fell from 70.2% at low altitude to 12.9% at high altitude. For boxes between 32² and 96² px², recall was 86.4% and 86.7%, respectively.
- Among small boxes in frames with 20–49 vehicles, YOLO26n recall was 39.8% at medium altitude and 23.0% at high altitude. Within that broad size bin, residual differences in object sizes and scenes remain possible.
- YOLO26n had more than 300 saved predictions on 491 high-altitude frames, all from M0701. Comparing the top 300 with up to 600 predictions from the same pass produced zero additional recall at confidence 0.25. This finding applies to that operating point and cap check.

Source: [checkpoint analysis archive](phase_1/check_point/results.zip).

## 3. Finer vehicle-size analysis

| Size | YOLO11n low | YOLO11n medium | YOLO11n high | YOLO26n low | YOLO26n medium | YOLO26n high |
|---|---:|---:|---:|---:|---:|---:|
| 8–<16 px | 37.2 | 27.1 | 0.2 | 34.0 | 18.8 | 1.6 |
| 16–<24 px | 77.0 | 56.3 | 2.9 | 77.5 | 69.1 | 5.9 |
| 24–<32 px | 73.9 | 65.9 | 45.8 | 79.9 | 74.9 | 62.4 |

- The <8 px group had only seven vehicles, all at medium altitude.
- The largest low-to-high drop among these bands was 16–<24 px for both models. For YOLO26n it was 71.6 pp. This became the focus of later operating-point comparisons.
- Within the 20–49 vehicles/frame group and the 16–<24 px size band, YOLO26n recall was 84.5%, 64.5%, and 4.8% at low, medium, and high altitude. M0601 contributed 3,677 of 3,750 high-altitude objects in that group. The matched-density result mostly describes that sequence.
- Re-scoring the saved predictions reproduced the checkpoint totals to within one matched vehicle per checked pooled group.

Sources: [size analysis CSV](phase_1/check_point/fine_size_recall.csv), [size analysis plot](phase_1/check_point/fine_size_recall.png).

## 4. Confidence and localization analysis

| High-altitude subset | Vehicles, 16–<24 px | Recall at 0.25 | Recall at 0.001 |
|---|---:|---:|---:|
| M0601 | 3,926 | 3.46 | 29.70 |
| M0701 | 69,021 | 6.08 | 25.04 |
| Combined | 72,947 | 5.94 | 25.29 |

- Lowering the confidence threshold from 0.25 to 0.001 raised pooled recall by 19.35 pp and raised false positives from 6.32 to 189.85 per frame. All-vehicle precision fell from 62.47% to 10.41%.
- Of 54,496 remaining misses, 42,810 had best saved overlap below IoU 0.30, 11,662 had IoU 0.30–<0.50, and 24 had a candidate at IoU ≥0.50 that remained unmatched under one-to-one matching.
- The breakdown uses the top 300 saved detections per frame. It describes these retained predictions and does not establish why a candidate was absent.

Sources: [confidence sweep CSV](phase_1/check_point/yolo26n_confidence_sweep.csv), [miss breakdown CSV](phase_1/check_point/yolo26n_miss_breakdown.csv), [confidence sweep plot](phase_1/check_point/yolo26n_confidence_sweep.png).

## 5. Full-frame resolution comparison

- With the same YOLO26n checkpoint and the Ultralytics validator, going from 640 to 960 raised AP50–95 from 48.43% to 52.74% at low altitude, 28.07% to 36.20% at medium altitude, and 11.61% to 19.38% at high altitude.
- High-altitude AP50–95 also improved on both sequences, from 6.47% to 13.06% on M0601 and from 12.31% to 20.00% on M0701.
- At the 10 FP/frame ceiling, pooled high-altitude 16–<24 px recall improved from 7.35% to 19.70%. The actual rates were 8.05 and 8.80 FP/frame, respectively, with the original coarse threshold grid.
- Mean prediction time increased from 10.12 to 12.79 ms/frame on one Tesla T4 at batch size eight, about 26%.

Source: [full-frame resolution comparison archive](phase_1/yolo26n/960x640/results.zip).

## 6. Targeted scale augmentation

- Ran 20 epochs at 640 using seed 42. A fixed 0.70× zoom-out replaced 1,668 of 7,366 source-training frames (22.6%). Candidate frames were chosen using source labels. Training took 27 min 18 sec on two Tesla T4s.
- High-altitude AP50–95 fell from 11.61% to 7.24%. It fell from 6.47% to 1.90% on M0601 and from 12.31% to 7.74% on M0701. Low-altitude AP50–95 also fell from 48.43% to 44.94%.
- At a ceiling of 10 FP/frame, pooled recall for 16–<24 px vehicles fell from 7.35% to 2.11%. Both high-altitude sequences regressed.
- This is a negative result for one recipe and one seed. The intervention jointly changed apparent vehicle scale, resampling, and padding.

Source: [targeted augmentation archive](phase_1/target-aug-640/results.zip).

## 7. Fixed tiled inference

- Tested two overlapping, full-height crops per 1024 × 540 frame. Each crop was 640 pixels wide, with 256 pixels of overlap. Boxes were mapped back to the frame, merged with NMS at IoU 0.50, and capped at 300 detections.
- Under the shared scorer, high-altitude AP50–95 was 10.19%, 17.54%, and 18.67% for full 640, full 960, and tiled 640, respectively. Tiling led full 960 on M0601 (13.10% vs. 12.02%) and M0701 (19.21% vs. 18.09%).
- In the coarse sweep, tiled 640 led full 960 by 5.66 pp of recall at the 10 FP/frame ceiling, but the actual rates differed (9.74 vs. 8.80). Full 960 was slightly ahead at the 5 FP/frame ceiling. These results motivated the finer sweep.
- Mean end-to-end time was 10.52, 12.95, and 14.69 ms/frame, respectively. Use shared-scorer AP for within-run comparisons. Earlier AP used the Ultralytics validator.

Source: [fixed tiled inference archive](phase_1/tiled/results.zip).

## 8. Fine confidence sweep

The sweep evaluated 1,000 confidence thresholds from 0.001 to 1.000 and 17 FP/frame ceilings from 2 to 10 in half-step increments. AP matched the fixed-tile run. The table focuses on high-altitude recall for 16–<24 px vehicles.

| FP/frame ceiling | Full 640 recall | Full 960 recall | Tiled 640 recall | Actual FP/frame, full 960 | Actual FP/frame, tiled 640 | Tiled gain over full 960 |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 1.46 | 4.74 | 5.19 | 1.995 | 1.979 | +0.45 pp |
| 5 | 4.75 | 13.02 | 14.09 | 4.983 | 4.988 | +1.06 pp |
| 8 | 7.30 | 18.52 | 21.53 | 7.998 | 7.988 | +3.00 pp |
| 10 | 8.65 | 21.42 | 25.82 | 9.971 | 9.983 | +4.41 pp |

- Tiled 640 led full 960 at all 17 pooled operating points. Both achieved FP rates were within 0.10 FP/frame of one another at every pooled comparison.
- At the ceiling of 10, tiling gained 4.94 pp on M0601 and 3.39 pp on M0701. At the ceiling of 2, M0601 favored full 960 by 1.32 pp. The pooled and per-sequence curves select operating points separately. These thresholds describe test-set behavior and are not deployment calibration.
- Mean end-to-end time across all test frames was 9.65 ms/frame for full 640, 12.78 for full 960, and 14.15 for tiled 640. Tiling was about 10.7% slower than full 960 in this run.

Source: [fine confidence sweep archive](phase_1/finer_sweep/results.zip).

## 9. Latency-matched full-frame baseline

- Timing on source-validation video M0202 selected full-frame 1152 before test scoring. On the official high-altitude subset, three timing repeats gave median end-to-end times of 14.73 ms/frame for full-frame 1152 and 14.66 for tiled 640, a 0.49% gap.
- Full-frame 1152 led tiled 640 at all 17 false-positive ceilings, both pooled and on each official high-altitude video. At approximately 10 FP/frame, recall for 16–<24 px vehicles was 26.95% versus 25.82%. AP50–95 was 20.26% versus 18.67%.
- Across all test frames, the single-pass timing gap was 5.37% (15.85 vs. 15.04 ms/frame), above the predefined 5% tolerance. The near-equal-latency result applies to the high-altitude subset.

Source: [latency comparison archive](phase_1/latency_check/results.zip).

## 10. Standard SAHI baseline and diagnostic

- SAHI 0.14.2 used 512 × 512 slices with 20% overlap, a full-image pass, and GREEDYNMM/IoS at 0.50. It reached 4.76% high-altitude AP50–95 and 3.54% recall for 16–<24 px vehicles at ≤10 FP/frame. Median high-altitude processing time was 116.27 ms/frame over three repeats, versus 16.28 for full-frame 1152 in that run.
- On 160 diagnostic frames, the full-image adapter had different detection counts from direct YOLO26n on every frame. On the 128 high-altitude diagnostic frames, however, full-image AP50–95 was similar (9.71% vs. 9.55%).
- On those same 128 frames and identical pre-merge candidates, replacing GREEDYNMM/IoS with NMS/IoU raised AP50–95 from 4.76% to 20.18% and recall near 10 FP/frame from 5.28% to 28.94%. The selected combination changed both the algorithm and the overlap metric.

Sources: [SAHI baseline archive](phase_1/sahi/results.zip), [SAHI diagnostic archive](phase_1/sahi/diag/results.zip).

## 11. Full-test SAHI merge comparison

- The NMS/IoU gain held on the original full test split. On high-altitude frames it raised AP50–95 from 4.76% to 20.87% and recall at ≤10 FP/frame from 3.54% to 26.87%. Median latency fell from 116.11 to 87.99 ms/frame.
- Against full-frame 1152, SAHI NMS/IoU gained 0.61 pp AP50–95 and led at 15 of 17 pooled FP ceilings. At ≤10 FP/frame, full-frame 1152 had slightly higher recall (26.95% vs. 26.87%) and took 16.03 ms/frame, making SAHI 5.49× slower in that run.
- The diagnostic sample used to choose NMS/IoU came from the same official test split. This run extends the sample comparison to the full split.

Source: [full-test merge comparison archive](phase_1/sahi/merge_comp/results.zip).

## 12. Controlled 2×2 merge ablation

All four settings used identical cached pre-merge candidates from the 1,680 official high-altitude frames.

| Algorithm | Overlap metric | AP50–95, cap 300 | AP50–95, cap 600 |
|---|---|---:|---:|
| GREEDYNMM | IoS | 4.76% | 4.76% |
| GREEDYNMM | IoU | 20.24% | 20.35% |
| NMS | IoS | 20.51% | 20.51% |
| NMS | IoU | 20.87% | 20.99% |

- Changing either component of GREEDYNMM/IoS recovered most of the AP loss. This indicates an interaction at the tested threshold of 0.50. Increasing the cap to 600 left the result intact.
- The preferred merger varied by sequence. GREEDYNMM/IoU had the highest AP50–95 on M0601 (17.43%). NMS/IoU led on M0701 (21.55%) and on the pooled subset (20.87% at cap 300).

Source: [2×2 ablation archive](phase_1/phase_2/2x2_ablation/results.zip).

## 13. M0501 held-out video check

M0501 has 352 frames and 4,583 annotated vehicles. It is a separate high-altitude video within UAVDT-M's original training partition and was assigned to the unlabeled adaptation pool in the project split. Interpret it as held out only if it was unused in training, adaptation, checkpoint selection, and tuning.

| Mode | AP50–95 | 16–<24 px recall at ≤10 FP/frame | Actual FP/frame | Median ms/frame |
|---|---:|---:|---:|---:|
| Full-frame 960 | 20.92% | 80.12% | 9.35 | 11.93 |
| Full-frame 1152 | 21.11% | 80.34% | 8.73 | 16.95 |
| Fixed tiled 640 | 18.93% | 77.55% | 8.82 | 14.81 |
| SAHI NMS/IoU | 20.62% | 80.43% | 9.81 | 76.27 |

- Full-frame 960 led tiled 640 at all 17 shared ceilings and was 19.5% faster. Near 2 FP/frame, where rates closely matched, recall was 71.96% at 1.96 FP/frame versus 70.06% at 1.99 FP/frame. The tiled advantage observed over 960 on the official high-altitude split did not carry over to M0501.
- Full-frame 1152 was 14.4% slower than tiled 640, outside the 5% tolerance. This run documents transfer of the fixed settings and provides a separate speed–accuracy result. A latency-matched comparison on M0501 remains open.
- The within-benchmark evidence supports a sequence-dependent trade-off. Cross-dataset validation remains open.

Source: [M0501 results archive](phase_1/phase_2/results.zip).

## 14. M0501 latency match and three-video crowding audit

- Timing on M0202 selected full-frame 1056 before M0501 scoring. On M0501, the median of three repeats was 15.03 ms/frame for full-frame 1056 and 15.45 for tiled 640. Full-frame 1056 was 2.68% faster, within the predefined 5% tolerance.
- Full-frame 1056 reached 21.63% AP50–95 versus 18.93% for tiled 640. It led at all 17 shared FP ceilings. Eight comparisons were within 0.10 FP/frame. Near 2 FP/frame, recall for 16–<24 px vehicles was 75.88% at 1.96 FP/frame versus 70.06% at 1.99 FP/frame. At the ceiling of 10, recall was 81.47% versus 77.55%, with actual rates of 8.03 versus 8.82 FP/frame.
- Median labeled vehicles per frame were 13 on M0501, 30 on M0601, and 73 on M0701. Among 16–<24 px vehicles, the shares with another vehicle center within 32 px were 32.1%, 89.9%, and 86.6%, respectively. Median object size was 17.32, 16.43, and 18.73 px, respectively.
- The earlier 1152-versus-tiled latency mismatch on M0501 was resolved by selecting 1056 on separate timing data. The crowding audit establishes a sequence difference. It does not isolate the cause of the accuracy ranking.

Source: [M0501 latency and crowding archive](phase_1/phase_2/510/results.zip).

## Evidence still needed for the paper

- If claiming equal-latency performance across the full official test set, verify it with repeated all-frame timing. The M0501 latency match has been established separately.
- If claiming broader generalization, confirm the frozen protocol on an independent benchmark. Report M0501 separately as a within-UAVDT-M video check.
- Consolidate the final comparisons under the shared scorer and report actual FP rates, repeat timings, and video-level limitations. Preserve the single-seed augmentation result as exploratory unless it is replicated.

See [checklist.md](checklist.md) for the paper deliverables.
