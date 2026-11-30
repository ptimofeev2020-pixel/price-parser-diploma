# Полный сбор Gold Apple с автоповторами (отдельный процесс).
$env:PYTHONIOENCODING = "utf-8"
Set-Location "C:\Users\Professional\Documents\Проект по умолчанию\price-parser"

$log = "data\collect2.log"
$maxAttempts = 6

for ($attempt = 1; $attempt -le $maxAttempts; $attempt++) {
    "[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] Попытка $attempt" | Out-File $log -Append -Encoding utf8
    py -3.13 main.py --concurrency 4 *>> $log

    $count = 0
    if (Test-Path "data\goldapple_parfum.csv") {
        $count = (Import-Csv "data\goldapple_parfum.csv" -Delimiter ';').Count
    }
    "[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] Собрано: $count" | Out-File $log -Append -Encoding utf8

    if ($count -ge 18000) {
        "[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] ГОТОВО" | Out-File $log -Append -Encoding utf8
        break
    }
    if ($attempt -lt $maxAttempts) {
        Start-Sleep -Seconds 120
    }
}
