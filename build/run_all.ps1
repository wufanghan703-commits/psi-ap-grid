$ErrorActionPreference = 'Stop'
$tmp = Join-Path $env:TEMP 'gcert'
$N = 8; $span = 125; $base = [long]10000000000; $chunk = [long]1000000000
New-Item -ItemType Directory -Force "$tmp\out" | Out-Null
$procs = @()
for ($i = 0; $i -lt $N; $i++) {
  $start = $base + $i * $span * $chunk
  $stop  = $start + $span * $chunk
  $args = @('-NoProfile','-ExecutionPolicy','Bypass','-File',"$tmp\worker2.ps1",'-Start',$start,'-Stop',$stop,'-Chunk',$chunk,'-Out',"$tmp\out\part_$i.jsonl",'-Lib',"$tmp\PsiGrid.cs")
  $procs += Start-Process -FilePath 'powershell' -ArgumentList $args -RedirectStandardOutput "$tmp\out\part_$i.log" -RedirectStandardError "$tmp\out\part_$i.err" -PassThru -WindowStyle Hidden
}
$procs | ForEach-Object { $_.WaitForExit() }
Write-Host 'all workers done'
