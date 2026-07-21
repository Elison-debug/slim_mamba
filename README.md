# Slim Mamba for Wireless Positioning

This repository implements a Slim Mamba model for wireless positioning on the LuViRA dataset. It includes data preprocessing, model training and evaluation, bit-true inference, FPGA RTL simulation, and synthesis.

The released configuration is:

- Feature set: `parity_2100`
- Input dimension: `Din=2100`
- Sequence length: `K=2`
- Patch configuration: `patch_len=2, stride=2`
- Model checkpoint: `artifacts/checkpoints/best_epe_mean.pt`
- RTL test data: `final_hw/cases/mainline`

## Environment

Create and activate a Python 3.10 Conda environment:

```powershell
conda create -n mamba python=3.10
conda activate mamba
```

Install PyTorch. The following command uses CUDA 12.9; select the appropriate PyTorch build for other CUDA versions or CPU-only systems.

```powershell
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu129
```

Install the remaining Python dependencies:

```powershell
pip install einops numpy pandas scipy matplotlib tqdm
```

The bit-true C++ programs are compiled with the Microsoft Visual Studio 2022 Community MSVC toolchain. The default toolchain path is:

```text
C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat
```

Set `VSVCVARS` before running the build wrapper if the MSVC toolchain is installed elsewhere.

RTL simulation and synthesis use Vivado 2024.1. If Vivado is not available on `PATH`, define `VIVADO_BIN`:

```powershell
$env:VIVADO_BIN = "E:\Xilinx\Vivado\2024.1\bin"
```

## Windows command wrappers

Windows batch entry points are stored in `scripts/windows`. Each wrapper locates the repository root automatically, so it may be launched from any working directory.

| Script | Purpose |
| --- | --- |
| `prepare_data.bat` | Generate the `parity_2100` feature set. |
| `train_model.bat` | Train the released model configuration. |
| `evaluate_model.bat` | Evaluate a checkpoint on a selected split. |
| `test_model.bat` | Produce per-grid test results. |
| `export_bittrue.bat` | Export a checkpoint for bit-true inference. |
| `build_bittrue.bat` | Compile the C++ inference programs. |
| `run_bittrue_sweep.bat` | Run the validation precision sweep. |
| `run_bittrue_test.bat` | Run the selected test precision modes. |
| `open_vivado_project.bat` | Open the included Vivado project. |
| `open_xsim_gui.bat` | Build and open an XSIM stage in GUI mode. |

## Data preparation

Download the [LuViRA Dataset](https://github.com/ilaydayaman/LuViRA_Dataset) and arrange the source data as follows:

```text
data/
├── radio/
└── truth/
```

Generate the training, validation, and test features:

```powershell
scripts\windows\prepare_data.bat parity
```

The generated feature layout is:

```text
data/features/parity_2100/
├── npy/
├── json/
└── stats_train.npz
```

The `npy` directory contains feature, coordinate, and timestamp arrays. The `json` directory contains split metadata and window indices. `stats_train.npz` contains normalization statistics calculated from the training split.

## Training and evaluation

Train the released configuration:

```powershell
scripts\windows\train_model.bat parity
```

Checkpoints are written to `artifacts/checkpoints`. `best_epe_mean.pt` is selected by mean positioning error on the validation split and is used by the evaluation and deployment flows.

Run validation evaluation:

```powershell
scripts\windows\evaluate_model.bat parity eval
```

Run per-grid test evaluation:

```powershell
scripts\windows\test_model.bat parity test
```

Evaluation outputs include positioning-error metrics, prediction arrays, error distributions, trajectory plots, and per-grid heatmaps. They are written to `eval_out` and `test_out`.

## Bit-true inference

Export the model and compile the C++ inference programs:

```powershell
scripts\windows\export_bittrue.bat build\bittrue\export
scripts\windows\build_bittrue.bat all
```

Run the validation precision sweep and test configurations:

```powershell
scripts\windows\run_bittrue_sweep.bat
scripts\windows\run_bittrue_test.bat
```

The wrappers use `python` from the active Conda environment. Set `PYTHON_EXE` to select a different Python executable.

## RTL simulation

`final_hw/cases/mainline` contains the exported parameters and stage-level fixed-point vectors used by the RTL testbenches.

```powershell
cd final_hw\vivado
python .\run_xsim_stage.py --stage slim_mamba_four_block_chain --clean --case_dir ..\cases\mainline
python .\run_xsim_stage.py --stage slim_mamba_streaming_accelerator --clean --case_dir ..\cases\mainline
```

The Windows GUI wrapper can open either stage:

```powershell
scripts\windows\open_xsim_gui.bat slim_mamba_four_block_chain
```

Simulation commands, synthesis commands, and reported synthesis results are documented in `final_hw/FINAL_HW_WORKFLOW.md`.

## Repository layout

```text
artifacts/checkpoints/        Model checkpoints
scripts/windows/              Windows command wrappers
refactor/core/                Model, training, and evaluation code
refactor/datasets/            Data preprocessing and dataset loading
refactor/quant/               Quantized operators and C++ extension
refactor/bittrue/             Fixed-point export and numerical validation
refactor/vectors/             Test-vector utilities
tools/                        Quantization analysis and model statistics
final_hw/rtl/system/             Accelerator and Four-Block Chain integration
final_hw/rtl/block/              Slim-Mamba Block integration
final_hw/rtl/projection/         Input and output projection stages
final_hw/rtl/state_update/       State-update and coefficient-processing stages
final_hw/rtl/compute/            Shared arithmetic and MAC-array implementation
final_hw/rtl/memory/             Shared parameter storage
final_hw/rtl/common/             Shared stream and buffering primitives
final_hw/tb/                  RTL testbenches
final_hw/ip/                  Vivado IP configurations and simulation models
final_hw/vivado/              XSIM and synthesis utilities
final_hw/cases/mainline/      RTL parameters and stage-level vectors
```

## Dataset

Download and licensing information for LuViRA is provided by the [LuViRA Dataset project](https://github.com/ilaydayaman/LuViRA_Dataset).
