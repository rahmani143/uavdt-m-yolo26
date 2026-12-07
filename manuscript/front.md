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

