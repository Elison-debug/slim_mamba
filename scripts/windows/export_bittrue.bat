@echo off
setlocal
pushd "%~dp0\..\.."

set "OUT_DIR=%~1"
set "CHECKPOINT=%~2"
if "%OUT_DIR%"=="" (
  echo Usage: scripts\windows\export_bittrue.bat output_dir [checkpoint]
  popd
  exit /b 1
)
if "%CHECKPOINT%"=="" set "CHECKPOINT=artifacts/checkpoints/best_epe_mean.pt"

python -m refactor.bittrue.run_export --out="%OUT_DIR%" --ckpt="%CHECKPOINT%"
set "EXIT_CODE=%ERRORLEVEL%"
popd
exit /b %EXIT_CODE%
