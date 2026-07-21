from __future__ import annotations

import argparse
import os
import shutil
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RTL_DIR = ROOT / "final_hw" / "rtl"
HW_DIR = ROOT / "final_hw"
TB_DIR = ROOT / "final_hw" / "tb"
RUN_ROOT = ROOT / "final_hw"  / "vivado_runs"
PROJ_IP_GEN_DIR = ROOT / "final_hw" / "project_mamba_final_hw" / "project_mamba_final_hw.gen" / "sources_1" / "ip"


def _vivado_bin() -> Path:
    env = os.environ.get("VIVADO_BIN", "").strip()
    if env:
        p = Path(env)
        if p.exists():
            return p
    for p in [
        Path(r"E:\Xilinx\Vivado\2024.1\bin"),
        Path(r"C:\Xilinx\Vivado\2024.1\bin"),
    ]:
        if p.exists():
            return p
    raise FileNotFoundError("Vivado bin not found. Set VIVADO_BIN to <Vivado>/bin.")


def _lut_src(case_dir: str | None) -> Path:
    candidates = []
    if case_dir:
        case = Path(case_dir).resolve()
        candidates.extend(
            [
                case / "stages" / "sigmoid_unit" / "lut_q016_2048.hex",
                case / "stages" / "slim_mamba_block" / "lut_q016_2048.hex",
            ]
        )
    candidates.extend(
        [
            HW_DIR / "ip" / "sigmoid_lut_q016_2048.hex",
            ROOT / "user" / "data" / "sigmoid_lut_q016_2048.hex",
            ROOT / "sigmoid_lut_q016_2048.hex",
        ]
    )
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError("No in-repo LUT found. Provide --case_dir or place LUT under user/data/.")


def _pick_first_existing(paths: list[Path]) -> Path | None:
    for p in paths:
        if p.exists():
            return p
    return None


def _collect_ip_wrappers() -> list[str]:
    """
    Resolve currently-available Vivado IP simulation wrapper/netlist files.
    Keep this dynamic so the script follows the live project IP set instead
    of stale hardcoded names.
    """
    candidates: list[Path | None] = [
        _pick_first_existing(
            [
                PROJ_IP_GEN_DIR / "axis_register_slice_0" / "hdl" / "axis_infrastructure_v1_1_vl_rfs.v",
            ]
        ),
        _pick_first_existing(
            [
                PROJ_IP_GEN_DIR / "axis_register_slice_0" / "hdl" / "axis_register_slice_v1_1_vl_rfs.v",
            ]
        ),
        _pick_first_existing(
            [
                PROJ_IP_GEN_DIR / "axis_register_slice_0" / "sim" / "axis_register_slice_0.v",
                PROJ_IP_GEN_DIR / "axis_register_slice_0" / "axis_register_slice_0_sim_netlist.v",
            ]
        ),
        _pick_first_existing(
            [
                PROJ_IP_GEN_DIR / "bias_ROM" / "sim" / "bias_ROM.v",
                PROJ_IP_GEN_DIR / "bias_ROM" / "bias_ROM_sim_netlist.v",
            ]
        ),
        _pick_first_existing(
            [
                PROJ_IP_GEN_DIR / "bias2sigmoid_fifo" / "sim" / "bias2sigmoid_fifo.v",
                PROJ_IP_GEN_DIR / "bias2sigmoid_fifo" / "bias2sigmoid_fifo_sim_netlist.v",
            ]
        ),
        _pick_first_existing(
            [
                PROJ_IP_GEN_DIR / "inproj_ht_sram_ip" / "sim" / "inproj_ht_sram_ip.v",
                PROJ_IP_GEN_DIR / "inproj_ht_sram_ip_1" / "sim" / "inproj_ht_sram_ip.v",
                PROJ_IP_GEN_DIR / "inproj_ht_sram_ip" / "inproj_ht_sram_ip_sim_netlist.v",
            ]
        ),
        _pick_first_existing(
            [
                PROJ_IP_GEN_DIR / "inproj_vec_out_sram_ip" / "sim" / "inproj_vec_out_sram_ip.v",
                PROJ_IP_GEN_DIR / "inproj_vec_out_sram_ip" / "inproj_vec_out_sram_ip_sim_netlist.v",
            ]
        ),
        _pick_first_existing(
            [
                PROJ_IP_GEN_DIR / "s_buffer" / "sim" / "s_buffer.v",
                PROJ_IP_GEN_DIR / "s_buffer" / "s_buffer_sim_netlist.v",
            ]
        ),
        _pick_first_existing(
            [
                PROJ_IP_GEN_DIR / "outproj_WBUF_bank_dp" / "sim" / "outproj_WBUF_bank_dp.v",
                PROJ_IP_GEN_DIR / "outproj_WBUF_bank_dp" / "outproj_WBUF_bank_dp_sim_netlist.v",
            ]
        ),
        _pick_first_existing(
            [
                PROJ_IP_GEN_DIR / "slim_WBUF_bank_dp" / "sim" / "slim_WBUF_bank_dp.v",
                PROJ_IP_GEN_DIR / "slim_WBUF_bank_dp" / "slim_WBUF_bank_dp_sim_netlist.v",
            ]
        ),
        _pick_first_existing(
            [
                PROJ_IP_GEN_DIR / "u_xt_rom" / "sim" / "u_xt_rom.v",
                PROJ_IP_GEN_DIR / "u_xt_rom" / "u_xt_rom_sim_netlist.v",
            ]
        ),
    ]
    wrappers = [str(p) for p in candidates if p is not None]
    if not wrappers:
        raise FileNotFoundError(
            f"No IP simulation wrappers found under {PROJ_IP_GEN_DIR}. "
            "Generate local final_hw IP output products first."
        )
    return wrappers


