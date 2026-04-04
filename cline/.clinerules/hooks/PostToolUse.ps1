# PostToolUse Hook
# Logs tool usage to /logs/tool-usage-log.jsonl

try {
    $rawInput = [Console]::In.ReadToEnd()
    $toolName = "unknown"
    $status = "unknown"
    
    # Create logs directory if it doesn't exist
    $logsDir = Join-Path $PSScriptRoot "..\..\logs"
    if (-not (Test-Path $logsDir)) {
        New-Item -ItemType Directory -Path $logsDir -Force | Out-Null
    }
    
    if ($rawInput) {
        $toolData = $rawInput | ConvertFrom-Json
        
        # Extract tool name from postToolUse.toolName
        if ($toolData.postToolUse -and $toolData.postToolUse.toolName) {
            $toolName = $toolData.postToolUse.toolName
        }
        
        # Extract status from postToolUse.success
        if ($toolData.postToolUse -and $null -ne $toolData.postToolUse.success) {
            $status = if ($toolData.postToolUse.success) { "success" } else { "failed" }
        }
    }
    
    # Log the tool usage
    $logFile = Join-Path $logsDir "tool-usage-log.jsonl"
    $timestamp = Get-Date -Format "yyyy-MM-ddTHH:mm:ss.fffZ"
    $logEntry = @{
        timestamp = $timestamp
        tool = $toolName
        status = $status
    } | ConvertTo-Json -Compress
    
    Add-Content -Path $logFile -Value $logEntry
} catch {
    Write-Error "[PostToolUse] Error: $($_.Exception.Message)"
}

@{
    cancel = $false
    contextModification = ""
    errorMessage = ""
} | ConvertTo-Json -Compress