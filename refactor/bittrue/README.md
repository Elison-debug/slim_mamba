# Bit-True Inference

This directory implements fixed-point model export, Python fixed-point execution, C++ inference, and stage-level comparison with RTL outputs.

## Numerical rules

- Weights use per-channel symmetric quantization.
- Activations use per-tensor quantization.
- Multiply-accumulate operations use 32-bit accumulators.
- Requantization uses round-to-nearest-even followed by saturation.
- Sigmoid and SiLU use lookup tables.
- The main RTL data path uses signed 16-bit Q8.8 values.

Mixed-precision execution supports `fake`, `int8`, and `int16` modes. Precision can also be overridden by compute role, including `patch_embedding`, `in_proj`, `dt_proj`, `ssm_state`, `gate`, `out_proj`, and `head`.

## Files

- `config.py`: quantization and export configuration.
- `pack.py`: parameter, scale, and lookup-table export.
- `run_export.py`: checkpoint export entry point.
- `eval_bittrue.py`: dataset-level Python and C++ comparison.
- `eval_hw_like_full.py`: Python implementation of the hardware execution order.
- `export_hw_debug.py`: stage-level RTL parameter and vector export.
- `cpp/`: C++ fixed-point inference programs.

## Model configuration

The default checkpoint is `artifacts/checkpoints/best_epe_mean.pt`:

```text
Din=2100
K=2
proj_dim=64
d_model=128
n_layer=4
patch_len=2
stride=2
feat_root=data/features/parity_2100
```

## Export and evaluation

Run these commands from the repository root:

```powershell
scripts\windows\export_bittrue.bat build\bittrue\export
scripts\windows\build_bittrue.bat all
scripts\windows\run_bittrue_sweep.bat
scripts\windows\run_bittrue_test.bat
```

Results are written to `eval_bittrue_out`. Each `sweep_summary.csv` records positioning metrics and Python/C++ numerical differences for the selected precision modes.
