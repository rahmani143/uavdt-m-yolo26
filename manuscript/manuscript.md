# Full-Frame and Tiled Inference for Small-Vehicle Detection Under UAV Altitude Shift

**Authors and affiliations to be confirmed**

## Abstract

Overlapping tiles can improve small-object recall in aerial video, but their value depends on the resolution and cost of the full-frame baseline. We evaluate a fixed YOLO26n checkpoint trained on low-altitude UAVDT-M video and compare tiled and full-frame inference on 1,680 high-altitude frames across 17 false-positive ceilings. At approximately 10 false positives per frame, recall for 16 to less than 24 px vehicles was 21.42% for full-frame 960 and 25.82% for tiled 640. Full-frame 1152 reached 26.95% at comparable measured latency (14.73 versus 14.66 ms/frame). Its recall advantage over tiling was 1.12 percentage points (95% paired temporal-block interval −0.19 to +2.56). On a separate UAVDT-M video, latency-matched full-frame 1056 led tiling by 5.82 points near 2 false positives per frame. In a controlled SAHI ablation using identical pre-merge predictions, AP50–95 ranged from 4.76% to 20.87% across four merge configurations. The measured ranking depends on the full-frame baseline, the operating point, and the merge configuration.

**Keywords** UAVDT, aerial vehicle detection, altitude shift, tiled inference, SAHI, latency, temporal bootstrap

## 1. Introduction

Increasing altitude can reduce vehicles to a small footprint in the image. A detector trained on low-altitude data may consequently miss high-altitude vehicles even when the evaluation is restricted to a narrow range of target sizes. UAVDT provides aerial video and attributes such as flying altitude, camera view, and occlusion [1]. Its consecutive frames allow operating-point comparisons over video, where repeated observations of the same scene also create temporal dependence.

Tiled inference preserves more pixels per object by processing overlapping crops. It also incurs additional detector passes and duplicate suppression. Increasing full-frame input resolution can serve a similar purpose while preserving whole-image context. A comparison with a cheaper full-frame baseline can therefore overstate the benefit of tiling at a fixed time budget. For a detector threshold selected to limit false alarms, average precision alone also leaves the achieved recall at the intended operating point unspecified.

We study these trade-offs with one source-trained detector. Our contributions are an inference-only comparison at similar measured latency and false-positive rates, a paired temporal analysis of the recall difference within each video, and a controlled factorial analysis of the SAHI merge algorithm and overlap measure. We also report an altitude-stratified failure analysis and a separate within-dataset sequence check.

## 2. Related Work

UAVDT was introduced to evaluate aerial detection and tracking under variation in altitude, viewpoint, density, and camera motion [1]. Akyon et al. introduced SAHI as a detector-agnostic slicing pipeline, distinguishing inference-only slicing from slice-aided fine-tuning and evaluating aerial detection on VisDrone and xView [2]. These results motivate explicit controls over detector weights when evaluating the contribution of inference alone.

Becker et al. examine the role of scale in slicing and compare stronger full-frame baselines and dense fusion on VisDrone and DOTA [3]. Their main higher-resolution full-frame configurations are trained and evaluated at the corresponding resolutions. Their study also reports timing controls and paired intervals. QASHI evaluates hybrid inference with fixed detector checkpoints and measures processing time through coordinate remapping and fusion [4]. Ahmed and Pizarro study altitude-aware dynamic tiling in maritime aerial imagery [5]. In our experiment, resolution changes only at inference, and the main outcome is size-specific video recall at achieved false-positive rates after choosing a full-frame size by measured latency.

## 3. Methods

### Dataset and checkpoint

We used UAVDT-M for single-class vehicle detection under low-to-high altitude transfer. The source training set consisted of 7,366 frames from nine low-altitude sequences. The 291 frames of M0202 formed the source validation set for checkpoint selection. We initialized YOLO26n [6] from pretrained weights and trained for 20 epochs at input size 640 with seed 42, global batch size 16, and automatic mixed precision on two NVIDIA Tesla T4 GPUs. The inference comparisons used the same source-validation-selected YOLO26n checkpoint.

