# C++ Bit-True Inference

This directory contains the C++ fixed-point inference implementation for Slim Mamba. It loads exported model parameters and executes the forward pass using the deployment numerical rules.

## Files

- `reference_quant_int8.hpp`: quantization, rounding, and saturation operations.
- `ref_infer.hpp` and `ref_infer.cpp`: model loading and forward inference.
- `main_full.cpp`: complete single-sample inference.
- `main_batch.cpp`: batched inference.
- `main_block0_y.cpp`: first-block intermediate-output check.
- `io_utils.hpp`: NPY and text-file input.

## Build

Run from the repository root:

```powershell
scripts\windows\build_bittrue.bat all
```

The build produces:

```text
build/bittrue/main_full.exe
build/bittrue/main_batch.exe
build/bittrue/main_block0_y.exe
```

## Inference modes

`main_full.exe` accepts:

```text
--mode fake
--mode int8
--mode int16
--overrides role=mode,...
--verbose
```

Examples:

```powershell
build\bittrue\main_full.exe build\bittrue\export\export.json sample.npy 2100 --mode int16
build\bittrue\main_full.exe build\bittrue\export\export.json sample.npy 2100 --mode int16 --overrides dt_proj=int8,gate=int8
```
