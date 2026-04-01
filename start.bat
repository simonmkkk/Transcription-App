@echo off
setlocal enableextensions enabledelayedexpansion

REM Move to script directory
cd /d %~dp0
echo Current directory: %CD%

REM Prefer uv for dependency and environment management
where uv >nul 2>nul || goto no_uv
echo Using uv to sync dependencies...
uv sync || goto err

echo Starting Streamlit with uv...
uv run streamlit run app.py
echo Streamlit exited with code %ERRORLEVEL%
goto end

:no_uv
echo.
echo uv is not installed or not available on PATH.
echo Install uv from https://docs.astral.sh/uv/ and try again.
goto err

:err
echo.
echo Failed to start. See messages above.
echo Press any key to exit...
pause >nul

:end
echo.
echo Done. Press any key to close...
pause >nul
endlocal