The project evaluation split contained 16,592 frames, comprising 6,987 low-, 7,925 medium-, and 1,680 high-altitude frames. The main inference comparison used the high-altitude videos M0601 (372 frames) and M0701 (1,308 frames). We also evaluated a separate 352-frame high-altitude sequence, M0501. Its frames were outside the training and validation manifests for the evaluated checkpoint. We report M0501 separately as a within-dataset evaluation.

### Inference configurations and latency measurement

Full-frame inference processed each frame in one detector pass at the specified input size. Fixed tiled inference split each 1024 × 540 frame into two full-height, 640-pixel-wide crops anchored at the left and right edges. The crops overlapped by 256 pixels. We mapped their predictions back to the original frame and applied cross-tile non-maximum suppression at IoU 0.50. The direct detector used rectangular resizing, a confidence floor of 0.001, and NMS IoU 0.70. We retained at most 300 scored detections per frame. The detector processed up to eight inputs per batch, corresponding to eight full frames or four frames split into two tiles each.

We selected full-frame input sizes using latency alone on 128 evenly spaced frames from M0202 before scoring the target videos. The candidate sizes for the official high-altitude comparison were 960, 1024, 1088, 1152, 1216, and 1280. The M0501 comparison used 960, 1024, 1056, 1088, 1120, and 1152. For each comparison, we chose the size whose median latency was closest to that of tiled 640, with ties resolved in favor of the smaller candidate. This procedure selected 1152 for M0601/M0701 and 1056 for M0501.

The timing comparisons used one Tesla T4. We timed the processing of decoded frames through final detections, including cropping, detector preprocessing and inference, coordinate remapping, and cross-tile merging where applicable. GPU synchronization bounded the timing interval. We report the median of three repeat-level mean latencies per frame and show the observed range across repeats. A configuration met the latency criterion when the absolute difference, relative to tiled 640, was within 5%.

### Detection scoring and operating points

Object size was defined as the square root of the ground-truth bounding-box area in original-image pixels. Our primary recall metric focused on boxes with sizes from 16 to less than 24 px. We sorted predictions by confidence and matched each to the available ground-truth box with the highest IoU, requiring IoU of at least 0.50. Each ground-truth box could be matched once. We divided matched vehicles in the target size band by all ground-truth vehicles in that band. Unmatched predictions counted toward false positives per frame across all vehicle sizes.

We swept confidence thresholds from 0.001 to 1.000 in increments of 0.001 and evaluated 17 false-positive ceilings from 2 to 10 FP/frame in half-step increments. For each configuration and ceiling, we used the highest recall available under the ceiling and recorded the achieved FP/frame. The pooled and per-sequence sweeps selected their thresholds separately. The primary official comparison used the operating point near 10 FP/frame, and the M0501 bootstrap comparison used the operating point near 2 FP/frame. AP50–95 was computed over ten matching IoU thresholds from 0.50 through 0.95. We use AP comparisons within the same scoring protocol.

### Paired temporal-block bootstrap

We estimated uncertainty in the full-frame minus tiled recall difference by resampling contiguous frame blocks within each video, following the moving-block bootstrap principle [7]. Each sampled block used the same frame indices for both modes, and each confidence threshold was held fixed. For the pooled result, we resampled each sequence separately and then summed matches and ground-truth counts across the two sequences before computing recall. We used 2,000 replicates at each block length and report the 2.5th and 97.5th percentiles of the paired differences. The primary block length was 32 frames, with 16 and 64 frames used to assess sensitivity.

### Controlled SAHI merge ablation

The SAHI comparison used 512 × 512 slices with 20% overlap and an additional full-image pass. To isolate merging, we cached the pre-merge predictions and applied a 2 × 2 comparison of GREEDYNMM and NMS with either intersection over smaller area (IoS) or intersection over union (IoU). All four settings used overlap threshold 0.50 and the same pre-merge predictions. We evaluated AP50–95 with a 300-detection cap and repeated the scoring with a cap of 600.

