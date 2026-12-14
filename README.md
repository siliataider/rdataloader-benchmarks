# RDataLoader benchmarks

Real training workflows, each run once with its original data loading and once with ROOT's
[`RDataLoader`](https://root.cern/doc/master/group__Py__ML.html), using the latest ROOT from
`pip install root`.

Dashboard: https://siliataider.github.io/rdataloader-benchmarks/

<!-- dashboard:start -->
| Experiment | Use case | Result | Status | Links |
|---|---|---|---|---|
| **ATLAS** | SM vs SUSY event classification (parameterized NN) | **2.5–5.6× faster epochs** than Pandas / HuggingFace pipelines loading Parquet data with PyTorch | ✓ PoC done | [code](https://github.com/siliataider/susy-pnn/tree/rdataloader/rdataloader-benchmark) · [changes](https://github.com/siliataider/susy-pnn/compare/main...rdataloader) |
|  | e/γ trigger identification (CNN) | **Conversion step eliminated** (to Parquet) **and 4.8× speedup** | ✓ PoC done | [code](https://github.com/siliataider/OpenFastML/tree/rdataloader/rdataloader-benchmark) · [changes](https://github.com/siliataider/OpenFastML/compare/main...rdataloader) |
| **CMS** | Data-loading backend (NEEDLE framework) | **4× faster training** than the default uproot + dask-awkward backend; native integration under discussion | ✓ PoC done | [code](https://github.com/siliataider/needle-sbi/tree/rdataloader/rdataloader-benchmark) · [changes](https://github.com/siliataider/needle-sbi/compare/main...rdataloader) |
|  | Particle-flow reconstruction (MLPF) | Initial discussions with maintainer | ○ scoping | [code](https://github.com/siliataider/particleflow/tree/rdataloader/rdataloader-benchmark) · [changes](https://github.com/siliataider/particleflow/compare/main...rdataloader) |
| **LHCb** | Flavour tagging (heterogeneous GNN) | Initial discussions with maintainer | ○ scoping |  |
| **ALICE** | TPC PID calibration (parameterized NN) | This benchmark **drove a series of optimization PRs** leading to the optimization of the eager loading strategy | ✓ PoC done | [code](https://github.com/siliataider/alice-tpc-pid/tree/rdataloader/rdataloader-benchmark) · [changes](https://github.com/siliataider/alice-tpc-pid/compare/main...rdataloader) |
| **SHiP - SND@LHC** | Calorimeter PID (CNN) | **Intermediate files eliminated**: replaces multi-step custom loading, shuffling and splitting logic | ⟳ in progress | [code](https://github.com/siliataider/calopid/tree/rdataloader/rdataloader-benchmark) · [changes](https://github.com/siliataider/calopid/compare/main...rdataloader) |
| **Geant4 fast simulation** | Calorimeter shower generation (diffusion transformer) | HDF5 input replaced by RDataLoader in training and validation | ⟳ in progress | [code](https://github.com/siliataider/diffusion4sim/tree/rdataloader/rdataloader-benchmark) · [changes](https://github.com/siliataider/diffusion4sim/compare/master...rdataloader) |
<!-- dashboard:end -->

## How it is organized

Each benchmark is its own repository, included here as a git submodule under `benchmarks/`:

- a fork of the original project when there is one, otherwise a push of the original code on `main`;
- an `rdataloader` branch with only the changes needed to use `RDataLoader`, plus a
  `rdataloader-benchmark/` folder with the `README.md`, `requirements.txt`, `run.sh` and
  `results/`.

The data is never distributed. Every benchmark reads it from its `rdataloader-benchmark/data/`
folder, which you fill yourself as described in its README.

```bash
git clone --recursive https://github.com/siliataider/rdataloader-benchmarks.git
```

## Adding a benchmark

1. Fork the original project (or create a new repository and push the original code to `main`).
2. Create the `rdataloader` branch and copy `template/rdataloader-benchmark/` into it.
3. Add it here and to `benchmarks.json`:
   ```bash
   git submodule add -b rdataloader https://github.com/siliataider/<name>.git benchmarks/<name>
   ```
4. Push. The `dashboard` workflow rebuilds this README's table and the Pages site.

The workflow also runs every day and on demand (Actions → dashboard → Run workflow). It moves every
submodule to the latest commit of its `rdataloader` branch, so new results show up without
changing this repository by hand.

## Results format

`run.sh` of each benchmark writes `rdataloader-benchmark/results/latest.json`:

```json
{
  "date": "2026-12-14",
  "root_version": "6.42.00",
  "machine": "12-core laptop, CPU only",
  "summary": "RDataLoader 2.9x faster end to end",
  "table": {
    "columns": ["loader", "setup [s]", "epoch [s]", "peak RSS [GB]"],
    "rows": [["uproot", 2.05, 0.05, 0.79], ["RDataLoader", 1.05, 0.04, 1.51]]
  }
}
```

`tools/build_dashboard.py` reads these files and `benchmarks.json`.
