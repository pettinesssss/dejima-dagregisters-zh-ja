# running chains.  usage: powershell -File tools/ps.ps1
Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^python' -and $_.CommandLine -match 'run_stage|sol_|qa_|after_s1|names' } | ForEach-Object { "$($_.ProcessId) $($_.CreationDate) $($_.CommandLine -replace '^.*python.exe"? ','')" }
