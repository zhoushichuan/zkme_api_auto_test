@echo off
cd /d "%~dp0"
"D:\SoftWareInstalled\python\python.exe" send_bug_report.py >> run_bug_report.log 2>&1
