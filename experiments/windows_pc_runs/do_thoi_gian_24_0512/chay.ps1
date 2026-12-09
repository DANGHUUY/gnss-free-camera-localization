# May nguoi dung: tao 1 phien Colab CPU, tai goi, khoi chay do lap, cho xong, tai ket qua, tat phien.
param([Parameter(Mandatory = $true)][string]$Phien)
$ErrorActionPreference = 'Continue'
$env:PYTHONIOENCODING = 'utf-8'
$c = "colab"
$H = $PSScriptRoot
$T = Split-Path $H -Parent
$parts = Get-ChildItem "$T\huong_1_4\colab_24_som\goi\parts" -Filter "bm.part*" | Sort-Object Name
& $c new -s $Phien
if ($LASTEXITCODE -ne 0) { "KHONG TAO DUOC PHIEN"; exit 1 }
$n = 0
foreach ($p in $parts) {
    & $c upload -s $Phien $p.FullName "/content/$($p.Name)" | Out-Null
    if ($LASTEXITCODE -ne 0) { & $c upload -s $Phien $p.FullName "/content/$($p.Name)" | Out-Null }
    if ($LASTEXITCODE -ne 0) { "LOI TAI $($p.Name)"; & $c stop -s $Phien; exit 1 }
    $n++
}
"tai xong $n manh"
& $c upload -s $Phien "$T\chay_lai_nhan_xanh_0512\dau_vao_xanh.json" /content/dau_vao_xanh.json
& $c upload -s $Phien "$H\do_lap.py" /content/do_lap.py
& $c exec -s $Phien -f "$H\cai_dat.py" --timeout 600
$o = ""
for ($i = 0; $i -lt 6; $i++) {
    $o = & $c exec -s $Phien -f "$H\xem.py" --timeout 120 | Out-String
    if ($o -cmatch 'XONG 1|Traceback|FAILED') { break }
    if ($LASTEXITCODE -ne 0) { "exec loi $LASTEXITCODE"; break }
}
$o
$ra = "$H\ket_qua_$Phien"
New-Item -ItemType Directory -Force $ra | Out-Null
& $c download -s $Phien /content/s24/run.log "$ra\run.log"
& $c download -s $Phien /content/do.zip "$ra\do.zip"
if (Test-Path "$ra\do.zip") { & $c stop -s $Phien; "DA TAT PHIEN $Phien" } else { "CHUA CO KET QUA, GIU PHIEN $Phien" }
