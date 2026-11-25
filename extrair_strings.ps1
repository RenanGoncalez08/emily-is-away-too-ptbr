param($dll, $out)
$dir = Split-Path $dll
[AppDomain]::CurrentDomain.add_ReflectionOnlyAssemblyResolve({
  param($s, $e)
  $n = (New-Object Reflection.AssemblyName($e.Name)).Name
  $p = Join-Path $dir "$n.dll"
  if (Test-Path $p) { return [Reflection.Assembly]::ReflectionOnlyLoadFrom($p) }
  return [Reflection.Assembly]::ReflectionOnlyLoad($e.Name)
})
$asm = [Reflection.Assembly]::ReflectionOnlyLoadFrom($dll)
$mod = $asm.ManifestModule
try { $types = $asm.GetTypes() } catch [Reflection.ReflectionTypeLoadException] { $types = $_.Exception.Types | ? { $_ } }
$flags = [Reflection.BindingFlags]'Public,NonPublic,Instance,Static,DeclaredOnly'
$rows = New-Object Collections.Generic.List[string]
foreach ($t in $types) {
  $ms = @()
  try { $ms += $t.GetMethods($flags) } catch {}
  try { $ms += $t.GetConstructors($flags) } catch {}
  foreach ($m in $ms) {
    try { $body = $m.GetMethodBody() } catch { continue }
    if (-not $body) { continue }
    $il = $body.GetILAsByteArray()
    for ($i = 0; $i -lt $il.Length - 4; $i++) {
      if ($il[$i] -eq 0x72) {
        $tok = [BitConverter]::ToInt32($il, $i + 1)
        if (($tok -shr 24) -eq 0x70) {
          try { $s = $mod.ResolveString($tok); $rows.Add("$($t.FullName)`t$($m.Name)`t$($s -replace "`t",'\t' -replace "`r?`n",'\n')"); $i += 4 } catch {}
        }
      }
    }
  }
}
[IO.File]::WriteAllLines($out, $rows, (New-Object Text.UTF8Encoding($false)))
"$($rows.Count) ldstr rows"
