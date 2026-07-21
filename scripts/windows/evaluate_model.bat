@echo off
setlocal
pushd "%~dp0\..\.."

if /I not "%~1"=="parity" goto usage
if /I "%~2"=="train" goto run
if /I "%~2"=="eval" goto run
if /I "%~2"=="test" goto run
goto usage

:run
python -m refactor.core.eval ^
  --feat_root=./data/features/parity_2100 ^
  --ckpt=./artifacts/checkpoints/best_epe_mean.pt ^
  --target=%~2 --out_dir=./eval_out/parity_%~2 ^
  --dont_save_calib_ckpt --preload
set "EXIT_CODE=%ERRORLEVEL%"
popd
exit /b %EXIT_CODE%

:usage
echo Usage: scripts\windows\evaluate_model.bat parity train^|eval^|test
popd
exit /b 1