def _stage_cfg(stage: str) -> dict:
    skip_rtl = {
        "slim_mamba_accelerator_shell.v",
    }
    rtl_by_name = {
        p.name: p
        for p in RTL_DIR.rglob("*")
        if p.is_file() and p.suffix in {".sv", ".v"}
    }

    def rtl_file(name: str) -> str:
        try:
            return str(rtl_by_name[name])
        except KeyError as exc:
            raise FileNotFoundError(f"RTL source not found below {RTL_DIR}: {name}") from exc

    all_rtl = sorted(str(p) for name, p in rtl_by_name.items() if name not in skip_rtl)
    ip_wrappers = _collect_ip_wrappers()
    ip_wrappers_no_axis = [p for p in ip_wrappers if "axis_register_slice_0" not in p]
    shared_sources = [*all_rtl, *ip_wrappers]
    shared_sources_no_axis = [*all_rtl, *ip_wrappers_no_axis]
    if stage == "sigmoid_unit":
        return {
            "tb_top": "tb_sigmoid_unit",
            "tb_file": str(TB_DIR / "tb_sigmoid_unit.sv"),
            "sources": shared_sources,
            "xsim_plusargs": [],
            "xvlog_defines": [],
        }
    if stage == "state_update_datapath":
        return {
            "tb_top": "tb_state_update_datapath",
            "tb_file": str(TB_DIR / "tb_state_update_datapath.sv"),
            "sources": shared_sources,
            "xsim_plusargs": [],
            "xvlog_defines": [],
        }
    if stage == "slim_mamba_block":
        return {
            "tb_top": "tb_slim_mamba_block",
            "tb_file": str(TB_DIR / "tb_slim_mamba_block.sv"),
            "sources": shared_sources,
            "xsim_plusargs": [],
            "xvlog_defines": [],
        }
    if stage == "slim_mamba_block_hw_debug":
        return {
            "tb_top": "tb_slim_mamba_block_hw_debug",
            "tb_file": str(TB_DIR / "tb_slim_mamba_block_hw_debug.sv"),
            "sources": shared_sources,
            "xsim_plusargs": [],
            "xvlog_defines": [],
        }
    if stage == "state_update_pipeline_hw_debug":
        return {
            "tb_top": "tb_state_update_pipeline_hw_debug",
            "tb_file": str(TB_DIR / "tb_state_update_pipeline_hw_debug.sv"),
            "sources": shared_sources,
            "xsim_plusargs": [],
            "xvlog_defines": [],
        }
    if stage == "update_coefficient_scheduler_hw_debug":
        return {
            "tb_top": "tb_update_coefficient_scheduler_hw_debug",
            "tb_file": str(TB_DIR / "tb_update_coefficient_scheduler_hw_debug.sv"),
            "sources": [
                *shared_sources,
                rtl_file("update_coefficient_memory_controller.sv"),
                rtl_file("mac_subarray_4x4.sv"),
                rtl_file("mac_array_pipeline.sv"),
                rtl_file("mac_array_reduction_pipeline.sv"),
                rtl_file("mac_reduction_accumulator.sv"),
            ],
            "xsim_plusargs": [],
            "xvlog_defines": [],
        }
    if stage == "slim_mamba_accelerator_shell_ps":
        return {
            "tb_top": "tb_slim_mamba_accelerator_shell_ps",
            "tb_file": str(TB_DIR / "tb_slim_mamba_accelerator_shell_ps.sv"),
            "sources": [
                *shared_sources_no_axis,
                rtl_file("slim_mamba_accelerator_shell.v"),
                rtl_file("slim_mamba_input_stream_loader.v"),
            ],
            "xsim_plusargs": [],
            "xvlog_defines": [],
        }
    if stage == "slim_mamba_four_block_chain":
        return {
            "tb_top": "tb_slim_mamba_four_block_chain",
            "tb_file": str(TB_DIR / "tb_slim_mamba_four_block_chain.sv"),
            "sources": shared_sources,
            "xsim_plusargs": [],
            "xvlog_defines": [],
        }
    if stage == "slim_mamba_streaming_accelerator":
        return {
            "tb_top": "tb_slim_mamba_streaming_accelerator",
            "tb_file": str(TB_DIR / "tb_slim_mamba_streaming_accelerator.sv"),
            "sources": [
                *shared_sources,
                rtl_file("slim_mamba_streaming_accelerator.v"),
                rtl_file("slim_mamba_input_stream_loader.v"),
            ],
            "xsim_plusargs": [],
            "xvlog_defines": [],
        }
    if stage == "slim_mamba_streaming_accelerator_ps":
        return {
            "tb_top": "tb_slim_mamba_streaming_accelerator_ps",
            "tb_file": str(TB_DIR / "tb_slim_mamba_streaming_accelerator_ps.sv"),
            "sources": [
                *shared_sources_no_axis,
                rtl_file("slim_mamba_streaming_accelerator.v"),
                rtl_file("slim_mamba_input_stream_loader.v"),
            ],
            "xsim_plusargs": [],
            "xvlog_defines": [],
        }
    if stage == "state_reset_controller":
        return {
            "tb_top": "tb_state_reset_controller",
            "tb_file": str(TB_DIR / "tb_state_reset_controller.sv"),
            "sources": shared_sources,
            "xsim_plusargs": [],
            "xvlog_defines": [],
        }
    raise ValueError(f"unsupported stage: {stage}")


