@echo off
setlocal

echo ========================================================
echo  DrySynth37 - SMK-37 Elite Firmware Builder (WSL2)
echo ========================================================

set "DIST_WIN=%~dp0dist"
if not exist "%DIST_WIN%" mkdir "%DIST_WIN%"

echo.
echo [1/3] Building SMK-37 Elite firmware in WSL2 (~/src/smk37-synth)...
wsl -d Ubuntu -- bash -lc "source ~/.bashrc; source ~/.venv-fw/bin/activate; cd ~/src/smk37-synth && FELUCCA_JUNO=1 BOARD=smk37 MODEL=elite sh build.sh"
if errorlevel 1 (
    echo.
    echo [ERROR] Build failed!
    exit /b 1
)

echo.
echo [2/3] Verifying .fwsc package with fwsc_check.py...
wsl -d Ubuntu -- bash -lc "cd ~/src/smk37-synth && python3 -I /mnt/c/Develop/github/SMK37/smk37_skill/scripts/fwsc_check.py build/drysynth-smk37-elite.fwsc --expect-model=SMK-37\ Elite"
if errorlevel 1 (
    echo.
    echo [ERROR] Package verification failed!
    exit /b 1
)

echo.
echo [3/3] Copying package and SHA256SUMS to devops\dist\...
wsl -d Ubuntu -- bash -lc "cd ~/src/smk37-synth && cp build/drysynth-smk37-elite.fwsc /mnt/c/Develop/github/SMK37/devops/dist/ && sha256sum build/drysynth-smk37-elite.fwsc > /mnt/c/Develop/github/SMK37/devops/dist/SHA256SUMS"
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to copy package to devops\dist\
    exit /b 1
)

echo.
echo ========================================================
echo  SUCCESS: devops\dist\drysynth-smk37-elite.fwsc is ready!
echo ========================================================
type "%DIST_WIN%\SHA256SUMS"
endlocal
