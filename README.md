# LUXE RUSSIA

## Исходники

- [java](java) — Android-проект. Откройте эту папку в Android Studio.
- [source/jni](source/jni) — нативный код C++ и файлы сборки Android NDK.
- [source/santrope-tea-gtasa](source/santrope-tea-gtasa) — проект Visual Studio для работы с ресурсами.

Локальные настройки SDK, конфигурация Google Services, кэши IDE и результаты сборки исключены из репозитория. При необходимости добавьте собственный `java/app/google-services.json` локально.

## Игровые данные

[Скачать части LuxeRussia.zip](https://github.com/arabchikby/LUXE_RUSSIA/releases/tag/v1.0)

Скачайте все 41 часть от `LuxeRussia.zip.001` до `LuxeRussia.zip.041` в одну папку. Сохраните исходные имена. Откройте PowerShell в этой папке и выполните команды для сборки архива и проверки SHA-256.

```powershell
$parts = 1..41 | ForEach-Object { Get-Item -LiteralPath ('LuxeRussia.zip.{0:000}' -f $_) -ErrorAction Stop }
if ($parts.Count -ne 41) { throw 'Missing parts' }
$out = [IO.File]::Open((Join-Path $PWD 'LuxeRussia.zip'), 'CreateNew')
try {
    foreach ($part in $parts) {
        $stream = $part.OpenRead()
        try { $stream.CopyTo($out) } finally { $stream.Dispose() }
    }
} finally { $out.Dispose() }
(Get-FileHash LuxeRussia.zip -Algorithm SHA256).Hash
```

Ожидаемый SHA-256 — `39F7B85173982FD47F3C527DD1C99B62C283E88DA9E3F4FAD6056CCEA4FDE141`.

[Контрольные суммы частей](https://github.com/arabchikby/LUXE_RUSSIA/blob/main/SHA256SUMS.txt)