## 4. Results

### Recall under false-positive and latency budgets

Across the 1,680 high-altitude frames from M0601 and M0701, fixed tiled inference at 640 produced higher pooled recall than full-frame inference at 960 at all 17 false-positive ceilings evaluated. Recall was measured for vehicles with square-root bounding-box area from 16 to less than 24 pixels, using a matching IoU of 0.50. At the ceiling of 10 false positives per frame (FP/frame), tiled inference recovered 25.82% of these vehicles versus 21.42% for full-frame 960, a difference of 4.41 percentage points (pp) calculated from unrounded values. The achieved false-positive rates were 9.983 and 9.971 FP/frame, respectively. Tiling took 14.66 ms/frame, compared with 11.60 ms/frame for full-frame 960 (Table 1 and Figures 1–2).

With the same YOLO26n checkpoint, full-frame inference at 1152 took 14.73 ms/frame, within 0.49% of tiled 640 on these two videos. It yielded higher pooled recall point estimates at all 17 false-positive ceilings. Near 10 FP/frame, full-frame 1152 reached 26.95% recall at 9.992 FP/frame, giving a gain of 1.12 pp over tiling. The 95% paired temporal-block interval for this difference was −0.19 to +2.56 pp using 32-frame blocks. It excluded zero with 16-frame blocks and included zero with both 32- and 64-frame blocks. The pooled estimates therefore show a reversal in the observed ranking, with uncertainty about the magnitude and direction of the difference at the primary operating point (Figure 3).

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

![Figure 1. Small-vehicle recall versus achieved false positives per frame for the official pooled high-altitude subset and M0501. Each point is selected under a ceiling from 2 to 10 FP/frame. Duplicate operating points are collapsed.](../paper_figures/figures_all/fig01_recall_vs_fp.png)

![Figure 2. End-to-end latency from the dedicated latency-matching runs. Bars show repeat medians, points show the three repeats, and whiskers span their range. M0501 uses full-frame 1056.](../paper_figures/figures_all/fig02_latency.png)

![Figure 3. Full-frame minus tiled recall at the reported operating points. Intervals are 95% paired temporal-block intervals from 2,000 replicates with 32-frame blocks. The pooled and per-video thresholds were selected separately.](../paper_figures/figures_all/fig03_paired_recall.png)

### Effect of the SAHI merge configuration

To isolate post-processing effects, we applied four merge settings to identical pre-merge detections from the 1,680 official high-altitude frames. At overlap threshold 0.50 and a cap of 300 detections per frame, GREEDYNMM with intersection over smaller area (IoS) gave 4.76% AP50–95. Keeping GREEDYNMM and switching to intersection over union (IoU) increased AP50–95 to 20.24%. Keeping IoS and switching to non-maximum suppression (NMS) yielded 20.51%. NMS with IoU reached 20.87% (Table 2). Either individual change recovered most of the difference between GREEDYNMM/IoS and NMS/IoU. Increasing the cap to 600 changed AP50–95 by less than 0.12 pp in each setting.

**Table 2.** Controlled SAHI merge ablation on the pooled high-altitude split. Each cell reports AP50–95 (%) at a 300-detection cap.

| Merge algorithm | IoS | IoU |
|---|---:|---:|
| GREEDYNMM | 4.76 | 20.24 |
| NMS | 20.51 | 20.87 |

In the separate SAHI timing comparison on these frames, the NMS/IoU configuration achieved 20.87% AP50–95 at 87.99 ms/frame, versus 20.26% at 16.03 ms/frame for full-frame 1152. The SAHI configuration gained 0.61 pp in AP50–95 and took about 5.49 times as long.

![Figure 4. AP50 and AP50–95 for the controlled SAHI merge comparison. Bars show cap 300. Triangles denote the cap-600 values with a 0.9-point display offset for visibility. All configurations share the pre-merge candidates and use a 0.50 overlap threshold.](../paper_figures/figures_all/fig05_sahi_merge.png)

