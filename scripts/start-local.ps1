param(
    [string]$HostName = "127.0.0.1",
    [int]$ApiPort = 8000,
    [int]$FrontendPort = 8501
)

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$pythonExe = Join-Path $projectRoot ".venv\Scripts\python.exe"
$logsDir = Join-Path $projectRoot "logs"

if (-not (Test-Path $pythonExe)) {
    throw "Could not find the virtual environment Python executable at $pythonExe"
}

New-Item -ItemType Directory -Force -Path $logsDir | Out-Null

function Stop-PortProcess {
    param([int]$Port)

    $connections = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue |
        Select-Object -ExpandProperty OwningProcess -Unique

    foreach ($processId in $connections) {
        if ($processId) {
            Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
        }
    }
}

function Wait-HttpReady {
    param(
        [string]$Url,
        [int]$MaxAttempts = 20,
        [int]$DelaySeconds = 1
    )

    for ($attempt = 1; $attempt -le $MaxAttempts; $attempt++) {
        try {
            Invoke-WebRequest -UseBasicParsing $Url | Out-Null
            return $true
        }
        catch {
            Start-Sleep -Seconds $DelaySeconds
        }
    }

    return $false
}

Stop-PortProcess -Port $ApiPort
Stop-PortProcess -Port $FrontendPort
Start-Sleep -Seconds 1

$apiArgs = @(
    "-m", "uvicorn", "app.main:app",
    "--app-dir", "backend",
    "--host", $HostName,
    "--port", "$ApiPort"
)

$frontendArgs = @(
    "-m", "streamlit", "run", "frontend/app.py",
    "--server.address", $HostName,
    "--server.port", "$FrontendPort"
)

$apiProcess = Start-Process `
    -FilePath $pythonExe `
    -WorkingDirectory $projectRoot `
    -ArgumentList $apiArgs `
    -RedirectStandardOutput (Join-Path $logsDir "uvicorn.out.log") `
    -RedirectStandardError (Join-Path $logsDir "uvicorn.err.log") `
    -PassThru

$frontendProcess = Start-Process `
    -FilePath $pythonExe `
    -WorkingDirectory $projectRoot `
    -ArgumentList $frontendArgs `
    -RedirectStandardOutput (Join-Path $logsDir "streamlit.out.log") `
    -RedirectStandardError (Join-Path $logsDir "streamlit.err.log") `
    -PassThru

$apiReady = Wait-HttpReady -Url "http://$HostName`:$ApiPort/health"
$frontendReady = Wait-HttpReady -Url "http://$HostName`:$FrontendPort"

if (-not $apiReady) {
    throw "Backend did not respond at http://$HostName`:$ApiPort/health"
}

if (-not $frontendReady) {
    throw "Frontend did not respond at http://$HostName`:$FrontendPort"
}

@"
backend_pid=$($apiProcess.Id)
frontend_pid=$($frontendProcess.Id)
api_url=http://$HostName`:$ApiPort
frontend_url=http://$HostName`:$FrontendPort
"@
