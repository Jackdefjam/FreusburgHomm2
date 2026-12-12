@echo off
rem Startet fheroes2 mit dem Volk Freusburg in der Voelkerwahl (Testschalter, Arbeitsplan A3/A5).
cd /d "%~dp0"
set FREUSBURG_TESTVOLK=1
start "" fheroes2.exe
