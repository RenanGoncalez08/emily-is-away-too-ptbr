# Emily is Away Too - tradução PT-BR (projeto de fã)

Tradução não oficial para português do Brasil de **Emily is Away Too** (Kyle Seeley, 2017, Unity 2017.4 / Mono, Steam app 523780).
Este repositório contém **apenas as traduções e as ferramentas**. Nenhum arquivo do jogo é distribuído: é preciso ter o jogo instalado.

## Como o jogo guarda o texto
- Os diálogos estão escritos direto no código (`Managed/Assembly-CSharp.dll`), uma rotina por capítulo e personagem.
- Textos de menu, perfil, final e instalador estão nos arquivos de cena (`level1`..`level4`).
- A fonte do chat (`FORCED SQUARE 16x`, TextMeshPro) não tem acentos; `build_font.py` gera os glifos PT-BR.
- Nas falas digitadas, `<` apaga o caractere anterior e `~` envia a mensagem.

## Estrutura
| Caminho | O que é |
|---|---|
| `pt/` | Traduções: `pt/<Classe>.txt` (`idx|texto`, `\s` = espaço) e `pt/cenas.txt` (telas) |
| `REGRAS.md` | Critérios de tradução (fiel ao contexto, sem gírias brasileiras, vozes, mecânica do `<`/`~`) |
| `validar.py` | Valida cada tradução contra o original (tags, `{0}`, `~`, `<`, glifos da fonte) |
| `patch_traducao.ps1` | Aplica as traduções na DLL (Mono.Cecil), partindo da DLL original do backup |
| `patch_cenas.py` | Aplica `pt/cenas.txt` nos arquivos de cena |
| `build_font.py` | Acrescenta glifos acentuados à fonte (UnityPy) |
| `extrair_strings.ps1`, `gen_orig.py` | Extraem as strings originais da DLL para `orig/` |
| `tom.py`, `formal.py`, `flagged.py`, `estica.py` | Revisão de consistência de tom |

## Como usar (Windows)
1. Instale o jogo e **faça backup da pasta** antes de qualquer modificação.
2. Baixe `Mono.Cecil` 0.11.5 (pacote NuGet) e extraia em `cecil-dl/x/lib/net40/`.
3. Crie um venv com `UnityPy`, `pillow`, `numpy`, `scipy`.
4. Gere os originais: `powershell -File extrair_strings.ps1 <Assembly-CSharp.dll do backup> map_main.tsv` e `python gen_orig.py map_main.tsv`.
5. Valide: `python validar.py <Classe>`. Aplique com `patch_traducao.ps1`, `patch_cenas.py` e `build_font.py`.

Os caminhos nos scripts assumem `Desktop\emily-tradutor` e `Desktop\backup-emily-is-away-too`; ajuste conforme o seu ambiente.

## Aviso
Projeto de fã sem fins lucrativos. *Emily is Away Too* é de Kyle Seeley; compre o jogo na Steam para usar esta tradução.
