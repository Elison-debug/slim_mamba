@echo off
setlocal EnableExtensions
pushd "%~dp0\..\.."

if not defined PYTHON_EXE set "PYTHON_EXE=python"
set "CHECKPOINT=artifacts/checkpoints/best_epe_mean.pt"
set "FEATURE_ROOT=./data/features/parity_2100"
set "TARGET=eval"
set "EXPORT_DIR=build/bittrue/export"
set "OUTPUT_DIR=eval_bittrue_out/sweep"
set "CPP_BIN=.\build\bittrue\main_full.exe"
set "CPP_BATCH_BIN=.\build\bittrue\main_batch.exe"

if not "%~1"=="" set "OUTPUT_DIR=%~1"
if not "%~2"=="" set "TARGET=%~2"
if not "%~3"=="" set "FEATURE_ROOT=%~3"

"%PYTHON_EXE%" --version >nul 2>&1
if errorlevel 1 (
  echo Python not found: %PYTHON_EXE%
  goto fail
)
if not exist "%CPP_BIN%" (
  echo C++ binary not found: %CPP_BIN%
  echo Run scripts\windows\build_bittrue.bat all first.
  goto fail
)
if not exist "%CPP_BATCH_BIN%" (
  echo C++ batch binary not found: %CPP_BATCH_BIN%
  echo Run scripts\windows\build_bittrue.bat all first.
  goto fail
)
if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

"%PYTHON_EXE%" -m refactor.bittrue.eval_bittrue ^
  --ckpt "%CHECKPOINT%" ^
  --feat_root "%FEATURE_ROOT%" ^
  --target "%TARGET%" ^
  --preload ^
  --case_parallel 2 ^
  --export_dir "%EXPORT_DIR%" ^
  --out_dir "%OUTPUT_DIR%" ^
  --cpp_bin "%CPP_BIN%" ^
  --cpp_batch_bin "%CPP_BATCH_BIN%" ^
  --sweep_case "fake|fake|" ^
  --sweep_case "all_int16|int16|ssm_state=int16,gate=int16" ^
  --sweep_case "all_int8|int8|ssm_state=int8,gate=int8" ^
  --sweep_case "patch_i8_on_i16|int16|patch_embedding=int8,ssm_state=int16,gate=int16" ^
  --sweep_case "inproj_i8_on_i16|int16|in_proj=int8,ssm_state=int16,gate=int16" ^
  --sweep_case "dtproj_i8_on_i16|int16|dt_proj=int8,ssm_state=int16,gate=int16" ^
  --sweep_case "ssmstate_i8_on_i16|int16|ssm_state=int8,gate=int16" ^
  --sweep_case "gate_i8_on_i16|int16|ssm_state=int16,gate=int8" ^
  --sweep_case "outproj_i8_on_i16|int16|out_proj=int8,ssm_state=int16,gate=int16" ^
  --sweep_case "head_fake_on_i16|int16|head=fake,ssm_state=int16,gate=int16"
if errorlevel 1 goto fail

echo Sweep complete: %OUTPUT_DIR%\sweep_summary.csv
popd
exit /b 0

:fail
popd
exit /b 1
