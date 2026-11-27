$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$envFile = Join-Path $root '.env.local'

$line = Get-Content $envFile | Where-Object { $_ -match '^DATABASE_URL_UNPOOLED=' } | Select-Object -First 1
if (-not $line) { $line = Get-Content $envFile | Where-Object { $_ -match '^DATABASE_URL=' } | Select-Object -First 1 }
if (-not $line) { throw 'DATABASE_URL introuvable dans .env.local' }
$url = $line.Substring($line.IndexOf('=') + 1).Trim().Trim('"').Trim("'")

$psql = 'C:\Users\JordaneBARNOUIN\AppData\Local\PostgreSQL\pgsql\bin\psql.exe'
Write-Output 'Import du schema dans Neon...'
& $psql $url -v ON_ERROR_STOP=1 -f (Join-Path $root 'db\schema.sql')
if ($LASTEXITCODE -ne 0) { throw "Echec schema (code $LASTEXITCODE)" }

Write-Output 'Import des donnees dans Neon...'
& $psql $url -v ON_ERROR_STOP=1 -f (Join-Path $root 'db\seed.sql')
if ($LASTEXITCODE -ne 0) { throw "Echec seed (code $LASTEXITCODE)" }

Write-Output 'Verifications...'
& $psql $url -tAc "SELECT (SELECT count(*) FROM recettes) AS recettes, (SELECT count(*) FROM saisons) AS saisons, (SELECT count(*) FROM ingredients) AS ingredients"
