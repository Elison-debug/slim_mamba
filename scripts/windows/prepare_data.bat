@echo off
setlocal
pushd "%~dp0\..\.."

if /I not "%~1"=="parity" (
  echo Usage: scripts\windows\prepare_data.bat parity
  popd
  exit /b 1
)

python -m refactor.datasets.preprocess_logo ^
  --out_dir=./data/features/parity_2100 ^
  --logo_holdout_gids=109,125 ^
  --logo_test_gids=102,104,106,108,110,112,114,116,118,122,124,126,128,130,132,134,136,138,140,142,144,146,148,150,152,154,156,158,160,162,164,166,168,170,172,174,176 ^
  --taps=10 --fps=100 --phase_center --ori --power

set "EXIT_CODE=%ERRORLEVEL%"
popd
exit /b %EXIT_CODE%
