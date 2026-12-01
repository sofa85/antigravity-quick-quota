@echo off
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe'\" | Where-Object { $_.CommandLine -like '*agy_quick_quota.pyw*' -or $_.CommandLine -like '*agy_quota_macro.pyw*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
