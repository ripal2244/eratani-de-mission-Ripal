$manifest = "C:\Users\Ripal\airflow-dbt\logs\dbt_target\manifest.json"
$outRoot  = "C:\Users\Ripal\airflow-dbt\dbt_project"

# bikin folder output
New-Item -ItemType Directory -Force $outRoot | Out-Null

# baca manifest
$m = Get-Content $manifest -Raw | ConvertFrom-Json

$written = 0
foreach ($p in $m.nodes.PSObject.Properties) {
    $node = $p.Value
    if ($node.resource_type -ne "model") { continue }

    $raw = $node.raw_code
    if (-not $raw) { $raw = $node.raw_sql }
    if (-not $raw) { continue }

    $rel = $node.original_file_path
    if (-not $rel) { $rel = $node.path }
    if (-not $rel) { continue }

    if (-not $rel.StartsWith("models")) { $rel = "models/$rel" }

    $dest = Join-Path $outRoot ($rel -replace "/", "\")
    $destDir = Split-Path $dest -Parent
    New-Item -ItemType Directory -Force $destDir | Out-Null

    Set-Content -Path $dest -Value ($raw.Trim() + "`n") -Encoding UTF8
    $written++
}

# bikin dbt_project.yml minimal kalau belum ada
$dbtYml = Join-Path $outRoot "dbt_project.yml"
if (-not (Test-Path $dbtYml)) {
@"
name: 'demo_dbt'
version: '1.0.0'
config-version: 2
profile: 'demo_dbt'
model-paths: ['models']
target-path: 'target'
clean-targets: ['target', 'dbt_packages']
"@ | Set-Content -Path $dbtYml -Encoding UTF8
}

Write-Host "OK: wrote $written model(s) into $outRoot\models"
