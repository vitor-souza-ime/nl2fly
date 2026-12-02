# 🚁 NL2Fly

**A lightweight, LLM-free semantic parsing framework for natural language UAV control with visual perception.**

![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white) ![Webots](https://img.shields.io/badge/Webots-R2025a-2766A3) ![YOLO11n](https://img.shields.io/badge/YOLO-11n-6B46C1) ![CPU](https://img.shields.io/badge/Inference-CPU-16803C) ![Version](https://img.shields.io/badge/Benchmark-v0.2.0-555555)

NL2Fly converts English instructions into parameterized actions for a simulated Crazyflie UAV. It combines deterministic semantic parsing, operational constraints, motion control, YOLO11n and depth sensing. No LLM or cloud API is required.

## 📊 Experimental results

| Evaluation | Observed result |
|---|---:|
| Synthetic linguistic commands | 1,086 |
| Extended corpus exact match (NL2Fly / regex) | 100% / 16.7% |
| Extended corpus median parser latency | 31.85 µs |
| Spatial flight missions verified | 60/60 |
| Mean endpoint RMSE | 5.34 cm |
| Operational validation outcomes as expected | 25/25 |
| Snapshot visual missions verified | 20/90 |
| Continuous visual feedback missions verified | 0/90 |
| Total robotic trials | 265 |

The visual results are retained in full. The synthetic-to-real image domain gap may contribute to detection failures; the experiment does not isolate this factor from control limitations. The synthetic corpus and narrow regex baseline do not establish unrestricted language generalization. The repetitions use fixed scenario configurations.

## 🔬 Experimental configuration

Windows 10; Intel Core i5-3570 at 3.40 GHz, 16 GB DDR3 RAM, integrated graphics; CPU-only YOLO11n inference; Python 3.11.0, Ultralytics 8.4.220 and PyTorch 2.15.0. Webots models reference R2025a.

## 🖼️ Simulation and visual perception

| Webots scene (preview) | Onboard YOLO detection (preview) |
|---|---|
| ![Webots scene](assets/webots_preview.jpg) | ![YOLO detection](assets/yolo_preview.jpg) |

Both images originate from the recorded experimental run. These are downscaled previews.

## 📉 Experimental charts

![Semantic accuracy](assets/semantic_accuracy.svg)

![Parsing latency](assets/parser_latency.svg)

![Endpoint error](assets/endpoint_rmse.svg)

![Mission success](assets/mission_success.svg)

## 💻 Source code

The original v0.2.0 [semantic parser](nl2fly/parser.py), [flight reference and constraint functions](nl2fly/flight.py), [visual perception module](nl2fly/vision.py), and [dependencies](requirements.txt) are available here. The complete runner, controllers, worlds, tests, analysis scripts and raw records must also be published before the repository can reproduce the full benchmark.

## 📈 Data available online

- [Language benchmark by category](results_summary/T01_language.csv)
- [Mission outcomes](results_summary/T02_missions.csv)
- [Operational constraints](results_summary/T03_safety.csv)
- [Computational resources](results_summary/T04_resources.csv)
- [Visual perception](results_summary/T05_visual.csv)
- [Paired visual comparison](results_summary/paired_statistics.json)

## 📦 Artifact status

The repository contains the core source modules, aggregate CSV tables, charts and image previews. The complete experimental package includes the remaining original source files, all raw results, screenshots, figures and reproduction scripts; the full package has not yet been pushed to this repository.

## 📖 Citation

Vitor Amadeu Souza, *NL2Fly: A Lightweight LLM-Free Semantic Parsing Framework for Natural Language UAV Control with Visual Perception*. Manuscript in preparation; publication venue and DOI not yet assigned.
