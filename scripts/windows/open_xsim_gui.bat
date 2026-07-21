@echo off
setlocal
pushd "%~dp0\..\.."

set "STAGE=%~1"
if "%STAGE%"=="" set "STAGE=slim_mamba_four_block_chain"

python final_hw\vivado\run_xsim_stage.py ^
  --stage "%STAGE%" ^
  --case_dir final_hw\cases\mainline ^
  --gui

set "EXIT_CODE=%ERRORLEVEL%"
popd
exit /b %EXIT_CODE%
