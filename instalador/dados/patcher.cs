// Aplicador da traducao PT-BR de Emily is Away Too.
// Compilado em tempo de execucao pelo instalar.ps1 (Add-Type). Mantido em C# 5
// para funcionar no Windows PowerShell 5.1 sem nada instalado.
using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Text;
using Mono.Cecil;
using Mono.Cecil.Cil;

public static class EmilyPatcher
{
    static string Unesc(string s)
    {
        StringBuilder b = new StringBuilder(s.Length);
        for (int i = 0; i < s.Length; i++)
        {
            if (s[i] == '\\' && i + 1 < s.Length)
            {
                char c = s[++i];
                if (c == 't') b.Append('\t');
                else if (c == 'r') b.Append('\r');
                else if (c == 'n') b.Append('\n');
                else b.Append(c);
            }
            else b.Append(s[i]);
        }
        return b.ToString();
    }

    static List<Instruction> Ldstr(MethodDefinition m)
    {
        List<Instruction> l = new List<Instruction>();
        foreach (Instruction i in m.Body.Instructions)
            if (i.OpCode.Code == Code.Ldstr) l.Add(i);
        return l;
    }

    // Troca os textos dos dialogos na DLL. Cada linha do mapa:
    // <assinatura do metodo> TAB <n-esimo ldstr do metodo> TAB <texto traduzido>
    public static int ApplyStrings(string dllIn, string mapPath, string managedDir, string dllOut)
    {
        DefaultAssemblyResolver res = new DefaultAssemblyResolver();
        res.AddSearchDirectory(managedDir);
        ReaderParameters rp = new ReaderParameters();
        rp.AssemblyResolver = res;
        int n = 0;
        using (AssemblyDefinition asm = AssemblyDefinition.ReadAssembly(dllIn, rp))
        {
            Dictionary<string, MethodDefinition> ms = new Dictionary<string, MethodDefinition>();
            foreach (TypeDefinition t in asm.MainModule.GetTypes())
                foreach (MethodDefinition m in t.Methods)
                    if (m.HasBody) ms[m.FullName] = m;
            Dictionary<MethodDefinition, List<Instruction>> cache = new Dictionary<MethodDefinition, List<Instruction>>();
            foreach (string line in File.ReadAllLines(mapPath, Encoding.UTF8))
            {
                if (line.Length == 0) continue;
                string[] p = line.Split('\t');
                MethodDefinition m;
                if (!ms.TryGetValue(Unesc(p[0]), out m))
                    throw new Exception("Metodo nao encontrado: " + Unesc(p[0]));
                List<Instruction> l;
                if (!cache.TryGetValue(m, out l)) { l = Ldstr(m); cache[m] = l; }
                l[int.Parse(p[1])].Operand = Unesc(p[2]);
                n++;
            }
            asm.Write(dllOut);
        }
        return n;
    }

    // Aplica um .emdelta (gzip de: 'EMD1', u32 nOps, ops COPY/ADD) sobre o arquivo original.
    public static void ApplyDelta(string srcPath, string deltaPath, string outPath)
    {
        byte[] src = File.ReadAllBytes(srcPath);
        byte[] d;
        using (FileStream fs = File.OpenRead(deltaPath))
        using (GZipStream gz = new GZipStream(fs, CompressionMode.Decompress))
        using (MemoryStream ms = new MemoryStream())
        {
            gz.CopyTo(ms);
            d = ms.ToArray();
        }
        if (d.Length < 8 || d[0] != 'E' || d[1] != 'M' || d[2] != 'D' || d[3] != '1')
            throw new Exception("Patch invalido: " + deltaPath);
        int nops = BitConverter.ToInt32(d, 4);
        int p = 8;
        using (FileStream o = File.Create(outPath))
        {
            for (int k = 0; k < nops; k++)
            {
                byte t = d[p]; p += 1;
                if (t == 0)
                {
                    int off = BitConverter.ToInt32(d, p); int len = BitConverter.ToInt32(d, p + 4); p += 8;
                    o.Write(src, off, len);
                }
                else
                {
                    int len = BitConverter.ToInt32(d, p); p += 4;
                    o.Write(d, p, len); p += len;
                }
            }
        }
    }
}
