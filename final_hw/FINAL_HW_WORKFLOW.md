# RTL Simulation and Synthesis

Run the commands below from the repository root. RTL parameters and fixed-point vectors are stored in `final_hw/cases/mainline`.

## Functional simulation

Four-block Mamba chain:

```powershell
cd final_hw\vivado
python .\run_xsim_stage.py --stage slim_mamba_four_block_chain --clean --case_dir ..\cases\mainline
```

Streaming board interface:

```powershell
cd final_hw\vivado
python .\run_xsim_stage.py --stage slim_mamba_streaming_accelerator --clean --case_dir ..\cases\mainline
```

`tb_slim_mamba_streaming_accelerator.sv` checks continuous frames, frame boundaries, and X/Z states. Set `CHECK_FRAME0_GOLDEN=1` to enable sample-by-sample checking for the first frame.

To launch XSIM in GUI mode from Windows:

```powershell
scripts\windows\open_xsim_gui.bat slim_mamba_four_block_chain
```

## Synthesis

Run a multi-period synthesis sweep with IP stubs:

```powershell
cd final_hw\vivado
python .\run_synth_sweep.py --tops slim_mamba_four_block_chain slim_mamba_streaming_accelerator --ip_mode stub --periods 10 8 6
```

Reports are written to `final_hw/synth_runs/<top>_p<period>`, including `timing_summary.rpt`, `utilization.rpt`, and the post-synthesis checkpoint.

## Synthesis results

Tool: Vivado 2024.1. Device: `xczu9eg-ffvb1156-2-e`. The table reports post-synthesis timing estimates.

| Top | Period | Target frequency | WNS | TNS | LUTs | Registers | BRAM tiles | DSPs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `slim_mamba_four_block_chain` | 10 ns | 100 MHz | +4.115 ns | 0 ns | 47,585 | 53,197 | 10 | 496 |
| `slim_mamba_four_block_chain` | 6 ns | 166.7 MHz | +0.115 ns | 0 ns | 47,585 | 53,197 | 10 | 496 |
| `slim_mamba_streaming_accelerator` | 10 ns | 100 MHz | +4.139 ns | 0 ns | 57,198 | 70,097 | 156 | 496 |

All three synthesis runs meet their timing constraints. Relative to the selected device, the four-block chain uses 17.36% of LUTs, 9.70% of registers, 1.10% of BRAM, and 19.68% of DSPs. The streaming interface uses 20.87% of LUTs, 12.79% of registers, 17.11% of BRAM, and 19.68% of DSPs.

These values are synthesis estimates. Implementation timing and resource use are reported separately by the Vivado implementation flow.
