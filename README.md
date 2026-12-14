# RDataLoader benchmarks

Real training workflows, each run once with its original data loading and once with ROOT's
[`RDataLoader`](https://root.cern/doc/master/group__Py__ML.html), using the latest ROOT from
`pip install root`.

Dashboard: https://siliataider.github.io/rdataloader-benchmarks/

<!-- dashboard:start -->
| Benchmark | Upstream | What is compared | Last run | Result |
|---|---|---|---|---|
| [ALICE TPC PID](https://github.com/siliataider/alice-tpc-pid/tree/rdataloader/rdataloader-benchmark) | Christian Sonnabend | TODO | not run yet |  |
| [NEEDLE](https://github.com/siliataider/needle-sbi/tree/rdataloader/rdataloader-benchmark) | [needle-sbi/needle-sbi](https://github.com/needle-sbi/needle-sbi) | TODO | not run yet |  |
| [MLPF](https://github.com/siliataider/particleflow/tree/rdataloader/rdataloader-benchmark) | [jpata/particleflow](https://github.com/jpata/particleflow) | TODO | not run yet |  |
| [AdvSND calopid](https://github.com/siliataider/calopid/tree/rdataloader/rdataloader-benchmark) | [olantwin/calopid](https://github.com/olantwin/calopid) | TODO | not run yet |  |
| [diffusion4sim (CaloDiT)](https://github.com/siliataider/diffusion4sim/tree/rdataloader/rdataloader-benchmark) | [fastsim/diffusion4sim (CERN GitLab)](https://gitlab.cern.ch/fastsim/diffusion4sim) | TODO | not run yet |  |
| [SUSY PNN (ATLAS Open Data)](https://github.com/siliataider/susy-pnn/tree/rdataloader/rdataloader-benchmark) | Martin Foll | TODO | not run yet |  |
| [OpenFastML](https://github.com/siliataider/OpenFastML/tree/rdataloader/rdataloader-benchmark) | [JazzyJonah/OpenFastML (fork of solarisu/OpenFastML)](https://github.com/solarisu/OpenFastML) | TODO | not run yet |  |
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
