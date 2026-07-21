@echo off
setlocal
pushd "%~dp0\..\.."

if not defined VIVADO_BIN set "VIVADO_BIN=E:\Xilinx\Vivado\2024.1\bin"
set "PROJECT=final_hw\project_mamba_final_hw\project_mamba_final_hw.xpr"

if not exist "%VIVADO_BIN%\vivado.bat" (
  echo Vivado not found: %VIVADO_BIN%\vivado.bat
  popd
  exit /b 1
)
if not exist "%PROJECT%" (
  echo Vivado project not found: %PROJECT%
  popd
  exit /b 1
)

call "%VIVADO_BIN%\vivado.bat" "%PROJECT%"
set "EXIT_CODE=%ERRORLEVEL%"
popd
exit /b %EXIT_CODE%
