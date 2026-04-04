# Auto Git Push Script
# Ye script automatically code commit aur push kar degi GitHub per

Write-Host "=== Git Auto Push Script ===" -ForegroundColor Cyan

# Check if there are any changes
$status = git status --porcelain

if ($status) {
    Write-Host "Changes detected!" -ForegroundColor Yellow
    
    # Add all changes
    git add .
    Write-Host "Files added to staging..." -ForegroundColor Green
    
    # Get current date and time for commit message
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $commitMessage = "Auto commit: $timestamp"
    
    # Commit changes
    git commit -m "$commitMessage"
    Write-Host "Changes committed..." -ForegroundColor Green
    
    # Push to GitHub
    Write-Host "Pushing to GitHub..." -ForegroundColor Yellow
    git push origin main
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Successfully pushed to GitHub!" -ForegroundColor Green
    } else {
        Write-Host "Push failed. Please check your credentials." -ForegroundColor Red
    }
} else {
    Write-Host "No changes to commit." -ForegroundColor Gray
}