param([switch]$Desinstalar)
# Instalador da tradução PT-BR de Emily is Away Too (projeto de fã).
# Não contém arquivos do jogo: aplica a tradução sobre a sua cópia original e guarda um backup.
$ErrorActionPreference = 'Stop'
$Host.UI.RawUI.WindowTitle = 'Emily is Away Too - Tradução PT-BR'

$dados = $PSScriptRoot
$raiz  = Split-Path $dados -Parent          # pasta TraducaoPTBR
$backupDir = Join-Path $raiz 'backup'

function Sair($msg, $cor = 'Red') {
    Write-Host ''
    Write-Host $msg -ForegroundColor $cor
    Write-Host ''
    Read-Host 'Aperte Enter para fechar' | Out-Null
    exit
}

trap { Sair ("Erro inesperado: $_`nNenhum arquivo do jogo foi apagado; se algo ficou estranho, use DESINSTALAR.bat ou 'Verificar integridade' na Steam.") }

function Md5($p) { (Get-FileHash -Algorithm MD5 -LiteralPath $p).Hash.ToLower() }

# arquivos tratados: caminho relativo, md5 do original, md5(s) já traduzidos
$arquivos = @(
    @{ rel = 'EmilyIsAwayToo_Data\Managed\Assembly-CSharp.dll'; orig = 'f81052bbfb8a1ea7818b9aa363d710af'; pt = @('12617fcafeaf50071f89fc2090af0012', '89cff7213c953b5e46297069b1b01047') },
    @{ rel = 'EmilyIsAwayToo_Data\level1';           orig = 'd08611643b19e2ba8960c0a36261639d'; pt = @('711432cbec99766b8eb03cd9b7edca11'); delta = 'level1.emdelta' },
    @{ rel = 'EmilyIsAwayToo_Data\level2';           orig = 'b44cff585649cd544afdad8098340f7d'; pt = @('646a5d7e887ada8c5419ba8c2398375e'); delta = 'level2.emdelta' },
    @{ rel = 'EmilyIsAwayToo_Data\level3';           orig = '15f67b24e11c16d5442a2dd3c22bda15'; pt = @('03b3ac358a8a760cdd1b6832602a5c17'); delta = 'level3.emdelta' },
    @{ rel = 'EmilyIsAwayToo_Data\level4';           orig = '6cf0186ac75cbf0a478dcde58d67e6e0'; pt = @('770d9bbd5196a945b6af628a4429c9b1'); delta = 'level4.emdelta' },
    @{ rel = 'EmilyIsAwayToo_Data\resources.assets'; orig = 'ce7d6fc62e33b244d3d369b72101cc0b'; pt = @('276ed4e550c7e480987065b5377711cf'); delta = 'resources.assets.emdelta' }
)

Write-Host '=============================================='
Write-Host '  Emily is Away Too - Tradução PT-BR (fã)'
Write-Host '=============================================='
Write-Host ''

# 1. achar a pasta do jogo: normalmente a pasta onde TraducaoPTBR foi colocada
$jogo = $null
foreach ($c in @((Split-Path $raiz -Parent), "${env:ProgramFiles(x86)}\Steam\steamapps\common\Emily is Away Too")) {
    if ($c -and (Test-Path -LiteralPath (Join-Path $c 'EmilyIsAwayToo_Data\Managed\Assembly-CSharp.dll'))) { $jogo = $c; break }
}
if (-not $jogo) {
    Add-Type -AssemblyName System.Windows.Forms
    $dlg = New-Object System.Windows.Forms.FolderBrowserDialog
    $dlg.Description = 'Escolha a pasta do jogo Emily is Away Too (onde fica EmilyIsAwayToo.exe)'
    if ($dlg.ShowDialog() -eq 'OK' -and (Test-Path -LiteralPath (Join-Path $dlg.SelectedPath 'EmilyIsAwayToo_Data\Managed\Assembly-CSharp.dll'))) { $jogo = $dlg.SelectedPath }
}
if (-not $jogo) { Sair 'Não achei o jogo. Coloque a pasta TraducaoPTBR dentro da pasta do jogo (Steam > Emily is Away Too > Gerenciar > Procurar arquivos locais) e tente de novo.' }
Write-Host "Jogo encontrado em: $jogo"

if (Get-Process -Name 'EmilyIsAwayToo' -ErrorAction SilentlyContinue) { Sair 'Feche o jogo antes de continuar.' }

