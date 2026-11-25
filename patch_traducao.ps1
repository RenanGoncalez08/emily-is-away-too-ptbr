param([string]$ClassesCsv)
$ErrorActionPreference = 'Stop'
$base   = "$env:USERPROFILE\Desktop\emily-tradutor"
$cecil  = "$base\cecil-dl\x\lib\net40\Mono.Cecil.dll"
$game   = "C:\Program Files (x86)\Steam\steamapps\common\Emily is Away Too\EmilyIsAwayToo_Data\Managed"
$src    = "$env:USERPROFILE\Desktop\backup-emily-is-away-too\EmilyIsAwayToo_Data\Managed\Assembly-CSharp.dll"
$tmp    = "$base\Assembly-CSharp.patched.dll"
Add-Type -Path $cecil
$res = New-Object Mono.Cecil.DefaultAssemblyResolver
$res.AddSearchDirectory($game)
$rp = New-Object Mono.Cecil.ReaderParameters
$rp.AssemblyResolver = $res
$asm = [Mono.Cecil.AssemblyDefinition]::ReadAssembly($src, $rp)
foreach ($cls in $ClassesCsv.Split(",")) {
  $orig = [IO.File]::ReadAllText("$base\orig\$cls.txt", [Text.Encoding]::UTF8).TrimEnd("`n").Split("`n")
  $pt = @{}
  $ptFiles = @()
  if (Test-Path "$base\pt\$cls.txt") { $ptFiles += "$base\pt\$cls.txt" }
  $ptFiles += (Get-ChildItem "$base\pt" -Filter "$cls.part*.txt" | Sort-Object Name | ForEach-Object { $_.FullName })
  foreach ($pf in $ptFiles) {
    foreach ($l in [IO.File]::ReadAllLines($pf, [Text.Encoding]::UTF8)) {
      if ($l.Length -eq 0) { continue }
      $p = $l.IndexOf('|'); $pt[[int]$l.Substring(0,$p)] = $l.Substring($p+1)
    }
  }
  $segs = New-Object Collections.Generic.List[object]
  foreach ($t in $asm.MainModule.GetTypes()) {
    if ($t.FullName -ne $cls -and -not $t.FullName.StartsWith("$cls/")) { continue }
    foreach ($m in $t.Methods) {
      if (-not $m.HasBody) { continue }
      $list = New-Object Collections.Generic.List[object]
      foreach ($i in $m.Body.Instructions) { if ($i.OpCode.Code -eq 'Ldstr') { $list.Add($i) } }
      if ($list.Count -gt 0) { $segs.Add($list) }
    }
  }
  $total = 0; foreach ($s in $segs) { $total += $s.Count }
  if ($total -ne $orig.Length) { throw "$cls : $total ldstr no DLL, $($orig.Length) no original" }
  # casa cada trecho (metodo) com o original pelo conteudo, pois a ordem dos metodos pode diferir
  $ins = New-Object Collections.Generic.List[object]
  $pos = 0
  while ($pos -lt $orig.Length) {
    $found = $null
    foreach ($s in $segs) {
      if ($s.Count -gt $orig.Length - $pos) { continue }
      $ok = $true
      for ($q = 0; $q -lt $s.Count; $q++) {
        $v = ($s[$q].Operand -replace "`r?`n",'\n' -replace "`t",'\t')
        if ($v -ne $orig[$pos+$q].TrimEnd("`r")) { $ok = $false; break }
      }
      if ($ok) { $found = $s; break }
    }
    if ($null -eq $found) { throw "$cls : nenhum metodo casa com o original a partir da linha $($pos+1) ('$($orig[$pos])')" }
    foreach ($x in $found) { $ins.Add($x) }
    $pos += $found.Count
    [void]$segs.Remove($found)
  }
  $n = 0
  for ($k = 0; $k -lt $ins.Count; $k++) {
    $o = ($ins[$k].Operand -replace "`r?`n",'\n' -replace "`t",'\t')
    if ($o -ne $orig[$k].TrimEnd("`r")) { throw "$cls #$($k+1): esperado '$($orig[$k])' mas DLL tem '$o'" }
    if ($pt.ContainsKey($k+1)) {
      # troca LITERAL (nao regex): marcador \s vira espaco, \n vira quebra de linha real, \t vira tab
      $v = [string]$pt[$k+1]
      $v = $v.Replace('\s', ' ').Replace('\n', "`n").Replace('\t', "`t")
      $ins[$k].Operand = $v; $n++
    }
  }
  "$cls : $n strings traduzidas de $($ins.Count)"
}
$asm.Write($tmp)
"escrito $tmp"