![Figure 5. Accuracy versus median latency in the separate SAHI merge-comparison run on M0601 and M0701. The dashed line traces nondominated points. The log latency axis uses timings from this run only.](../paper_figures/figures_all/fig11_sahi_pareto.png)

### Baseline failure analysis

At confidence 0.25, full-frame YOLO26n at 640 recovered 77.52% of 16 to less than 24 px vehicles at low altitude, 69.15% at medium altitude, and 5.94% at high altitude. The corresponding ground-truth counts were 17,699, 41,708, and 72,947. Lowering the threshold to 0.001 increased high-altitude recall to 25.29%, while false positives rose from 6.32 to 189.85 per frame. Among the 54,496 vehicles in this size band that remained unmatched, 42,810 (78.56%) had no retained prediction with IoU of at least 0.30. This breakdown is conditional on the saved predictions and their detection cap.

![Figure 6. YOLO26n recall by altitude and square-root box area at confidence 0.25 and matching IoU 0.50. Wilson intervals are descriptive box-level intervals that ignore clustering. Hatched bars denote fewer than 30 boxes.](../paper_figures/figures_all/fig04_size_by_altitude.png)

![Figure 7. Recall for the 16 to less than 24 px band as confidence changes from 0.25 to 0.001. Achieved false positives per frame are on a logarithmic axis.](../paper_figures/figures_all/fig07_confidence_sweep.png)

![Figure 8. Fate of ground-truth vehicles in the target size band at the two confidence thresholds. Remaining misses are grouped by the best overlap with retained predictions at confidence 0.001.](../paper_figures/figures_all/fig08_miss_breakdown.png)

The exploratory zoom-out run reduced high-altitude AP50–95 from 11.61% to 7.24% under the training evaluation protocol. The result describes the tested 0.70× recipe at seed 42.

## 5. Discussion

The official high-altitude curves show that tiling's observed advantage depends on the full-frame baseline. Tiling consistently led full-frame 960 in the pooled comparison, while raising full-frame resolution to 1152 yielded slightly higher pooled recall at similar latency. The 32-frame interval includes zero, so the pooled estimate leaves uncertainty about the direction of the advantage at the chosen operating point. At low FP ceilings the individual videos can rank the cheaper baseline differently. On M0601, full-frame 960 exceeded tiled 640 at ceilings of 2 and 2.5 FP/frame.

The difference between the official videos and M0501 also illustrates the limits of pooling scenes. The median frame contained 30 labeled vehicles on M0601, 73 on M0701, and 13 on M0501. Among vehicles in the target size band, 89.9%, 86.6%, and 32.1%, respectively, had another vehicle center within 32 px. These descriptive differences motivate reporting per-sequence curves, without assigning the ranking to crowding alone.

The SAHI ablation shows that the choice of overlap measure and merger can substantially change the outcome even with identical candidates. The poor GREEDYNMM/IoS outcome persisted at both detection caps. The experiment isolates configuration sensitivity on the retained candidate set, while the exact failure mechanism would require analysis of which boxes were merged in individual frames.

## 6. Limitations

The official high-altitude evidence comes from two videos in one benchmark. M0501 adds a third video from the same dataset. Altitude co-varies with scene composition and crowding, so the observed differences describe this source-to-target split and cannot isolate an effect of altitude alone. The paired intervals characterize temporal variation within the evaluated videos. Generalization across videos, datasets, checkpoints, or training seeds remains unmeasured.

Confidence thresholds were selected from sweeps on the evaluation frames, including the M0501 operating point. The curves describe the trade-off observed on those frames. Deployment at a target false-positive rate would require threshold calibration on separate data. The intervals are conditional on the observed thresholds, and the pooled interval crosses zero at the primary 32-frame block length.

