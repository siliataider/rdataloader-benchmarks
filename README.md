# RDataLoader benchmarks

Real training workflows, each run once with its original data loading and once with ROOT's
[`RDataLoader`](https://root.cern/doc/master/group__Py__ML.html), using the latest ROOT from
`pip install root`.

<!-- dashboard:start -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/summary-dark.svg">
  <img alt="Summary of the benchmarks" src="assets/summary-light.svg" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/speedup-dark.svg">
  <img alt="Speedup over the original data loading, per benchmark" src="assets/speedup-light.svg" width="100%">
</picture>

<sub>No speedup number yet: MLPF, Flavour tagging, ALICE TPC PID, AdvSND calopid, diffusion4sim (CaloDiT).</sub>

<table>
<tr><th>Experiment</th><th>Use case <sub>(click for details)</sub></th><th>Result</th><th>Status</th></tr>
<tr><td><b>ATLAS</b></td><td><details><summary><b>SM vs SUSY event classification (parameterized NN)</b></summary><b>Training:</b> PyTorch<br><b>What is compared:</b> CSV vs Parquet vs RDataLoader, parametrised neural network on 193 ATLAS Open Data samples<br><b>Original code:</b> by Martin Foll<br><b>Rerun it:</b> <a href="https://github.com/siliataider/susy-pnn/tree/rdataloader/rdataloader-benchmark">code and instructions</a> · <a href="https://github.com/siliataider/susy-pnn/compare/main...rdataloader">changes for RDataLoader</a><br><b>Last run:</b> 2026-12-17, ROOT 6.42.02, 11th Gen Intel(R) Core(TM) i5-11500 @ 2.70GHz, 12 cores, 31 GB RAM<table><tr><th>loader</th><th>epochs</th><th>epoch 1 [s]</th><th>mean epoch [s]</th><th>relative to RDataLoader</th></tr><tr><td>pandas CSV + PyTorch DataLoader</td><td>3</td><td>13.89</td><td>14.27</td><td>2.5</td></tr><tr><td>Hugging Face Parquet + PyTorch DataLoader</td><td>3</td><td>46.66</td><td>45.45</td><td>7.96</td></tr><tr><td>RDataLoader</td><td>3</td><td>6.18</td><td>5.71</td><td>1.0</td></tr></table></details></td><td><b>2.5–8.0× faster epochs</b> than the pandas CSV and Hugging Face Parquet pipelines with PyTorch</td><td nowrap>✓ PoC done</td></tr>
<tr><td></td><td><details><summary><b>e/γ trigger identification (CNN)</b></summary><b>Training:</b> QKeras<br><b>What is compared:</b> uproot + awkward + Parquet vs RDataFrame + RDataLoader, quantised CNN for electron/photon classification<br><b>Original project:</b> <a href="https://github.com/solarisu/OpenFastML">solarisu/OpenFastML</a><br><b>Rerun it:</b> <a href="https://github.com/siliataider/OpenFastML/tree/rdataloader/rdataloader-benchmark">code and instructions</a> · <a href="https://github.com/siliataider/OpenFastML/compare/main...rdataloader">changes for RDataLoader</a><br><b>Last run:</b> 2026-12-17, ROOT 6.42.02, 11th Gen Intel(R) Core(TM) i5-11500 @ 2.70GHz, 12 cores, 31 GB RAM<table><tr><th>workflow</th><th>trainings</th><th>mean training [s]</th><th>relative to RDataLoader</th></tr><tr><td>Original: uproot + awkward + Parquet</td><td>3</td><td>7.1</td><td>2.4</td></tr><tr><td>Root: RDataFrame + RDataLoader</td><td>3</td><td>3.0</td><td>1.0</td></tr></table></details></td><td><b>Conversion step eliminated</b> (to Parquet) <b>and 2.4× faster training</b></td><td nowrap>✓ PoC done</td></tr>
<tr><td><b>CMS</b></td><td><details><summary><b>Data-loading backend (NEEDLE framework)</b></summary><b>Training:</b> Lightning<br><b>What is compared:</b> dask-awkward on Parquet and on ROOT vs RDataLoader, NEEDLE&#x27;s own ROOT vs Parquet benchmark on 210k Delphes events<br><b>Original project:</b> <a href="https://github.com/needle-sbi/needle-sbi">needle-sbi/needle-sbi</a><br><b>Rerun it:</b> <a href="https://github.com/siliataider/needle-sbi/tree/rdataloader/rdataloader-benchmark">code and instructions</a> · <a href="https://github.com/siliataider/needle-sbi/compare/main...rdataloader">changes for RDataLoader</a><br><b>Last run:</b> 2026-12-17, ROOT 6.42.02, 11th Gen Intel(R) Core(TM) i5-11500 @ 2.70GHz<table><tr><th>sample</th><th>batch size</th><th>uproot + dask [s]</th><th>Parquet + dask [s]</th><th>RDataLoader [s]</th><th>RDataLoader vs uproot</th><th>RDataLoader vs Parquet</th></tr><tr><td>21 files, all events</td><td>512</td><td>52.13</td><td>22.42</td><td>7.93</td><td>6.6×</td><td>2.8×</td></tr><tr><td>1 file, 1000 events</td><td>1</td><td>1.3</td><td>0.26</td><td>0.08</td><td>15.6×</td><td>3.1×</td></tr></table></details></td><td><b>2.8–6.6× faster data loading</b> than the Parquet and uproot dask-awkward backends, straight from the original ROOT files; native integration under discussion</td><td nowrap>✓ PoC done</td></tr>
<tr><td></td><td><details><summary><b>Particle-flow reconstruction (MLPF)</b></summary><b>Training:</b> PyTorch<br><b>What is compared:</b> array_record + PyTorch DataLoader vs RDataLoader, machine-learned particle flow training<br><b>Original project:</b> <a href="https://github.com/jpata/particleflow">jpata/particleflow</a><br><b>Rerun it:</b> <a href="https://github.com/siliataider/particleflow/tree/rdataloader/rdataloader-benchmark">code and instructions</a> · <a href="https://github.com/siliataider/particleflow/compare/main...rdataloader">changes for RDataLoader</a><br><b>Last run:</b> not run yet</details></td><td>Initial discussions with maintainer</td><td nowrap>○ scoping</td></tr>
<tr><td><b>LHCb</b></td><td><details><summary><b>Flavour tagging (heterogeneous GNN)</b></summary><b>Repository:</b> not created yet<br><b>Last run:</b> not run yet</details></td><td>Initial discussions with maintainer</td><td nowrap>○ scoping</td></tr>
<tr><td><b>ALICE</b></td><td><details><summary><b>TPC PID calibration (parameterized NN)</b></summary><b>Training:</b> PyTorch<br><b>What is compared:</b> In-memory uproot loader vs RDataLoader (eager), 7.3M rows x 11 float columns from a TTree<br><b>Original code:</b> by Christian Sonnabend<br><b>Rerun it:</b> <a href="https://github.com/siliataider/alice-tpc-pid/tree/rdataloader/rdataloader-benchmark">code and instructions</a> · <a href="https://github.com/siliataider/alice-tpc-pid/compare/main...rdataloader">changes for RDataLoader</a><br><b>Last run:</b> 2026-12-17, ROOT 6.42.02, 11th Gen Intel(R) Core(TM) i5-11500 @ 2.70GHz, 12 cores, 31 GB RAM<table><tr><th>loader</th><th>setup [s]</th><th>epoch 1 [s]</th><th>later epochs [s]</th><th>total [s]</th><th>peak RSS</th></tr><tr><td>uproot (in memory)</td><td>1.73</td><td>0.05</td><td>0.05</td><td>2.2</td><td>0.79 GB</td></tr><tr><td>RDataLoader eager</td><td>0.51</td><td>3.88</td><td>0.04</td><td>4.74</td><td>0.98 GB</td></tr></table></details></td><td>This benchmark <b>drove a series of optimization PRs</b> leading to the optimization of the eager loading strategy</td><td nowrap>✓ PoC done</td></tr>
<tr><td><b>SHiP - SND@LHC</b></td><td><details><summary><b>Calorimeter PID (CNN)</b></summary><b>Training:</b> Keras<br><b>What is compared:</b> uproot vs RDataLoader, CNN regression of the neutrino energy from detector hit maps (490k values per event)<br><b>Original project:</b> <a href="https://github.com/olantwin/calopid">olantwin/calopid</a><br><b>Rerun it:</b> <a href="https://github.com/siliataider/calopid/tree/rdataloader/rdataloader-benchmark">code and instructions</a> · <a href="https://github.com/siliataider/calopid/compare/main...rdataloader">changes for RDataLoader</a><br><b>Last run:</b> not run yet</details></td><td><b>Intermediate files eliminated</b>: replaces multi-step custom loading, shuffling and splitting logic</td><td nowrap>⟳ in progress</td></tr>
<tr><td><b>Geant4 fast simulation</b></td><td><details><summary><b>Calorimeter shower generation (diffusion transformer)</b></summary><b>Training:</b> PyTorch + Accelerate<br><b>What is compared:</b> HDF5 vs RDataLoader, diffusion model for fast calorimeter shower simulation<br><b>Original project:</b> <a href="https://gitlab.cern.ch/fastsim/diffusion4sim">fastsim/diffusion4sim</a><br><b>Rerun it:</b> <a href="https://github.com/siliataider/diffusion4sim/tree/rdataloader/rdataloader-benchmark">code and instructions</a> · <a href="https://github.com/siliataider/diffusion4sim/compare/master...rdataloader">changes for RDataLoader</a><br><b>Last run:</b> not run yet</details></td><td>HDF5 input replaced by RDataLoader in training and validation</td><td nowrap>⟳ in progress</td></tr>
</table>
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
4. Push. The `dashboard` workflow rebuilds the dashboard above (README table and `assets/` images).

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

`tools/build_dashboard.py` reads these files and `benchmarks.json`, and writes the dashboard at the top of
this README and its images in `assets/`.
