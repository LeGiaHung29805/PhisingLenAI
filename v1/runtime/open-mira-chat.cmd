@echo off
setlocal
set "PLA_MIRA_STACK=1"
set "PLA_V1_JOB_STACK=0"
pushd "%~dp0..\.." || exit /b 1
set "PY=artifacts\runs\app\.venv\Scripts\python.exe"
if not exist "%PY%" goto failed
"%PY%" v1\runtime\stack.py start-mira || goto failed
for /L %%i in (1,1,12) do (
    "%PY%" v1\runtime\stack.py status && goto ready
    timeout /t 5 /nobreak >nul
)
goto failed
:ready
node v1\runtime\mira-check.mjs open-chat || goto failed
popd
exit /b 0
:failed
echo Check the V1 setup in v1\runtime\README.md and the local logs.
popd
pause
exit /b 1
