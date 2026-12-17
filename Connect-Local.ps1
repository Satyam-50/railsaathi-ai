# Optional one-time setup for the existing folder with an unborn main branch.
# Never checks out or replaces working files and never pushes.
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$expectedUrl = 'https://github.com/Satyam-50/railsaathi-ai.git'
function Invoke-RailSaathiGit {
    & git @args
    if ($LASTEXITCODE -ne 0) { throw 'Git stopped. Review the message above.' }
}
if ((Invoke-RailSaathiGit symbolic-ref --short HEAD) -ne 'main') {
    throw 'This setup is for an empty local main branch only.'
}
if ((Invoke-RailSaathiGit ls-files --cached) -or (Invoke-RailSaathiGit branch --list main)) {
    throw 'Local history or staged changes found. Nothing was changed.'
}
if ((Invoke-RailSaathiGit remote) -contains 'origin') {
    if ((Invoke-RailSaathiGit remote get-url origin) -ne $expectedUrl) {
        throw 'A different origin already exists.'
    }
} else {
    Invoke-RailSaathiGit remote add origin $expectedUrl
}
Invoke-RailSaathiGit fetch origin main
$head = Invoke-RailSaathiGit rev-parse --verify refs/remotes/origin/main
# Load the remote baseline into the empty index. No -u means no working-tree writes.
Invoke-RailSaathiGit read-tree $head
Invoke-RailSaathiGit update-ref refs/heads/main $head '0000000000000000000000000000000000000000'
Invoke-RailSaathiGit branch --set-upstream-to=origin/main main
Invoke-RailSaathiGit status --short --branch
