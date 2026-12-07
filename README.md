# UAVDT-M Altitude-Shift Detection

An inference study of small-vehicle detection in UAV video. We train on low-altitude UAVDT-M footage, freeze the YOLO26n checkpoint, and compare full-frame, fixed-tile, and SAHI inference on high-altitude sequences. The main comparison measures recall at similar observed false-positive rates and end-to-end latency. The original YOLO11n and YOLO26n pilots are preserved in the repository.

![Evaluation workflow](manuscript/ieee_layout/figures/F00_workflow.png)

## Main results

Recall is for vehicles with square-root bounding-box area from 16 to less than 24 pixels. Matching uses IoU 0.50. FP/frame counts false positives across all vehicle sizes. Latency is the median of three repeats in the dedicated latency-matching runs.

| Evaluation set | Inference | Recall (%) | Observed FP/frame | Latency (ms/frame) |
|---|---|---:|---:|---:|
| M0601 + M0701, ceiling 10 FP/frame | Full-frame 960 | 21.42 | 9.971 | 11.60 |
| M0601 + M0701, ceiling 10 FP/frame | Tiled 640 | 25.82 | 9.983 | 14.66 |
| M0601 + M0701, ceiling 10 FP/frame | Full-frame 1152 | 26.95 | 9.992 | 14.73 |
| M0501, ceiling 2 FP/frame | Tiled 640 | 70.06 | 1.991 | 15.45 |
| M0501, ceiling 2 FP/frame | Full-frame 1056 | 75.88 | 1.960 | 15.03 |

- Tiled 640 led full-frame 960 across all 17 pooled false-positive ceilings for M0601 and M0701. At similar measured latency, full-frame 1152 had higher pooled recall. Near 10 FP/frame, its lead was **+1.12 percentage points** (95% paired temporal-block interval **−0.19 to +2.56**).
- On M0501, full-frame 1056 led tiled 640 by **+5.82 percentage points** near 2 FP/frame (95% interval **+3.41 to +9.18**). M0501 is a separate within-dataset evaluation, with a different operating point.
- With identical detections before merging, the controlled SAHI comparison ranged from **4.76% to 20.87% AP50–95** across the four merge settings at a cap of 300 detections.

Confidence thresholds were swept on evaluation frames. The results characterize these operating points. Deployment threshold calibration and performance on new datasets remain open questions.

## Dataset and checkpoint

| Split | Sequences | Frames |
|---|---|---:|
| Source training | Nine low-altitude sequences | 7,366 |
| Source validation | M0202 | 291 |
| Official high-altitude evaluation | M0601 and M0701 | 1,680 |
| Additional high-altitude evaluation | M0501 | 352 |

The main YOLO26n checkpoint was selected on M0202 after 20 epochs of source-only training at input size 640, with seed 42 and global batch size 16 on two Tesla T4 GPUs. The inference notebooks use this checkpoint without retraining. Latency-based input-size selection used 128 M0202 frames.

Raw archives are available from [UAVDT-Benchmark-M on Hugging Face](https://huggingface.co/datasets/vanthanh/UAVDT-Benchmark-M). The [Kaggle raw archives](https://www.kaggle.com/datasets/meowto/uavdt-m-raw-archives) and [source checkpoint dataset](https://www.kaggle.com/datasets/meowto/yolo26-base-29ep) depend on the owner's sharing settings.

## Reproduce in Kaggle

Open the relevant notebook, enable a GPU, and attach the archives or checkpoint listed in its first cells. Enable Internet when the notebook needs to download dependencies or dataset archives. The published training configuration uses two T4 GPUs and the latency measurements use one T4. Timings depend on the hardware and runtime.

| Step | Notebook |
|---|---|
| Prepare the dataset and verify the splits | [Download, prepare, and verify UAVDT-M](notebooks/UAVDT_Kaggle_Download_Prepare_Verify.ipynb) |
| Train the source-only detector | [YOLO26n 20-epoch training](notebooks/YOLO26n_UAVDT_Source_Only_20Epoch_Kaggle.ipynb) |
| Reproduce the detector and analyze misses | [Checkpoint analysis](notebooks/UAVDT_YOLO11n_YOLO26n_Checkpoint_Analysis_Kaggle_v2.ipynb) |
| Compare fixed tiles across false-positive ceilings | [Fine confidence sweep](notebooks/UAVDT_YOLO26n_Fine_Confidence_Sweep_Kaggle.ipynb) |
| Match full-frame and tiled latency | [Official high-altitude latency comparison](notebooks/UAVDT_YOLO26n_Latency_Matched_Kaggle.ipynb) |
| Evaluate the additional high-altitude sequence | [M0501 latency and crowding](notebooks/UAVDT_YOLO26n_M0501_Latency_Crowding_Kaggle.ipynb) |
| Estimate uncertainty within videos | [Paired temporal-block bootstrap](notebooks/UAVDT_YOLO26n_Paired_Block_Bootstrap_Kaggle.ipynb) |
| Isolate the effect of SAHI merge settings | [SAHI 2×2 ablation](notebooks/UAVDT_YOLO26n_SAHI_2x2_Ablation_Kaggle.ipynb) |

The [notebooks directory](notebooks/) also contains the historical pilots, YOLO11n baseline, targeted scale augmentation, full-frame resolution comparison, and SAHI diagnostics. Refer to the notebook configuration for exact mounted input paths. Raw data, model weights, and large run archives are excluded from Git.

## Paper and experiment records

- [Manuscript source](manuscript/ieee_layout/main.tex)
- [Experiment observations](observations.md)
- [Numerical tables](manuscript/uavdt_m_numerical_tables.md)
- [Figure data and provenance CSVs](paper_figures/uavdt_m_paper_figure_data.zip)
- [Dataset preparation and split scripts](scripts/)
- [Historical pilot outputs](phase_1/)
