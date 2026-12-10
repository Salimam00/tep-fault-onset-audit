# When Does a Simulated Fault Begin? — data and verification code

Companion repository for the manuscript **"When Does a Simulated Fault Begin? A Mechanism-Based Audit of the Tennessee Eastman Benchmark"** (S. Medetbayeva et al., submitted).

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1Hnhkv8ts8PYQcbbcvghtUs1XMLaEyeCO)

## Contents

| Path | What it is |
|---|---|
| `TEP_Fault_Onset_Verification_Colab.ipynb` | Verification notebook. The copy behind the Colab badge above is saved with the outputs of a complete Colab run. |
| `TEP_Colab_Verification_Inputs.zip` | Run-level outputs of the study (onset audits, detector scores and alarm counts, sensor-separation times, figure data), the standard-protocol replication and the lag-prediction script. SHA-256 `0055bcee73669e2269d3dcf3373b8346bb812b7ed76450dc042764376f4dea6f`. |
| `predicted_onset_lags.py` | Predicts activation-to-onset lags of random-variation faults (IDV 8–13) from the disturbance generator constants (Table 5). |
| `replication/` | Paired runs under the standard benchmark protocol (fault at 8 h, 3-min sampling) and the PCA T²/SPE delay analysis (Table 6), with archived results. |

## What the notebook does

1. Checks Tables 4 and 7–11 and the values reported in Sections 3.7–3.8 against the run-level outputs.
2. Recomputes Table 5 from the pinned C++ simulator source ([rcandell/tesim](https://github.com/rcandell/tesim), commit `81a7ac9`).
3. Checks Table 6 against the archived replication, or regenerates it with the public Python simulator ([jkitchin/tennessee-eastman-profbraatz](https://github.com/jkitchin/tennessee-eastman-profbraatz), commit `9a6c8e5`) when `RUN_REPLICATION = True` (about 30–40 min on a CPU runtime).
4. Displays all 7 figures and 11 tables in manuscript order.

To run it: open the notebook in Colab, choose *Runtime → Run all*, and select `TEP_Colab_Verification_Inputs.zip` when prompted.

The original simulation and model-fitting scripts of the main study are available from the corresponding author on request.

## Replication from scratch

```bash
git clone https://github.com/jkitchin/tennessee-eastman-profbraatz.git
git -C tennessee-eastman-profbraatz checkout 9a6c8e5
cd replication
export TEP_SRC=../tennessee-eastman-profbraatz/src
python sim_pairs.py 0 30001 30013 normal.npz
python sim_pairs.py 13 31001 31041 idv13_all.npz
python sim_pairs.py 10 32001 32041 idv10_all.npz
python analyse.py          # writes reanalysis.json
```

## Citation

Please cite the article and this archive (see `CITATION.cff`).

## Contact

Salima Medetbayeva — Department of IT Technology, Kazakh National Agrarian Research University, Almaty, Kazakhstan — salimam1967@gmail.com — ORCID [0000-0002-3753-7122](https://orcid.org/0000-0002-3753-7122)

## License

Code: MIT (see `LICENSE`). Data and notebook outputs: CC BY 4.0.
