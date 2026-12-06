# UAVDT-M altitude-shift detection

Phase 1 compares pretrained YOLO11n and YOLO26n after fine-tuning on low-altitude UAVDT-M sequences. Both source-only pilots used three epochs, seed 42, 640 px inputs, a global batch size of 16, two Tesla T4 GPUs and Ultralytics 8.4.227. Both used the source validation sequence M0202.

## Dataset and notebooks

- [UAVDT-Benchmark-M on Hugging Face](https://huggingface.co/datasets/vanthanh/UAVDT-Benchmark-M) provides the raw archives used by the source-only notebooks.
- The attached-dataset notebooks expect [UAVDT-M raw archives on Kaggle](https://www.kaggle.com/datasets/meowto/uavdt-m-raw-archives). Access depends on the dataset owner's sharing settings.
- Run the source-only pilots in Kaggle using the [YOLO11n notebook](YOLO11n_UAVDT_Source_Only_Kaggle_Pilot.ipynb) or the [YOLO26n notebook](YOLO26n_UAVDT_Source_Only_Kaggle_Pilot.ipynb).

## Phase 1 test results

AP is reported as a percentage. The last column shows the YOLO26n gain in AP50–95 in percentage points.

| Test altitude | Images | YOLO11n AP50 | YOLO11n AP50–95 | YOLO26n AP50 | YOLO26n AP50–95 | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | 6,987 | 71.285 | 45.401 | 76.558 | 47.981 | +2.580 |
| Medium | 7,925 | 46.664 | 23.758 | 51.938 | 25.038 | +1.280 |
| High | 1,680 | 8.689 | 4.451 | 18.139 | 8.691 | +4.240 |

Training took 12.82 minutes for YOLO11n and 28.72 minutes for YOLO26n. Each model was run once.

| Model | Test metrics | Training log | Run configuration | Timing |
| --- | --- | --- | --- | --- |
| YOLO11n | [altitude_results.csv](phase_1/yolo11n/altitude_results.csv) | [results.csv](phase_1/yolo11n/results.csv) | [args.yaml](phase_1/yolo11n/args.yaml) | [timing.json](phase_1/yolo11n/timing.json) |
| YOLO26n | [altitude_results.csv](phase_1/yolo26n/altitude_results.csv) | [results.csv](phase_1/yolo26n/results.csv) | [args.yaml](phase_1/yolo26n/args.yaml) | [timing.json](phase_1/yolo26n/timing.json) |
