@echo off
setlocal
pushd "%~dp0\..\.."

if /I not "%~1"=="parity" (
  echo Usage: scripts\windows\train_model.bat parity
  popd
  exit /b 1
)

python -m refactor.core.train ^
  --feat_root=./data/features/parity_2100 ^
  --out_dir=./artifacts/checkpoints ^
  --Din=2100 --K=2 ^
  --proj_dim=64 --d_model=128 --n_layer=4 ^
  --patch_len=2 --stride=2 ^
  --batch_size=32 --epochs=20 --lr=3e-4 --lr_schedule=cosine ^
  --workers=4 --prefetch=4 --amp --pe_off --preload

set "EXIT_CODE=%ERRORLEVEL%"
popd
exit /b %EXIT_CODE%
