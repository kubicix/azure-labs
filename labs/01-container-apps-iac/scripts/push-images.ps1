<#
.SYNOPSIS
  Builds the four images on this machine and pushes them to a container registry, tagged with one tag.
  Used by all three deployments (cli, terraform, bicep): none of the tools builds images itself.
  -AppRepo is the application's checkout; each service has src/CustomerImport.<Service>/Dockerfile.

.EXAMPLE
  powershell -File scripts\push-images.ps1 -AppRepo C:\src\app -Registry crcustimptf1a2b3c -Tag 5d5afdf
#>
param(
    [Parameter(Mandatory)][string]$AppRepo,
    [Parameter(Mandatory)][string]$Registry,
    [Parameter(Mandatory)][string]$Tag
)

$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path $AppRepo).Path

function Invoke-Native {
    $ErrorActionPreference = 'Continue'
    & $args[0] @($args | Select-Object -Skip 1)
    if ($LASTEXITCODE -ne 0) { throw "$($args[0]) $($args[1]) failed (exit code $LASTEXITCODE)." }
}

Invoke-Native az acr login -n $Registry --only-show-errors
foreach ($service in 'Api', 'Worker', 'Migrator', 'Web') {
    $image = "$Registry.azurecr.io/$($service.ToLowerInvariant()):$Tag"
    Invoke-Native docker build --file (Join-Path $repoRoot "src/CustomerImport.$service/Dockerfile") --tag $image $repoRoot
    Invoke-Native docker push $image
}
