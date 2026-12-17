@echo off
setlocal
cd /d "%~dp0"
echo ============================================
echo  Cherry Cosmetics wird gebaut ...
echo  (beim ersten Mal dauert das einige Minuten)
echo ============================================
call gradlew.bat build
if errorlevel 1 (
  echo.
  echo ############################################
  echo  BUILD FEHLGESCHLAGEN
  echo  Bitte den Text oben als Screenshot schicken.
  echo ############################################
  pause
  exit /b 1
)
if not exist FERTIG mkdir FERTIG
copy /Y "build\libs\cherry-cosmetics-1.0.0.jar" "FERTIG\" >nul
echo.
echo ============================================
echo  FERTIG! Die Mod liegt im Ordner FERTIG:
echo  cherry-cosmetics-1.0.0.jar
echo ============================================
explorer FERTIG
pause
