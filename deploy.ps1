$ErrorActionPreference = 'Continue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8

# GitHub 在本机需直连：清掉代理环境变量（代理对 api.github.com 返回 EOF）
foreach ($n in 'HTTP_PROXY','HTTPS_PROXY','ALL_PROXY','http_proxy','https_proxy','all_proxy') {
  [Environment]::SetEnvironmentVariable($n, '')
  Remove-Item "env:$n" -ErrorAction SilentlyContinue
}
$env:NO_PROXY = '*'; $env:no_proxy = '*'

$gh = 'C:\Program Files\GitHub CLI\gh.exe'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$repo = 'concert'
$full = "reze-flower/$repo"
$files = @('index.html', 'README.md', 'content.py', 'build.py', 'check.py', 'deploy.ps1')

& $gh auth status *> $null
if ($LASTEXITCODE -ne 0) { Write-Output 'ERROR: gh not authenticated'; exit 1 }

$owner = (& $gh api user --jq .login 2>$null | Out-String).Trim()
if (-not $owner) { Write-Output 'ERROR: cannot read login'; exit 1 }
$full = "$owner/$repo"
Write-Output "owner=$owner"

& $gh repo view $full --json name *> $null
if ($LASTEXITCODE -ne 0) {
  Write-Output "creating repo $full"
  & $gh repo create $full --public --description 'Live concert listening companion' *> $null
  if ($LASTEXITCODE -ne 0) { Write-Output 'ERROR: repo create failed'; exit 1 }
} else {
  Write-Output "repo exists: $full"
}

foreach ($f in $files) {
  $path = Join-Path $root $f
  if (-not (Test-Path -LiteralPath $path)) { Write-Output "skip missing $f"; continue }
  $b64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes($path))
  $payload = @{ message = "Update $f"; content = $b64 }
  $apiPath = "repos/$full/contents/$f"
  $shaRaw = (& $gh api $apiPath --jq .sha 2>$null | Out-String).Trim()
  if ($LASTEXITCODE -eq 0 -and $shaRaw -match '^[0-9a-f]{40}$') { $payload['sha'] = $shaRaw }
  $json = Join-Path $env:TEMP ("gh-upload-" + [IO.Path]::GetFileNameWithoutExtension($f) + ".json")
  [IO.File]::WriteAllText($json, ($payload | ConvertTo-Json -Compress), (New-Object Text.UTF8Encoding($false)))
  $out = & $gh api $apiPath --method PUT --input $json 2>&1
  if ($LASTEXITCODE -ne 0) { Write-Output "ERROR: upload $f failed: $out"; exit 1 }
  Write-Output "uploaded $f"
}

$defaultBranch = (& $gh api "repos/$full" --jq .default_branch 2>$null | Out-String).Trim()
if (-not $defaultBranch) { $defaultBranch = 'main' }
Write-Output "default branch=$defaultBranch"

& $gh api "repos/$full/pages" *> $null
if ($LASTEXITCODE -ne 0) {
  Write-Output 'enabling GitHub Pages'
  $pages = @{ source = @{ branch = $defaultBranch; path = '/' } } | ConvertTo-Json -Depth 5 -Compress
  $pjson = Join-Path $env:TEMP 'gh-pages.json'
  [IO.File]::WriteAllText($pjson, $pages, (New-Object Text.UTF8Encoding($false)))
  & $gh api "repos/$full/pages" --method POST --input $pjson *> $null
  if ($LASTEXITCODE -ne 0) { Write-Output 'ERROR: Pages enable failed'; exit 1 }
} else {
  Write-Output 'Pages already enabled'
}

$url = "https://$($owner.ToLower()).github.io/$repo/"
Set-Content -LiteralPath (Join-Path $root 'deploy-url.txt') -Value $url -Encoding UTF8
Write-Output "URL=$url"

# 注意：repos/{repo}/pages 的 status 是「上一次完成的构建」的状态，
# 刚推送后可能还停在旧的 errored；所以这里轮询 builds/latest（本次构建）。
$ok = $false
for ($i = 0; $i -lt 80; $i++) {
  $raw = (& $gh api "repos/$full/pages/builds/latest" 2>$null | Out-String)
  $status = ''
  $msg = ''
  $commit = ''
  try {
    $b = $raw | ConvertFrom-Json
    $status = "$($b.status)"
    $msg = "$($b.error.message)"
    $commit = "$($b.commit)"
  } catch { }
  Write-Output "Pages build[$i] status=$status commit=$commit error=$msg"
  if ($status -eq 'built') { $ok = $true; break }
  if ($status -eq 'errored' -and $msg) { Write-Output 'ERROR: Pages build errored'; exit 1 }
  Start-Sleep -Seconds 5
}
if (-not $ok) { Write-Output 'WARN: Pages build did not report built within the wait window' }

try {
  $r = Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 30
  Write-Output "HTTP $($r.StatusCode) length=$($r.RawContentLength)"
} catch {
  Write-Output "HTTP check failed: $($_.Exception.Message)"
}
Write-Output 'DONE'
