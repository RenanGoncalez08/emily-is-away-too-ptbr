param([string]$ClassesCsv)
$ErrorActionPreference='Stop'
$game="C:\Program Files (x86)\Steam\steamapps\common\Emily is Away Too\EmilyIsAwayToo_Data\Managed"
$src="$env:USERPROFILE\Desktop\backup-emily-is-away-too\EmilyIsAwayToo_Data\Managed\Assembly-CSharp.dll"
Add-Type -Path "$env:USERPROFILE\Desktop\emily-tradutor\cecil-dl\x\lib\net40\Mono.Cecil.dll"
$res=New-Object Mono.Cecil.DefaultAssemblyResolver; $res.AddSearchDirectory($game)
$rp=New-Object Mono.Cecil.ReaderParameters; $rp.AssemblyResolver=$res
$asm=[Mono.Cecil.AssemblyDefinition]::ReadAssembly($src,$rp)
foreach($cls in $ClassesCsv.Split(",")){
  "=== $cls"
  $k=0
  foreach($t in $asm.MainModule.GetTypes()){
    if($t.FullName -ne $cls -and -not $t.FullName.StartsWith("$cls/")){continue}
    foreach($m in $t.Methods){ if(-not $m.HasBody){continue}
      $ii=$m.Body.Instructions
      for($j=0;$j -lt $ii.Count;$j++){ if($ii[$j].OpCode.Code -eq 'Ldstr'){ $k++
        $nx=@(); for($q=1;$q -le 3 -and $j+$q -lt $ii.Count;$q++){ $o=$ii[$j+$q]; $s=$o.OpCode.Name; if($o.Operand -is [Mono.Cecil.MethodReference]){$s+=" "+$o.Operand.DeclaringType.Name+"::"+$o.Operand.Name}elseif($o.Operand -is [Mono.Cecil.FieldReference]){$s+=" "+$o.Operand.Name}; $nx+=$s }
        $v=($ii[$j].Operand -replace "`n",'\n'); "{0,3} {1}.{2}: {3,-40} -> {4}" -f $k,$t.Name.Substring(0,[Math]::Min(24,$t.Name.Length)),$m.Name,$v.Substring(0,[Math]::Min(40,$v.Length)),($nx -join ' ; ')
      } }
    }
  }
}

