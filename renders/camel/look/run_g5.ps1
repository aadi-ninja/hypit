# Camel gate 5 on Doflamingo: key frames (all sets) + motion test, hidden, D: only. Usage: powershell -File run_g5.ps1 -Out D:\renders\camel\gates\g5_v001
param([string]$Out = "D:\renders\camel\gates\g5_v001")
$B = "D:\renders\blender\blender.exe"; $L = "D:\renders\camel\repo\renders\camel\look"
New-Item -ItemType Directory -Force -Path $Out, "$Out\motion", "$Out\logs" | Out-Null
$modes = "day","sunset","night","storm","drought","acacia","vein","water"
$procs = @()
foreach ($m in $modes) {
  while (($procs | Where-Object { -not $_.HasExited }).Count -ge 3) { Start-Sleep 2 }
  $procs += Start-Process -FilePath $B -ArgumentList "-b","--factory-startup","--python","$L\keyframes.py","--",$Out,"mode=$m","samples=16","res=1080" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$Out\logs\key_$m.txt" -RedirectStandardError "$Out\logs\key_${m}_err.txt"
}
$procs | Wait-Process
$mp = @()
foreach ($c in "A","B") {
  $mp += Start-Process -FilePath $B -ArgumentList "-b","--factory-startup","--python","$L\motiontest.py","--","$Out\motion","clip=$c","samples=8","res=720" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$Out\logs\motion_$c.txt" -RedirectStandardError "$Out\logs\motion_${c}_err.txt"
}
$mp | Wait-Process
"DONE" | Out-File "$Out\DONE.txt"
