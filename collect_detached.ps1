# Полный сбор Gold Apple с автоповторами и перезапуском браузера.
$env:PYTHONIOENCODING = "utf-8"
Set-Location "C:\Users\Professional\Documents\Проект по умолчанию\price-parser"

$log = "data\collect4.log"
$maxAttempts = 24

for ($attempt = 1; $attempt -le $maxAttempts; $attempt++) {
    "[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] Попытка $attempt" | Out-File $log -Append -Encoding utf8
    py -3.13 main.py --concurrency 4 --delay 0.1 *>> $log

    $count = 0
    if (Test-Path "data\products.jsonl") {
        $count = (Get-Content "data\products.jsonl" | Measure-Object).Count
    }
    "[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] Товаров в журнале: $count" | Out-File $log -Append -Encoding utf8

    if ($count -ge 18000) {
        "[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] ГОТОВО" | Out-File $log -Append -Encoding utf8
        break
    }
    if ($attempt -lt $maxAttempts) {
        Start-Sleep -Seconds 300
    }
}
