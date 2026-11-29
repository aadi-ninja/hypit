# Usage: Start-Process powershell -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-NoExit','-File','eta_window.ps1'   (always-on-top ETA window reading D:enders\eta.json every 5 s)
$Host.UI.RawUI.WindowTitle = 'Beaver round 3 ETA'
try { $Host.UI.RawUI.WindowSize = New-Object System.Management.Automation.Host.Size(64, 18) } catch {}
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W { [DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();
 [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int cx, int cy, uint f); }
"@
[void][W]::SetWindowPos([W]::GetConsoleWindow(), [IntPtr](-1), 0, 0, 0, 0, 0x0003)
while ($true) {
  try {
    $e = Get-Content 'D:\renders\eta.json' -Raw | ConvertFrom-Json
    Clear-Host
    Write-Host '  BEAVER ROUND 3' -ForegroundColor Yellow
    Write-Host ('  Stage : ' + $e.stage) -ForegroundColor Cyan
    foreach ($s in $e.stage_list) { $m = if ($s.done) { '[x]' } elseif ($s.name -eq $e.stage) { '[>]' } else { '[ ]' }; Write-Host ("   $m " + $s.name) }
    if ($e.stage -like 'Render*') {
      $p = if ($e.frames_total -gt 0) { [double]$e.frames_done / $e.frames_total } else { 0 }
      $w = 40; $f = [int]($p * $w)
      Write-Host ('  [' + ('#' * $f) + ('-' * ($w - $f)) + ('] {0:P0}' -f $p))
      Write-Host ('  Frames: ' + $e.frames_done + ' / ' + $e.frames_total + '   ' + $e.sec_per_frame + ' s/frame')
    }
    if ($e.started_at) { $el = (Get-Date) - [datetime]$e.started_at; Write-Host ('  Elapsed : {0:hh\:mm\:ss}' -f $el) }
    $ts = [TimeSpan]::FromSeconds([int]$e.eta_seconds)
    Write-Host ('  ETA     : {0:hh\:mm\:ss} left' -f $ts) -ForegroundColor Green
    Write-Host ('  Finish  : ' + $e.eta_finish_local) -ForegroundColor Green
    Write-Host ('  (updated ' + $e.updated_at + ')') -ForegroundColor DarkGray
  } catch { Write-Host 'waiting for eta.json...' }
  Start-Sleep -Seconds 5
}
