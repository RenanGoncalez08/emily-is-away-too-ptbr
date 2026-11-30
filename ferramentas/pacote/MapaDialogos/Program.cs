using Mono.Cecil; using Mono.Cecil.Cil; using System.Security.Cryptography; using System.Text;
static string Esc(string s) => s.Replace("\\","\\\\").Replace("\t","\\t").Replace("\r","\\r").Replace("\n","\\n");
static string Unesc(string s){var b=new StringBuilder();for(int i=0;i<s.Length;i++){if(s[i]=='\\'&&i+1<s.Length){char c=s[++i];b.Append(c=='t'?'\t':c=='r'?'\r':c=='n'?'\n':c);}else b.Append(s[i]);}return b.ToString();}
static AssemblyDefinition Load(string p, string dir){var r=new DefaultAssemblyResolver();r.AddSearchDirectory(dir);return AssemblyDefinition.ReadAssembly(p,new ReaderParameters{AssemblyResolver=r});}
static List<Instruction> Ldstr(MethodDefinition m)=>m.Body.Instructions.Where(i=>i.OpCode.Code==Code.Ldstr).ToList();
var mode=args[0];
if(mode=="deep"){ var a=Load(args[1],args[3]); var b=Load(args[2],args[3]);
  string Dump(AssemblyDefinition x){var sb=new StringBuilder();
    foreach(var r in x.MainModule.AssemblyReferences) sb.AppendLine("ref "+r.FullName);
    foreach(var t in x.MainModule.GetTypes().OrderBy(t=>t.FullName)){ sb.AppendLine("T "+t.FullName+" "+t.Attributes+" "+t.BaseType);
      foreach(var f in t.Fields) sb.AppendLine(" F "+f.FullName+" "+f.Attributes+" "+(f.InitialValue==null?"":Convert.ToBase64String(f.InitialValue)));
      foreach(var ca in t.CustomAttributes) sb.AppendLine(" CA "+ca.AttributeType.FullName);
      foreach(var m in t.Methods){ sb.AppendLine(" M "+m.FullName+" "+m.Attributes+" "+m.ImplAttributes);
        if(m.HasBody){ sb.AppendLine("  L "+m.Body.MaxStackSize+" "+m.Body.InitLocals+" "+string.Join(",",m.Body.Variables.Select(v=>v.VariableType.FullName)));
          foreach(var h in m.Body.ExceptionHandlers) sb.AppendLine("  EH "+h.HandlerType+" "+h.TryStart.Offset+" "+h.TryEnd?.Offset+" "+h.HandlerStart.Offset+" "+h.HandlerEnd?.Offset+" "+h.CatchType?.FullName);
          foreach(var i in m.Body.Instructions){ string op = i.Operand is Instruction j ? "IL_"+j.Offset : i.Operand is Instruction[] js ? string.Join(",",js.Select(q=>q.Offset)) : i.Operand?.ToString(); sb.AppendLine("  "+i.Offset+" "+i.OpCode+" "+op);} } } }
    return sb.ToString(); }
  var da=Dump(a); var db=Dump(b); Console.WriteLine(da==db ? "IDENTICO ("+da.Length+" chars)" : "DIFERENTE");
  if(da!=db){var la=da.Split('\n');var lb=db.Split('\n');for(int i=0;i<Math.Min(la.Length,lb.Length);i++) if(la[i]!=lb[i]){Console.WriteLine(la[i]);Console.WriteLine(lb[i]);break;}}
  return; }
if(mode=="map"){ // map orig patched depsDir out
  var a=Load(args[1],args[3]); var b=Load(args[2],args[3]);
  var bm=b.MainModule.GetTypes().SelectMany(t=>t.Methods).Where(m=>m.HasBody).ToDictionary(m=>m.FullName);
  var sb=new StringBuilder(); int n=0, other=0;
  foreach(var m in a.MainModule.GetTypes().SelectMany(t=>t.Methods).Where(m=>m.HasBody)){
    var x=Ldstr(m); var y=Ldstr(bm[m.FullName]); if(x.Count!=y.Count) throw new Exception("count "+m.FullName);
    for(int k=0;k<x.Count;k++) if((string)x[k].Operand!=(string)y[k].Operand){ sb.Append(Esc(m.FullName)).Append('\t').Append(k).Append('\t').Append(Esc((string)y[k].Operand)).Append('\n'); n++; }
    if(m.Body.Instructions.Count!=bm[m.FullName].Body.Instructions.Count) other++;
  }
  File.WriteAllText(args[4],sb.ToString(),new UTF8Encoding(false)); Console.WriteLine($"{n} strings; metodos com outra diferenca de tamanho: {other}");
}else{ // apply orig map depsDir out
  var a=Load(args[1],args[3]);
  var ms=a.MainModule.GetTypes().SelectMany(t=>t.Methods).Where(m=>m.HasBody).ToDictionary(m=>m.FullName);
  int n=0; foreach(var line in File.ReadAllLines(args[2],Encoding.UTF8)){ if(line.Length==0)continue; var p=line.Split('\t'); Ldstr(ms[Unesc(p[0])])[int.Parse(p[1])].Operand=Unesc(p[2]); n++; }
  a.Write(args[4]); Console.WriteLine($"{n} aplicadas; md5 "+Convert.ToHexString(MD5.HashData(File.ReadAllBytes(args[4]))).ToLower());
}
