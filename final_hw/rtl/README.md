# Slim-Mamba RTL

The RTL tree follows the accelerator hierarchy and terminology used in the Slim-Mamba architecture.

## Directory structure

- `system/`: accelerator shells, the Four-Block Slim-Mamba Chain, inter-block control, stream loading, and interface adapters.
- `block/`: the Slim-Mamba Block, its controller and wrapper, RMSNorm, SiLU gating, and output bias processing.
- `projection/`: input- and output-projection schedulers, projection memories, weight buffers, and stream capture logic.
- `state_update/`: the Update-Coefficient Scheduler, State-Update Pipeline, sigmoid and gated-update units, state storage, reset control, and runtime scaling.
- `compute/mac_array/`: the MAC Array Manager, Shared 4×4×4 MAC Array, processing elements, reduction pipelines, and accumulators.
- `compute/`: shared fixed-point arithmetic units, including requantization, element-wise operations, and division.
- `memory/`: storage shared across functional stages, including quantization-scale memory.
- `common/`: protocol and buffering primitives shared by the complete design.

## Architecture entry points

- `system/slim_mamba_streaming_accelerator.v`: streaming accelerator top level.
- `system/slim_mamba_accelerator_shell.v`: board-facing accelerator shell.
- `system/slim_mamba_four_block_chain.sv`: Four-Block Slim-Mamba Chain.
- `block/slim_mamba_block.sv`: one Slim-Mamba Block.

The main data path uses 16-bit fixed-point values, 32-bit accumulators, and eight fractional bits. The sigmoid lookup table is stored at `final_hw/ip/sigmoid_lut_q016_2048.hex`. Block parameters and verification vectors are stored below `final_hw/cases/mainline/stages`.

Vivado IP configurations and simulation models are stored in `final_hw/ip`. Simulation and synthesis commands are documented in `final_hw/FINAL_HW_WORKFLOW.md`.