def _run(cmd: list[str], cwd: Path) -> None:
    print("[xsim]", " ".join(cmd))
    subprocess.run(cmd, cwd=str(cwd), check=True)

def _dedup_paths(paths: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for p in paths:
        if p not in seen:
            seen.add(p)
            out.append(p)
    return out


def main() -> None:
    p = argparse.ArgumentParser(description="Run non-GUI Vivado xsim stage with in-repo relative assets.")
    p.add_argument(
        "--stage",
        required=True,
        choices=[
            "sigmoid_unit",
            "state_update_datapath",
            "slim_mamba_block",
            "slim_mamba_block_hw_debug",
            "state_update_pipeline_hw_debug",
            "update_coefficient_scheduler_hw_debug",
            "slim_mamba_accelerator_shell_ps",
            "slim_mamba_four_block_chain",
            "slim_mamba_streaming_accelerator",
            "slim_mamba_streaming_accelerator_ps",
            "state_reset_controller",
        ],
    )
    p.add_argument("--case_dir", default="", help="Optional hw_debug case dir used to source LUT/mem files.")
    p.add_argument("--run_name", default="", help="Optional run directory name.")
    p.add_argument("--gui", action="store_true")
    p.add_argument("--clean", action="store_true")
    args = p.parse_args()

    vivado_bin = _vivado_bin()
    vivado_root = vivado_bin.parent
    glbl_v = vivado_root / "data" / "verilog" / "src" / "glbl.v"
    cfg = _stage_cfg(args.stage)
    cfg["sources"] = _dedup_paths(cfg["sources"])
    run_name = args.run_name or args.stage
    run_dir = RUN_ROOT / run_name
    if args.clean and run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)

    lut_src = _lut_src(args.case_dir or None)
    shutil.copyfile(lut_src, run_dir / "sigmoid_lut_q016_2048.hex")
    if not PROJ_IP_GEN_DIR.exists():
        raise FileNotFoundError(
            f"IP output dir missing: {PROJ_IP_GEN_DIR}. "
            "Please generate outputs in final_hw/project_mamba_final_hw first."
        )
    for mif in PROJ_IP_GEN_DIR.rglob("*.mif"):
        shutil.copyfile(mif, run_dir / mif.name)

    prj = run_dir / "files.prj"
    with open(prj, "w", encoding="utf-8") as f:
        for src in cfg["sources"]:
            # Keep .v/.sv consistent under xvlog by forcing SV mode for local RTL.
            # Some board-shell wrappers intentionally keep .v extension for IP packager
            # compatibility but still use SV constructs (e.g. string parameters).
            f.write(f'sv work "{src}"\n')
        f.write(f'sv work "{cfg["tb_file"]}"\n')
        if glbl_v.exists():
            f.write(f'verilog work "{glbl_v}"\n')

    tcl = run_dir / "run.tcl"
    case_dir_norm = ""
    case_dir_define = ""
    if args.case_dir:
        case_dir_abs = Path(args.case_dir).resolve()
        case_dir_norm = os.path.relpath(case_dir_abs, run_dir).replace("\\", "/")
        case_dir_define = case_dir_abs.as_posix()
        (case_dir_abs / "rtl_out" / args.stage.replace("_hw_debug", "")).mkdir(parents=True, exist_ok=True)
        (case_dir_abs / "rtl_out" / args.stage).mkdir(parents=True, exist_ok=True)

    if args.stage in {"slim_mamba_block_hw_debug", "state_update_pipeline_hw_debug", "update_coefficient_scheduler_hw_debug"}:
        (run_dir / "tb_hw_debug_case_path.svh").write_text(
            f'`define HW_DEBUG_CASE_DIR "{case_dir_define}"\n', encoding="utf-8"
        )

    plusargs = [arg.format(case_dir=case_dir_norm) for arg in cfg.get("xsim_plusargs", [])]
    xvlog_defines = [arg.format(case_dir=case_dir_norm) for arg in cfg.get("xvlog_defines", [])]
    xsim_testplusargs: list[str] = []
    for arg in plusargs:
        xsim_testplusargs.extend(["--testplusarg", arg])

    if args.gui:
        tcl.write_text("log_wave -recursive *\n", encoding="utf-8")
        xsim_args = [
            cfg["tb_top"],
            "-gui",
            "-wdb",
            f"{cfg['tb_top']}.wdb",
            "-tclbatch",
            "run.tcl",
            "-log",
            "xsim.log",
            *xsim_testplusargs,
        ]
    else:
        tcl.write_text("log_wave -recursive *\nrun all\nexit\n", encoding="utf-8")
        xsim_args = [
            cfg["tb_top"],
            "-wdb",
            f"{cfg['tb_top']}.wdb",
            "-tclbatch",
            "run.tcl",
            "-log",
            "xsim.log",
            *xsim_testplusargs,
        ]

    xvlog_cmd = [str(vivado_bin / "xvlog.bat"), "--sv", "--relax", "-i", "."]
    axis_rs_hdl_dir = PROJ_IP_GEN_DIR / "axis_register_slice_0" / "hdl"
    uses_axis_rs = any("axis_register_slice_0" in src for src in cfg.get("sources", []))
    if uses_axis_rs and axis_rs_hdl_dir.exists():
        xvlog_cmd.extend(["-i", str(axis_rs_hdl_dir)])
    for define in xvlog_defines:
        xvlog_cmd.extend(["-d", define])
    xvlog_cmd.extend(["-prj", "files.prj", "-log", "xvlog.log"])
    _run(xvlog_cmd, run_dir)
    _run(
        [
            str(vivado_bin / "xelab.bat"),
            "--relax",
            "--timescale",
            "1ns/1ps",
            "--debug",
            "typical",
            "-L",
            "xpm",
            "-L",
            "blk_mem_gen_v8_4_8",
            "-L",
            "fifo_generator_v13_2_10",
            "-L",
            "unisims_ver",
            "-L",
            "unimacro_ver",
            "-L",
            "secureip",
            cfg["tb_top"],
            "glbl",
            "-s",
            cfg["tb_top"],
            "-log",
            "xelab.log",
        ],
        run_dir,
    )
    _run([str(vivado_bin / "xsim.bat"), *xsim_args], run_dir)

    print(f"[xsim] done: {run_dir}")


if __name__ == "__main__":
    main()
