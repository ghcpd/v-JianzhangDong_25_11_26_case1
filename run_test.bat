@echo off
SETLOCAL ENABLEDELAYEDEXPANSION
SET ROOT_DIR=%~dp0
SET LOGDIR=%ROOT_DIR%logs
IF NOT EXIST %LOGDIR% mkdir %LOGDIR%

echo Setting up virtual environment... > "%LOGDIR%\test_run.log"
IF NOT EXIST "%ROOT_DIR%venv" (
    python -m venv "%ROOT_DIR%venv"
)
call "%ROOT_DIR%venv\Scripts\activate.bat"
python -m pip install --upgrade pip >> "%LOGDIR%\test_run.log" 2>&1 || echo Failed to upgrade pip >> "%LOGDIR%\test_run.log"
python -m pip install -r requirements.txt >> "%LOGDIR%\test_run.log" 2>&1
echo Current Dir: %CD% >> "%LOGDIR%\test_run.log"
python --version >> "%LOGDIR%\test_run.log" 2>&1
where python >> "%LOGDIR%\test_run.log" 2>&1

echo Preparing database and environment >> "%LOGDIR%\test_run.log"
python scripts\setup_db.py >> "%LOGDIR%\test_run.log" 2>&1

echo Starting server >> "%LOGDIR%\test_run.log"
start /B python inputs.py
REM give server time to start
PING -n 2 127.0.0.1 >NUL

echo Running tests >> "%LOGDIR%\test_run.log"
python tests/run_tests.py >> "%LOGDIR%\test_run.log" 2>&1
IF %ERRORLEVEL% EQU 0 (
  echo TEST PASSED >> "%LOGDIR%\test_run.log"
  exit /B 0
) ELSE (
  echo TEST FAILED >> "%LOGDIR%\test_run.log"
  exit /B 1
)
