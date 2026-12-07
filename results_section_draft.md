# Results

## Recall under false-positive and latency budgets

Across the 1,680 high-altitude frames from M0601 and M0701, fixed tiled inference at 640 produced higher pooled recall than full-frame inference at 960 at all 17 false-positive ceilings evaluated. Recall was measured for vehicles with square-root bounding-box area from 16 to less than 24 pixels, using a matching IoU of 0.50. At the ceiling of 10 false positives per frame (FP/frame), tiled inference recovered 25.82% of these vehicles versus 21.42% for full-frame 960, a difference of 4.41 percentage points (pp) calculated from unrounded values. The achieved false-positive rates were 9.983 and 9.971 FP/frame, respectively. Tiling took 14.66 ms/frame, compared with 11.60 ms/frame for full-frame 960 (Table 1).

With the same YOLO26n checkpoint, full-frame inference at 1152 took 14.73 ms/frame, within 0.49% of tiled 640 on these two videos. It yielded higher pooled recall point estimates at all 17 false-positive ceilings. Near 10 FP/frame, full-frame 1152 reached 26.95% recall at 9.992 FP/frame, giving a gain of 1.12 pp over tiling. The 95% paired temporal-block interval for this difference was −0.19 to +2.56 pp using 32-frame blocks. It excluded zero with 16-frame blocks and included zero with both 32- and 64-frame blocks. The pooled estimates therefore show a reversal in the observed ranking, with uncertainty about the magnitude and direction of the difference at the primary operating point.

**Table 1.** Small-vehicle recall, achieved false positives, and end-to-end latency at selected operating points. Latency is the median of three repeated timings within each evaluation. Confidence thresholds were selected from the evaluation sweeps.

| Evaluation | Inference configuration | Recall (%) | Achieved FP/frame | Median latency (ms/frame) |
|---|---|---:|---:|---:|
| M0601 + M0701, ceiling 10 FP/frame | Full-frame 960 | 21.42 | 9.971 | 11.60 |
| M0601 + M0701, ceiling 10 FP/frame | Fixed tiled 640 | 25.82 | 9.983 | 14.66 |
| M0601 + M0701, ceiling 10 FP/frame | Full-frame 1152 | 26.95 | 9.992 | 14.73 |
| M0501, ceiling 2 FP/frame | Full-frame 960 | 71.96 | 1.960 | 12.63 |
| M0501, ceiling 2 FP/frame | Fixed tiled 640 | 70.06 | 1.991 | 15.45 |
| M0501, ceiling 2 FP/frame | Full-frame 1056 | 75.88 | 1.960 | 15.03 |

At operating points selected separately for each sequence near 10 FP/frame, full-frame 1152 gained 2.39 pp over tiling on M0601 (95% interval 0.56 to 4.34 pp) and 2.39 pp on M0701 (0.99 to 3.87 pp). The per-sequence estimates use different confidence thresholds from the pooled estimate. The bootstrap intervals quantify temporal sampling uncertainty within the evaluated videos, conditional on the selected thresholds.

M0501 provided an additional within-dataset evaluation on 352 frames held out from training and checkpoint selection. Timing on M0202 selected the full-frame size of 1056 for this comparison. Near 2 FP/frame, full-frame 1056 recovered 75.88% of the target-size vehicles and fixed tiled 640 recovered 70.06%, a difference of 5.82 pp (95% interval 3.41 to 9.18 pp). Their achieved false-positive rates were 1.960 and 1.991 FP/frame, respectively. Full-frame 1056 ran at 15.03 ms/frame versus 15.45 ms/frame for tiling, a gap of 2.68%. This comparison uses a lower false-positive ceiling than the official pooled comparison.

## Effect of the SAHI merge configuration

To isolate post-processing effects, we applied four merge settings to identical pre-merge detections from the 1,680 official high-altitude frames. At overlap threshold 0.50 and a cap of 300 detections per frame, GREEDYNMM with intersection over smaller area (IoS) gave 4.76% AP50–95. Keeping GREEDYNMM and switching to intersection over union (IoU) increased AP50–95 to 20.24%. Keeping IoS and switching to non-maximum suppression (NMS) yielded 20.51%. NMS with IoU reached 20.87% (Table 2). Either individual change recovered most of the difference between GREEDYNMM/IoS and NMS/IoU. Increasing the cap to 600 changed AP50–95 by less than 0.12 pp in each setting.

**Table 2.** Controlled SAHI merge ablation on the pooled high-altitude split. Each cell reports AP50–95 (%) at a 300-detection cap.

| Merge algorithm | IoS | IoU |
|---|---:|---:|
| GREEDYNMM | 4.76 | 20.24 |
| NMS | 20.51 | 20.87 |

In the separate SAHI timing comparison on these frames, the NMS/IoU configuration achieved 20.87% AP50–95 at 87.99 ms/frame, versus 20.26% at 16.03 ms/frame for full-frame 1152. The SAHI configuration gained 0.61 pp in AP50–95 and took about 5.49 times as long.

## Baseline failure analysis

At confidence 0.25, full-frame YOLO26n at 640 recovered 77.52% of 16 to less than 24 px vehicles at low altitude, 69.15% at medium altitude, and 5.94% at high altitude. The corresponding ground-truth counts were 17,699, 41,708, and 72,947. Lowering the threshold to 0.001 increased high-altitude recall to 25.29%, while false positives rose from 6.32 to 189.85 per frame. Among the 54,496 vehicles in this size band that remained unmatched, 42,810 (78.56%) had no retained prediction with IoU of at least 0.30. This breakdown is conditional on the saved predictions and their detection cap.

The exploratory zoom-out run reduced high-altitude AP50–95 from 11.61% to 7.24% under the training evaluation protocol. The result describes the tested 0.70× recipe at seed 42.

---

**Draft integration note.** The recall and latency figure supports Table 1, and the paired interval figure supports the pooled and sequence-level uncertainty estimates. Insert final figure references after the figures are assembled. Values can be traced to the [figure data package](paper_figures/uavdt_m_paper_figure_data.zip).
