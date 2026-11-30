# ETA window: always on top, one progress bar per step, remaining per step, total + finish time (IST), and why the ETA moved.
# Usage:  Start-Process powershell -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-NoExit','-File','D:/renders/hypit/renders/beaver-v3/tools/eta_window.ps1'
# Needs eta_daemon.py running (it writes D:/renders/eta.json). Change the window title on the next line per video.
param([string]$Dir = 'D:\renders', [string]$Title = 'ETA')
$Host.UI.RawUI.WindowTitle = $Title
try { $Host.UI.RawUI.BufferSize = New-Object System.Management.Automation.Host.Size(78, 300); $Host.UI.RawUI.WindowSize = New-Object System.Management.Automation.Host.Size(78, 24) } catch {}
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W { [DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();
 [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int cx, int cy, uint f); }
"@
[void][W]::SetWindowPos([W]::GetConsoleWindow(), [IntPtr](-1), 0, 0, 0, 0, 0x0003)
function mm($s) { $t = [TimeSpan]::FromSeconds([int]$s); if ($t.TotalHours -ge 1) { '{0:h\:mm\:ss}' -f $t } else { '{0:mm\:ss}' -f $t } }
while ($true) {
  try {
    $e = Get-Content (Join-Path $Dir 'eta.json') -Raw | ConvertFrom-Json
    Clear-Host
    Write-Host ('  ' + $e.title) -ForegroundColor Yellow
    foreach ($r in $e.rows) {
      $w = 22; $f = [int]([double]$r.pct * $w); $bar = ('#' * $f) + ('-' * ($w - $f))
      $c = if ($r.status -eq 'done') { 'DarkGreen' } elseif ($r.status -eq 'running') { 'Cyan' } else { 'Gray' }
      $tail = if ($r.status -eq 'done') { 'done in ' + (mm $r.elapsed_s) } elseif ($r.status -eq 'running') { (mm $r.elapsed_s) + ' in, ' + (mm $r.remaining_s) + ' left' } else { '~' + (mm $r.remaining_s) }
      Write-Host ('  {0,-15} [{1}] {2,4:P0}  {3}' -f $r.name, $bar, [double]$r.pct, $tail) -ForegroundColor $c
      if ($r.detail) { Write-Host ('                   ' + $r.detail) -ForegroundColor DarkGray }
    }
    Write-Host ''
    Write-Host ('  TOTAL LEFT : ' + (mm $e.total_remaining_s) + '    finish ~ ' + $e.finish_ist) -ForegroundColor Green
    foreach ($h in $e.history) { Write-Host ('  ' + $h.at + '  ETA ' + $h.old + ' -> ' + $h.new + '  (' + $h.why + ')') -ForegroundColor DarkYellow }
    Write-Host ('  (updated ' + $e.updated + ')') -ForegroundColor DarkGray
  } catch { Write-Host 'waiting for eta.json...' }
  Start-Sleep -Seconds 3
}