Latency matching applies to the stated high-altitude subsets and the tested hardware, batch settings, and implementation. The 5.37% gap in the single-pass timing comparison across the full official test set exceeded the 5% tolerance. The timing also starts from decoded images, so capture and decoding costs are outside the measurement.

The SAHI ablation characterizes the tested overlap threshold and candidate set. The prediction cap also bounds the localization diagnostic, which measures the overlap of retained candidates. The zoom-out augmentation was evaluated at one seed and remains exploratory.

## 7. Conclusion

In this UAVDT-M altitude-transfer evaluation, the measured value of fixed tiling changed when the full-frame baseline received a comparable latency budget. The pooled full-frame advantage was modest and temporally uncertain at the primary operating point. An additional sequence showed a larger advantage at a lower false-positive ceiling. The controlled SAHI comparison also demonstrated substantial sensitivity to the merge configuration. Reporting measured latency, achieved false positives, size-specific recall, and sequence-level uncertainty makes these inference comparisons interpretable.

## Reproducibility

The project records the split manifests, training settings, checkpoint identity, timing repeats, scoring configurations, and paired per-frame counts. The paper figures are derived from the archived experiment outputs. The evaluated YOLO26n checkpoint SHA-256 is f6b786c81cbbdeb2358a347d844186ef7b8c3a43075176e5fc572820ce3dc6b7.

## References

[1] Du, D., Qi, Y., Yu, H., Yang, Y., Duan, K., Li, G., Zhang, W., Huang, Q., and Tian, Q. The Unmanned Aerial Vehicle Benchmark: Object Detection and Tracking. ECCV, 2018. https://doi.org/10.1007/978-3-030-01249-6_23

[2] Akyon, F. C., Altinuc, S. O., and Temizel, A. Slicing Aided Hyper Inference and Fine-Tuning for Small Object Detection. IEEE ICIP, 2022. https://doi.org/10.1109/ICIP46576.2022.9897990

[3] Becker, S., Bayer, J., Münch, D., and Hübner, W. When Does Sliced Inference Pay Off? Resolution, Tiling and Dense Fusion for Small Object Detection. arXiv preprint 2611.12657, 2026. https://arxiv.org/abs/2611.12657

[4] Tang, P., et al. QASHI: Quality-Aware Scale-Protected Hybrid Inference for Small-Object Detection in Optical and SAR Remote Sensing Imagery. Remote Sensing, 18(20), 3587, 2026. https://doi.org/10.3390/rs18203587

[5] Ahmed, S., and Pizarro, O. Maritime Small Object Detection from UAVs Using Deep Learning with Altitude-Aware Dynamic Tiling. IEEE OCEANS, 2025. https://doi.org/10.1109/OCEANS58557.2025.11104659

[6] Ultralytics. Ultralytics YOLO26. Model documentation. https://docs.ultralytics.com/models/yolo26/

[7] Künsch, H. R. The Jackknife and the Bootstrap for General Stationary Observations. The Annals of Statistics, 17(3), 1217–1241, 1989. https://doi.org/10.1214/aos/1176347265

## Appendix. Additional diagnostics

Figures 9–12 report block-length sensitivity, sequence-specific curves, scene composition, and the exploratory augmentation comparison.

![Figure 9. Sensitivity of the paired recall intervals to blocks of 16, 32, and 64 frames. The 32-frame interval is primary.](../paper_figures/figures_all/fig09_block_length.png)

![Figure 10. Recall versus achieved false positives shown separately for M0601 and M0701. Thresholds were selected independently by sequence.](../paper_figures/figures_all/fig10_per_sequence.png)

![Figure 11. Scene composition of M0501, M0601, and M0701. The upper panel shows size-bin shares. The lower panel shows median and 90th-percentile vehicles per frame.](../paper_figures/figures_all/fig12_size_crowding.png)

![Figure 12. AP by altitude for the source-only baseline and the 0.70× zoom-out recipe. Both runs use seed 42 and 20 training epochs.](../paper_figures/figures_all/fig13_zoom_out.png)

