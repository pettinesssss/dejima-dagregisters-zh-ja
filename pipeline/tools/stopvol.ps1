# stops the chain of a volume (also while it waits to submit; check data/03_batches for a .job first).  usage: powershell -File tools/stopvol.ps1 098
$v = $args[0]
foreach ($pat in "vol_[ab]\.sh $v$", "sol_numbers\.py $v$", "run_stage\.py s\d $v ") { Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match $pat } | ForEach-Object { taskkill /PID $_.ProcessId /T /F | Out-Null; "stopped " + $_.ProcessId } }
