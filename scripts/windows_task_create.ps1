param(
    [string]$PythonExe = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe",
    [string]$RepoPath = $PWD,
    [string]$ConfigPath = "$RepoPath\config.yaml",
    [string]$TaskName = "LatticeFalseTrails"
)

# Validate Python executable
if (-not (Test-Path $PythonExe)) {
    Write-Error "Python executable not found: $PythonExe"
    exit 1
}

# Validate config
if (-not (Test-Path $ConfigPath)) {
    Write-Error "Config file not found: $ConfigPath"
    exit 1
}

# Build action
$Action = New-ScheduledTaskAction -Execute $PythonExe -Argument "`"$RepoPath\false_trails\runner.py`" `"$ConfigPath`""

# Trigger at logon
$Trigger = New-ScheduledTaskTrigger -AtLogOn

# Settings for quiet background execution
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
$Settings.ExecutionTimeLimit = "PT0S"  # No time limit
$Settings.Hidden = $true

# Principal (limited user rights)
$Principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive

try {
    Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Settings $Settings -Principal $Principal -Description "Lattice False Trails - Privacy noise generator" -Force
    Write-Host "Task '$TaskName' created successfully. Starts at logon." -ForegroundColor Green
    Write-Host "To run manually: Start-ScheduledTask -TaskName '$TaskName'" -ForegroundColor Yellow
    Write-Host "To delete: Unregister-ScheduledTask -TaskName '$TaskName' -Confirm:$false" -ForegroundColor Yellow
} catch {
    Write-Error "Failed to create task: $_"
    exit 1
}