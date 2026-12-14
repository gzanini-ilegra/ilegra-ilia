<#
Registra (ou remove) a tarefa agendada que mantem o ILIA instalado em dia com a pasta-fonte.

Uso, a partir da pasta ILIA:
  powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install_auto_refresh.ps1            registra
  powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install_auto_refresh.ps1 -Status    mostra o estado
  powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install_auto_refresh.ps1 -Remove    remove a tarefa

A tarefa roda como o seu usuario, sem privilegios de administrador, e so enquanto voce estiver logado.
#>
[CmdletBinding()]
param(
    [switch]$Remove,
    [switch]$Status,
    [switch]$SkipFirstSync,
    [ValidateRange(1, 60)][int]$IntervalMinutes = 2
)

$ErrorActionPreference = 'Stop'
$TaskName = 'ILIA Auto Refresh'
$repoRoot = Split-Path -Parent $PSScriptRoot
$refreshScript = Join-Path $PSScriptRoot 'auto_refresh.py'
$logPath = Join-Path $env:LOCALAPPDATA 'ILIA\auto-refresh\auto-refresh.log'

function Get-PythonPaths {
    $command = Get-Command python -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $command) {
        throw 'Python nao encontrado no PATH. Instale o Python 3.11 ou mais novo e tente de novo.'
    }
    $python = $command.Source
    $windowless = Join-Path (Split-Path -Parent $python) 'pythonw.exe'
    if (-not (Test-Path -LiteralPath $windowless)) { $windowless = $python }
    [pscustomobject]@{ Python = $python; Windowless = $windowless }
}

try {
    if (-not (Test-Path -LiteralPath $refreshScript -PathType Leaf)) {
        throw 'scripts\auto_refresh.py nao encontrado. Execute este script dentro da pasta-fonte do ILIA.'
    }
    if (-not (Test-Path -LiteralPath (Join-Path $repoRoot 'skills\generalistas') -PathType Container)) {
        throw 'Esta e a copia distribuida (dist). Execute o script a partir da pasta-fonte do ILIA.'
    }

    if ($Remove) {
        $existing = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        if ($existing) {
            Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
            Write-Output "Tarefa '$TaskName' removida. O ILIA instalado continua como esta; so a atualizacao automatica parou."
        } else {
            Write-Output "Tarefa '$TaskName' nao estava registrada."
        }
        exit 0
    }

    $paths = Get-PythonPaths

    if ($Status) {
        $task = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        if (-not $task) {
            Write-Output "Tarefa '$TaskName' nao esta registrada."
        } else {
            $info = Get-ScheduledTaskInfo -TaskName $TaskName
            Write-Output "Tarefa '$TaskName': estado $($task.State); ultima execucao $($info.LastRunTime); resultado $($info.LastTaskResult)"
        }
        & $paths.Python $refreshScript --status
        exit $LASTEXITCODE
    }

    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    & $paths.Python -c 'import tomllib' *> $null
    $tomlOk = ($LASTEXITCODE -eq 0)
    $ErrorActionPreference = $previous
    if (-not $tomlOk) {
        throw 'O ILIA precisa do Python 3.11 ou mais novo (modulo tomllib).'
    }

    if (-not $SkipFirstSync) {
        Write-Output 'Primeira sincronizacao: valida, testa e reinstala o ILIA. Pode levar alguns minutos...'
        & $paths.Python $refreshScript --force
        if ($LASTEXITCODE -ne 0) {
            throw 'A primeira sincronizacao falhou (veja a mensagem acima e o log). A tarefa nao foi registrada.'
        }
    }

    $action = New-ScheduledTaskAction -Execute $paths.Windowless -Argument ('"{0}"' -f $refreshScript) -WorkingDirectory $repoRoot
    $trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) `
        -RepetitionInterval (New-TimeSpan -Minutes $IntervalMinutes) -RepetitionDuration (New-TimeSpan -Days 3650)
    $settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable -Hidden `
        -ExecutionTimeLimit (New-TimeSpan -Minutes 20) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
    $principal = New-ScheduledTaskPrincipal -UserId ([System.Security.Principal.WindowsIdentity]::GetCurrent().Name) `
        -LogonType Interactive -RunLevel Limited
    Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal `
        -Description 'Mantem o plugin ILIA instalado em dia com a pasta-fonte (documentacao, build e reinstalacao).' -Force | Out-Null

    Write-Output "Tarefa '$TaskName' registrada: verifica a pasta a cada $IntervalMinutes minuto(s)."
    Write-Output "Log: $logPath"
    Write-Output 'Para remover: este mesmo script com -Remove.'
    exit 0
} catch {
    [Console]::Error.WriteLine("Erro: $_")
    exit 1
}
