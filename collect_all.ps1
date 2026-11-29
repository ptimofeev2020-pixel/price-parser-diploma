# Устойчивый сбор каталога: повторные попытки с паузами.
$env:PYTHONIOENCODING = "utf-8"
Set-Location "C:\Users\Professional\Documents\Проект по умолчанию\price-parser"

Write-Output "Ожидание 10 минут для снятия блокировки IP..."
Start-Sleep -Seconds 600

$maxAttempts = 12
for ($attempt = 1; $attempt -le $maxAttempts; $attempt++) {
    Write-Output "=== Попытка $attempt из $maxAttempts ($(Get-Date -Format 'HH:mm:ss')) ==="
    py -3.13 main.py
    $exitCode = $LASTEXITCODE

    $count = 0
    if (Test-Path "data\goldapple_parfum.csv") {
        $count = (Import-Csv "data\goldapple_parfum.csv" -Delimiter ';').Count
    }
    Write-Output "Код выхода: $exitCode. Собрано товаров: $count"

    if ($count -ge 17000) {
        Write-Output "=== ГОТОВО: $count товаров ==="
        break
    }

    if ($attempt -lt $maxAttempts) {
        Write-Output "Пауза 15 минут перед следующей попыткой..."
        Start-Sleep -Seconds 900
    }
}
