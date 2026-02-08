@echo off
REM Docker Quick Commands for Windows PowerShell
REM Save this as docker-commands.bat
REM Usage: docker-commands.bat [command]

setlocal enabledelayedexpansion
set PROJECT_ROOT=C:\Users\Isadora Gatto\2025-2B-T14-SI08-G03
set PROFILE=--profile test

if "%1"=="" goto help
if "%1"=="build" goto build
if "%1"=="test-simple" goto test_simple
if "%1"=="test-verbose" goto test_verbose
if "%1"=="test-etl-only" goto test_etl_only
if "%1"=="shell" goto shell
if "%1"=="clean" goto clean
if "%1"=="coverage" goto coverage
if "%1"=="ps" goto ps
if "%1"=="help" goto help

echo Unknown command: %1
goto help

:build
echo.
echo Packaging 📦 Building Docker image...
echo.
cd /d "%PROJECT_ROOT%"
docker-compose build
goto end

:test_simple
echo.
echo Testing 🧪 Running tests (simple)...
echo.
cd /d "%PROJECT_ROOT%"
docker-compose run --rm %PROFILE% etl-tests
goto end

:test_verbose
echo.
echo Testing 🧪 Running tests (verbose with coverage)...
echo.
cd /d "%PROJECT_ROOT%"
docker-compose run --rm %PROFILE% etl-tests ^
  poetry run pytest -v --cov=src/etl_utils --cov-report=term-missing tests/
goto end

:test_etl_only
echo.
echo Testing 🧪 Running ETL tests only...
echo.
cd /d "%PROJECT_ROOT%"
docker-compose run --rm %PROFILE% etl-tests ^
  poetry run pytest -v tests/test_etl_utils.py --cov=src/etl_utils
goto end

:shell
echo.
echo Tooling 🔧 Opening container shell...
echo.
cd /d "%PROJECT_ROOT%"
docker-compose run --rm %PROFILE% etl-tests bash
goto end

:clean
echo.
echo Cleanup 🗑️  Removing Docker artifacts...
echo.
cd /d "%PROJECT_ROOT%"
docker-compose down -v
for /f %%i in ('docker images -q dataapp_etl-tests 2^>nul') do docker rmi %%i 2>nul
echo.
echo ✅ Clean complete
goto end

:coverage
echo.
echo Opening coverage report...
echo.
if exist "%PROJECT_ROOT%\htmlcov\index.html" (
  start "%PROJECT_ROOT%\htmlcov\index.html"
) else (
  echo ❌ Coverage report not found. Run tests first.
)
goto end

:ps
echo.
echo Listing running containers...
echo.
cd /d "%PROJECT_ROOT%"
docker-compose ps
goto end

:help
echo.
echo Docker Quick Commands for ETL Testing
echo =====================================
echo.
echo Usage: docker-commands.bat [command]
echo.
echo Available commands:
echo.
echo   build          - Build Docker image
echo   test-simple    - Run tests (simple output^)
echo   test-verbose   - Run tests (verbose with coverage^)
echo   test-etl-only  - Run only ETL tests
echo   shell          - Open container shell (for debugging^)
echo   clean          - Remove Docker containers and images
echo   coverage       - Open HTML coverage report in browser
echo   ps             - List running containers
echo   help           - Show this help message
echo.
echo Examples:
echo   docker-commands.bat build
echo   docker-commands.bat test-verbose
echo   docker-commands.bat shell
echo.

:end
endlocal
