@echo off
setlocal EnableExtensions DisableDelayedExpansion

set /p HU57_535510N_1D=HU57_535510N_1D: 

if "%HU57_535510N_1D%"=="" (
    exit /b 1
)

endlocal & set "HU57_535510N_1D=%HU57_535510N_1D%"
setx HU57_535510N_1D "%HU57_535510N_1D%" >nul
