# Methods

## Dataset and checkpoint

We used UAVDT-M for single-class vehicle detection under low-to-high altitude transfer. The source training set consisted of 7,366 frames from nine low-altitude sequences. The 291 frames of M0202 formed the source validation set for checkpoint selection. We initialized YOLO26n from pretrained weights and trained for 20 epochs at input size 640 with seed 42, global batch size 16, and automatic mixed precision on two NVIDIA Tesla T4 GPUs. The inference comparisons used the same source-validation-selected YOLO26n checkpoint.

The project evaluation split contained 16,592 frames, comprising 6,987 low-, 7,925 medium-, and 1,680 high-altitude frames. The main inference comparison used the high-altitude videos M0601 (372 frames) and M0701 (1,308 frames). We also evaluated a separate 352-frame high-altitude sequence, M0501. Its frames were outside the training and validation manifests for the evaluated checkpoint. We report M0501 separately as a within-dataset evaluation.

## Inference configurations and latency measurement

Full-frame inference processed each frame in one detector pass at the specified input size. Fixed tiled inference split each 1024 × 540 frame into two full-height, 640-pixel-wide crops anchored at the left and right edges. The crops overlapped by 256 pixels. We mapped their predictions back to the original frame and applied cross-tile non-maximum suppression at IoU 0.50. The direct detector used rectangular resizing, a confidence floor of 0.001, and NMS IoU 0.70. We retained at most 300 scored detections per frame. The detector processed up to eight inputs per batch, corresponding to eight full frames or four frames split into two tiles each.

We selected full-frame input sizes using latency alone on 128 evenly spaced frames from M0202 before scoring the target videos. The candidate sizes for the official high-altitude comparison were 960, 1024, 1088, 1152, 1216, and 1280. The M0501 comparison used 960, 1024, 1056, 1088, 1120, and 1152. For each comparison, we chose the size whose median latency was closest to that of tiled 640, with ties resolved in favor of the smaller candidate. This procedure selected 1152 for M0601/M0701 and 1056 for M0501.

The timing comparisons used one Tesla T4. We timed the processing of decoded frames through final detections, including cropping, detector preprocessing and inference, coordinate remapping, and cross-tile merging where applicable. GPU synchronization bounded the timing interval. We report the median of three repeat-level mean latencies per frame and show the observed range across repeats. A configuration met the latency criterion when the absolute difference, relative to tiled 640, was within 5%.

## Detection scoring and operating points

Object size was defined as the square root of the ground-truth bounding-box area in original-image pixels. Our primary recall metric focused on boxes with sizes from 16 to less than 24 px. We sorted predictions by confidence and matched each to the available ground-truth box with the highest IoU, requiring IoU of at least 0.50. Each ground-truth box could be matched once. We divided matched vehicles in the target size band by all ground-truth vehicles in that band. Unmatched predictions counted toward false positives per frame across all vehicle sizes.

We swept confidence thresholds from 0.001 to 1.000 in increments of 0.001 and evaluated 17 false-positive ceilings from 2 to 10 FP/frame in half-step increments. For each configuration and ceiling, we used the highest recall available under the ceiling and recorded the achieved FP/frame. The pooled and per-sequence sweeps selected their thresholds separately. The primary official comparison used the operating point near 10 FP/frame, and the M0501 bootstrap comparison used the operating point near 2 FP/frame. AP50–95 was computed over ten matching IoU thresholds from 0.50 through 0.95. We use AP comparisons within the same scoring protocol.

## Paired temporal-block bootstrap

We estimated uncertainty in the full-frame minus tiled recall difference by resampling contiguous frame blocks within each video. Each sampled block used the same frame indices for both modes, and each confidence threshold was held fixed. For the pooled result, we resampled each sequence separately and then summed matches and ground-truth counts across the two sequences before computing recall. We used 2,000 replicates at each block length and report the 2.5th and 97.5th percentiles of the paired differences. The primary block length was 32 frames, with 16 and 64 frames used to assess sensitivity.

## Controlled SAHI merge ablation

The SAHI comparison used 512 × 512 slices with 20% overlap and an additional full-image pass. To isolate merging, we cached the pre-merge predictions and applied a 2 × 2 comparison of GREEDYNMM and NMS with either intersection over smaller area (IoS) or intersection over union (IoU). All four settings used overlap threshold 0.50 and the same pre-merge predictions. We evaluated AP50–95 with a 300-detection cap and repeated the scoring with a cap of 600.

# Limitations

The official high-altitude evidence comes from two videos in one benchmark. M0501 adds a third video from the same dataset. Altitude co-varies with scene composition and crowding, so the observed differences describe this source-to-target split and cannot isolate an effect of altitude alone. The paired intervals characterize temporal variation within the evaluated videos. Generalization across videos, datasets, checkpoints, or training seeds remains unmeasured.

Confidence thresholds were selected from sweeps on the evaluation frames, including the M0501 operating point. The curves describe the trade-off observed on those frames. Deployment at a target false-positive rate would require threshold calibration on separate data. The intervals are conditional on the observed thresholds, and the pooled interval crosses zero at the primary 32-frame block length.

Latency matching applies to the stated high-altitude subsets and the tested hardware, batch settings, and implementation. The 5.37% gap in the single-pass timing comparison across the full official test set exceeded the 5% tolerance. The timing also starts from decoded images, so capture and decoding costs are outside the measurement.

The SAHI ablation characterizes the tested overlap threshold and candidate set. The prediction cap also bounds the localization diagnostic, which measures the overlap of retained candidates. The zoom-out augmentation was evaluated at one seed and remains exploratory.
