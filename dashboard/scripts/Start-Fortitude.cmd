@echo off
setlocal
title Fortitude - Offline rehearsal
where node.exe >nul 2>&1
if errorlevel 1 (
  echo Install Node.js 22.18 or later before rehearsing.
  pause
  exit /b 1
)
if not exist "%~dp0index.html" (
  echo Open Start-Fortitude.cmd in the built dist folder. See dashboard README for setup.
  pause
  exit /b 1
)
node.exe "%~dp0demo.mjs"
if errorlevel 1 pause
