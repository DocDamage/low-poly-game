@echo off
rem Starts Lowpoly World Builder with Godot 4.7.2 (standard, non-.NET build).
rem Set GODOT_EXE to use a Godot executable somewhere else.
setlocal
set "GODOT=%GODOT_EXE%"
if "%GODOT%"=="" set "GODOT=%USERPROFILE%\OneDrive\Desktop\Godot_v4.7.2-stable_win64.exe"
if not exist "%GODOT%" set "GODOT=%USERPROFILE%\Desktop\Godot_v4.7.2-stable_win64.exe"
if not exist "%GODOT%" (
  echo Godot 4.7.2 was not found.
  echo Set GODOT_EXE to the full path of Godot_v4.7.2-stable_win64.exe, for example:
  echo   set GODOT_EXE=C:\Tools\Godot_v4.7.2-stable_win64.exe
  pause
  exit /b 1
)
start "" "%GODOT%" --path "%~dp0." %*
