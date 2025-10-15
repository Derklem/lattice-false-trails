param([string]$TaskName = "LatticeFalseTrails")

try {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Host "Task '$TaskName' deleted." -ForegroundColor Green
} catch {
    Write-Warning "Task not found or already deleted: $TaskName"
}