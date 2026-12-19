#requires -Version 5.1
<#
Admin-only setup for the approved RailSaathi AI deployment.
Run with an existing non-root administrator profile:
  powershell -NoProfile -ExecutionPolicy Bypass -File infrastructure\admin-provision.ps1 -AdminProfile <name>
The script creates only the reviewed roles, policies, permissions boundary,
private artifact bucket and temporary deployment grants for RailSaathi-Developer.
#>
param(
  [string]$AdminProfile = '',
  [string]$Region = 'ap-south-1',
  [string]$DeveloperUser = 'RailSaathi-Developer'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$policyDir = Join-Path $PSScriptRoot 'policies'

function Invoke-AwsJson {
  param([string[]]$Arguments)
  if ($AdminProfile) {
    $out = & aws @Arguments --profile $AdminProfile --output json 2>&1
  } else {
    $out = & aws @Arguments --output json 2>&1
  }
  if ($LASTEXITCODE -ne 0) { throw "AWS command failed: aws $($Arguments -join ' ')`n$out" }
  if ($out) { return ($out -join "`n") | ConvertFrom-Json }
}

$identity = Invoke-AwsJson @('sts', 'get-caller-identity')
$arn = [string]$identity.Arn
if ($arn -notmatch '^arn:aws:(iam|sts)::\d{12}:(user|assumed-role|role)/') {
  throw "Admin profile must be a named non-root IAM identity. Found: $arn"
}
$accountId = [string]$identity.Account
if ($accountId -ne '687350478026') { throw "Unexpected AWS account: $accountId" }
Write-Host "Admin identity verified for account $accountId."

$boundaryArn = "arn:aws:iam::${accountId}:policy/railsaathi-execution-boundary"
$cfnPolicyArn = "arn:aws:iam::${accountId}:policy/railsaathi-cloudformation-execution"
$bucket = "railsaathi-demo-artifacts-${accountId}-${Region}"

$policies = @(
  @{ Name = 'railsaathi-execution-boundary'; File = 'runtime-boundary.json' },
  @{ Name = 'railsaathi-cloudformation-execution'; File = 'cloudformation-execution-policy.json' },
  @{ Name = 'railsaathi-deployment-access'; File = 'deployment-access.json' },
  @{ Name = 'railsaathi-artifact-upload'; File = 'artifact-upload.json' },
  @{ Name = 'railsaathi-change-set-execute'; File = 'change-set-execute.json' },
  @{ Name = 'railsaathi-cloud-testing'; File = 'cloud-testing.json' },
  @{ Name = 'railsaathi-rollback-cleanup'; File = 'rollback-cleanup.json' },
  @{ Name = 'railsaathi-artifact-cleanup-admin'; File = 'artifact-cleanup-admin.json' }
)
$createdArns = @{}
foreach ($p in $policies) {
  $policyPath = Join-Path $policyDir $p.File
  $doc = Get-Content -Raw $policyPath
  try { $null = $doc | ConvertFrom-Json } catch { throw "Invalid JSON: $($p.File)" }
  $policyUrl = 'file://' + ($policyPath -replace '\\', '/')
  $existingArn = "arn:aws:iam::${accountId}:policy/$($p.Name)"
  $exists = $true
  try { $null = Invoke-AwsJson @('iam', 'get-policy', '--policy-arn', $existingArn) } catch { $exists = $false }
  if ($exists) {
    Write-Host "Policy exists: $($p.Name)"
    $createdArns[$p.Name] = $existingArn
  } else {
    $created = Invoke-AwsJson @('iam', 'create-policy', '--policy-name', $p.Name, '--policy-document', $policyUrl)
    $createdArns[$p.Name] = [string]$created.Policy.Arn
    Write-Host "Created policy: $($p.Name)"
  }
}

function Ensure-Role {
  param([string]$RoleName, [string]$TrustFile, [string]$BoundaryArn, [string]$InlineName, [string]$InlineFile)
  $roleArn = "arn:aws:iam::${accountId}:role/$RoleName"
  $exists = $true
  try { $null = Invoke-AwsJson @('iam', 'get-role', '--role-name', $RoleName) } catch { $exists = $false }
  if (-not $exists) {
    $trustPath = Join-Path $policyDir $TrustFile
    $trustUrl = 'file://' + ($trustPath -replace '\\', '/')
    $null = Invoke-AwsJson @('iam', 'create-role', '--role-name', $RoleName, '--assume-role-policy-document', $trustUrl, '--permissions-boundary', $BoundaryArn)
    Write-Host "Created role: $RoleName"
  } else {
    Write-Host "Role exists: $RoleName"
  }
  if ($InlineName -and $InlineFile) {
    $inlinePath = Join-Path $policyDir $InlineFile
    $inlineUrl = 'file://' + ($inlinePath -replace '\\', '/')
    $null = Invoke-AwsJson @('iam', 'put-role-policy', '--role-name', $RoleName, '--policy-name', $InlineName, '--policy-document', $inlineUrl)
  }
  $actual = Invoke-AwsJson @('iam', 'get-role', '--role-name', $RoleName)
  $actualBoundary = [string]$actual.Role.PermissionsBoundary.PermissionsBoundaryArn
  if ($actualBoundary -ne $BoundaryArn) { throw "Boundary mismatch on $RoleName. Found: $actualBoundary" }
  return $roleArn
}

$null = Ensure-Role -RoleName 'railsaathi-demo-ApplicationRole' -TrustFile 'application-trust.json' -BoundaryArn $boundaryArn -InlineName 'RailSaathiApplicationAccess' -InlineFile 'application-role-policy.json'
$null = Ensure-Role -RoleName 'railsaathi-demo-MonitorRole' -TrustFile 'monitor-trust.json' -BoundaryArn $boundaryArn -InlineName 'RailSaathiMonitorAccess' -InlineFile 'monitor-role-policy.json'
$null = Ensure-Role -RoleName 'railsaathi-demo-SchedulerRole' -TrustFile 'scheduler-trust.json' -BoundaryArn $boundaryArn -InlineName 'RailSaathiSchedulerAccess' -InlineFile 'scheduler-role-policy.json'
$null = Ensure-Role -RoleName 'railsaathi-demo-CloudFormationRole' -TrustFile 'cloudformation-trust.json' -BoundaryArn $cfnPolicyArn
$null = Invoke-AwsJson @('iam', 'attach-role-policy', '--role-name', 'railsaathi-demo-CloudFormationRole', '--policy-arn', $cfnPolicyArn)
Write-Host 'Runtime and CloudFormation roles are ready.'

$bucketExists = $true
try { $null = Invoke-AwsJson @('s3api', 'head-bucket', '--bucket', $bucket, '--region', $Region) } catch { $bucketExists = $false }
if (-not $bucketExists) {
  $null = Invoke-AwsJson @('s3api', 'create-bucket', '--bucket', $bucket, '--region', $Region, '--create-bucket-configuration', "LocationConstraint=$Region")
  Write-Host "Created bucket: $bucket"
} else {
  Write-Host "Bucket exists: $bucket"
}
$null = Invoke-AwsJson @('s3api', 'put-bucket-ownership-controls', '--bucket', $bucket, '--region', $Region, '--ownership-controls', 'Rules=[{ObjectOwnership=BucketOwnerEnforced}]')
$null = Invoke-AwsJson @('s3api', 'put-public-access-block', '--bucket', $bucket, '--region', $Region, '--public-access-block-configuration', 'BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true')
$encFile = Join-Path ([System.IO.Path]::GetTempPath()) 'railsaathi-bucket-encryption.json'
Set-Content -Path $encFile -Value '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}' -Encoding ASCII
$encUrl = 'file://' + ($encFile -replace '\\', '/')
$null = Invoke-AwsJson @('s3api', 'put-bucket-encryption', '--bucket', $bucket, '--region', $Region, '--server-side-encryption-configuration', $encUrl)
Remove-Item -Force $encFile
Write-Host 'Bucket privacy, ownership and encryption are set.'

$grants = @('railsaathi-deployment-access', 'railsaathi-artifact-upload', 'railsaathi-change-set-execute', 'railsaathi-cloud-testing')
foreach ($name in $grants) {
  $null = Invoke-AwsJson @('iam', 'attach-user-policy', '--user-name', $DeveloperUser, '--policy-arn', $createdArns[$name])
  Write-Host "Attached $name to $DeveloperUser"
}
if ($DeveloperUser -ne 'RailSaathi-Developer') { $null = Invoke-AwsJson @('iam', 'attach-user-policy', '--user-name', $DeveloperUser, '--policy-arn', $createdArns['railsaathi-deployment-access']) }

Write-Host ''
Write-Host 'Admin setup complete.'
Write-Host "Boundary: $boundaryArn"
Write-Host "CloudFormation policy: $cfnPolicyArn"
Write-Host "Bucket: $bucket"
