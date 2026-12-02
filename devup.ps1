$ErrorActionPreference = "Stop"

$backendDirectory = Join-Path $PSScriptRoot "backend"
$frontendDirectory = Join-Path $PSScriptRoot "frontend"
$pythonExecutable = Join-Path $backendDirectory ".venv\Scripts\python.exe"
$processes = @()

if (-not (Test-Path -LiteralPath $pythonExecutable)) {
    throw "Backend environment is missing. Create it from the setup instructions in README.md."
}
if (-not (Test-Path -LiteralPath (Join-Path $frontendDirectory "node_modules"))) {
    throw "Frontend dependencies are missing. Run 'npm install' from the frontend folder first."
}

try {
    $backendProcess = Start-Process `
        -FilePath $pythonExecutable `
        -ArgumentList @("-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000") `
        -WorkingDirectory $backendDirectory `
        -NoNewWindow `
        -PassThru
    $processes += $backendProcess

    $frontendProcess = Start-Process `
        -FilePath "npm.cmd" `
        -ArgumentList @("run", "dev", "--", "--open") `
        -WorkingDirectory $frontendDirectory `
        -NoNewWindow `
        -PassThru
    $processes += $frontendProcess

    Write-Host "Laundry Time is starting. Vite will open the app in your browser."
    Write-Host "Press Ctrl+C here to stop both servers."

    while ($true) {
        Start-Sleep -Seconds 1
        foreach ($process in $processes) {
            $process.Refresh()
            if ($process.HasExited) {
                throw "A development server exited with code $($process.ExitCode)."
            }
        }
    }
}
finally {
    foreach ($process in $processes) {
        $process.Refresh()
        if (-not $process.HasExited) {
            Stop-Process -Id $process.Id
        }
    }
}