# 2. precisa de permissão de escrita? se não tiver, reabre como administrador
$teste = Join-Path $jogo 'EmilyIsAwayToo_Data\_teste_escrita.tmp'
try { [IO.File]::WriteAllText($teste, 'x'); Remove-Item -LiteralPath $teste -Force }
catch {
    Write-Host 'Pedindo permissão de administrador para alterar os arquivos do jogo...' -ForegroundColor Yellow
    $a = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$PSCommandPath`"")
    if ($Desinstalar) { $a += '-Desinstalar' }
    try { Start-Process powershell -Verb RunAs -ArgumentList $a } catch { Sair 'Sem permissão para alterar os arquivos do jogo.' }
    exit
}

# 3. situação atual de cada arquivo
$estado = foreach ($f in $arquivos) {
    $h = Md5 (Join-Path $jogo $f.rel)
    if ($h -eq $f.orig) { 'original' } elseif ($f.pt -contains $h) { 'traduzido' } else { 'desconhecido' }
}

if ($Desinstalar) {
    Write-Host ''
    Write-Host 'Restaurando os arquivos originais...'
    for ($i = 0; $i -lt $arquivos.Count; $i++) {
        $f = $arquivos[$i]
        if ($estado[$i] -eq 'original') { continue }
        $b = Join-Path $backupDir $f.rel
        if (-not (Test-Path -LiteralPath $b) -or (Md5 $b) -ne $f.orig) {
            Sair "Não tenho o backup de $($f.rel). Use 'Verificar integridade dos arquivos' na Steam para restaurar o jogo."
        }
        Copy-Item -LiteralPath $b -Destination (Join-Path $jogo $f.rel) -Force
    }
    Sair 'Pronto! O jogo voltou para o inglês.' 'Green'
}

if (-not ($estado -contains 'original')) {
    if (-not ($estado -contains 'desconhecido')) { Sair 'A tradução já está instalada.' 'Green' }
}
if ($estado -contains 'desconhecido') {
    $lista = for ($i = 0; $i -lt $arquivos.Count; $i++) { if ($estado[$i] -eq 'desconhecido') { '  - ' + $arquivos[$i].rel } }
    Sair ("Estes arquivos não são a versão que a tradução conhece:`n" + ($lista -join "`n") + "`n`nNa Steam: botão direito no jogo > Propriedades > Arquivos instalados > Verificar integridade. Depois rode o instalador de novo.")
}

# 4. prepara o aplicador (Mono.Cecil + patcher.cs, compilado na hora)
Get-ChildItem -LiteralPath $raiz -Recurse -File | Unblock-File -ErrorAction SilentlyContinue
$cecil = Join-Path $dados 'Mono.Cecil.dll'
Add-Type -Path $cecil
Add-Type -TypeDefinition ([IO.File]::ReadAllText((Join-Path $dados 'patcher.cs'))) -ReferencedAssemblies @($cecil, 'System.Core.dll')

# 5. gera os arquivos traduzidos numa pasta temporária
$tmp = Join-Path $raiz 'tmp'
if (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp -Recurse -Force }
New-Item -ItemType Directory -Path $tmp | Out-Null
$managed = Join-Path $jogo 'EmilyIsAwayToo_Data\Managed'

for ($i = 0; $i -lt $arquivos.Count; $i++) {
    $f = $arquivos[$i]
    if ($estado[$i] -ne 'original') { continue }
    $src = Join-Path $jogo $f.rel
    $out = Join-Path $tmp ([IO.Path]::GetFileName($f.rel))
    Write-Host "Traduzindo $([IO.Path]::GetFileName($f.rel))..."
    if ($f.delta) {
        [EmilyPatcher]::ApplyDelta($src, (Join-Path $dados "cenas\$($f.delta)"), $out)
        if ($f.pt -notcontains (Md5 $out)) { Sair "Falha ao gerar $($f.rel) (verificação não bateu). Nada foi alterado." }
    } else {
        $n = [EmilyPatcher]::ApplyStrings($src, (Join-Path $dados 'dialogos.tsv'), $managed, $out)
        if ($n -ne 10081) { Sair "Falha ao traduzir os diálogos ($n de 10081). Nada foi alterado." }
    }
}

# 6. backup dos originais e troca
for ($i = 0; $i -lt $arquivos.Count; $i++) {
    $f = $arquivos[$i]
    if ($estado[$i] -ne 'original') { continue }
    $b = Join-Path $backupDir $f.rel
    New-Item -ItemType Directory -Path (Split-Path $b -Parent) -Force | Out-Null
    Copy-Item -LiteralPath (Join-Path $jogo $f.rel) -Destination $b -Force
}
try {
    for ($i = 0; $i -lt $arquivos.Count; $i++) {
        $f = $arquivos[$i]
        if ($estado[$i] -ne 'original') { continue }
        Copy-Item -LiteralPath (Join-Path $tmp ([IO.Path]::GetFileName($f.rel))) -Destination (Join-Path $jogo $f.rel) -Force
    }
} catch {
    # desfaz: devolve os originais do backup
    for ($i = 0; $i -lt $arquivos.Count; $i++) {
        $f = $arquivos[$i]
        if ($estado[$i] -ne 'original') { continue }
        Copy-Item -LiteralPath (Join-Path $backupDir $f.rel) -Destination (Join-Path $jogo $f.rel) -Force -ErrorAction SilentlyContinue
    }
    Sair "Não consegui substituir os arquivos ($_). O jogo foi deixado como estava."
}
Remove-Item -LiteralPath $tmp -Recurse -Force

Sair 'Pronto! Tradução instalada. Pode abrir o jogo pela Steam. (Para voltar ao inglês, use DESINSTALAR.bat)' 'Green'
