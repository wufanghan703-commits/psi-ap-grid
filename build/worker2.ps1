param(
  [long]$Start, [long]$Stop, [long]$Chunk, [string]$Out, [string]$Lib
)
$ErrorActionPreference = 'Stop'
Add-Type -Path $Lib
$qs = [int[]](3..105)
$sw = [Diagnostics.Stopwatch]::StartNew()
$n = 0
for ([long]$lo = $Start; $lo -lt $Stop; $lo += $Chunk) {
  [long]$hi = [Math]::Min($lo + $Chunk, $Stop)
  $r = [PsiGrid]::Window($lo, $hi, $qs)
  $lines = New-Object System.Text.StringBuilder
  for ($k = 0; $k -lt $qs.Length; $k++) {
    $vals = ($r[$k] | ForEach-Object { [Math]::Round($_, 6) }) -join ','
    [void]$lines.AppendLine('{"lo":' + $lo + ',"hi":' + $hi + ',"q":' + $qs[$k] + ',"s":[' + $vals + ']}')
  }
  Add-Content -Path $Out -Value $lines.ToString().TrimEnd() -Encoding UTF8
  $n++
  Write-Host ("{0} [{1},{2}) {3:F1}s" -f $n, $lo, $hi, $sw.Elapsed.TotalSeconds)
}
Write-Host "DONE chunks=$n total=$($sw.Elapsed.TotalSeconds)s"
