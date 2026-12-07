## 5. Discussion

The official high-altitude curves show that tiling's observed advantage depends on the full-frame baseline. Tiling consistently led full-frame 960 in the pooled comparison, while raising full-frame resolution to 1152 yielded slightly higher pooled recall at similar latency. The 32-frame interval includes zero, so the pooled estimate leaves uncertainty about the direction of the advantage at the chosen operating point. At low FP ceilings the individual videos can rank the cheaper baseline differently. On M0601, full-frame 960 exceeded tiled 640 at ceilings of 2 and 2.5 FP/frame.

The difference between the official videos and M0501 also illustrates the limits of pooling scenes. The median frame contained 30 labeled vehicles on M0601, 73 on M0701, and 13 on M0501. Among vehicles in the target size band, 89.9%, 86.6%, and 32.1%, respectively, had another vehicle center within 32 px. These descriptive differences motivate reporting per-sequence curves, without assigning the ranking to crowding alone.

The SAHI ablation shows that the choice of overlap measure and merger can substantially change the outcome even with identical candidates. The poor GREEDYNMM/IoS outcome persisted at both detection caps. The experiment isolates configuration sensitivity on the retained candidate set, while the exact failure mechanism would require analysis of which boxes were merged in individual frames.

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
