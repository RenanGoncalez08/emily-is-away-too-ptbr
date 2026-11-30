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
| `instalador/` | Pacote pronto para jogadores (`INSTALAR.bat`, `DESINSTALAR.bat`, dados) |
| `ferramentas/pacote/` | Geração do pacote: mapa dos diálogos (Mono.Cecil) e patches binários das cenas |
| `patch_traducao.ps1` | Aplica as traduções na DLL (Mono.Cecil), partindo da DLL original do backup |
| `patch_cenas.py` | Aplica `pt/cenas.txt` nos arquivos de cena |
| `build_font.py` | Acrescenta glifos acentuados à fonte (UnityPy) |
| `extrair_strings.ps1`, `gen_orig.py` | Extraem as strings originais da DLL para `orig/` |
| `tom.py`, `formal.py`, `flagged.py`, `estica.py` | Revisão de consistência de tom |

## Como instalar (jogadores)
1. Baixe `EmilyIsAwayToo-TraducaoPTBR.zip` em [Releases](../../releases) (ou a pasta `instalador/` deste repositório).
2. Na Steam: botão direito em Emily is Away Too > Gerenciar > Procurar arquivos locais.
3. Coloque a pasta `TraducaoPTBR` dentro da pasta do jogo, ao lado de `EmilyIsAwayToo.exe`.
4. Dê dois cliques em `INSTALAR.bat`. Para voltar ao inglês, use `DESINSTALAR.bat`.

O instalador confere a versão do jogo, faz backup dos originais em `TraducaoPTBR\backup` e não contém arquivos do jogo:
- os diálogos são aplicados na DLL de quem instala (`dados/dialogos.tsv` + Mono.Cecil, compilado na hora pelo PowerShell);
- cenas e fonte vêm como patches binários (`dados/cenas/*.emdelta`) que só contêm os bytes novos.

Se a Steam atualizar ou verificar o jogo, rode o `INSTALAR.bat` de novo.

## Gerar o pacote (desenvolvimento)
Requer o jogo original (backup) e a versão traduzida gerada pelos scripts abaixo.
1. Aplique a tradução com `patch_traducao.ps1`, `patch_cenas.py` e `build_font.py` (precisa de `Mono.Cecil` 0.11.5 em `cecil-dl/x/lib/net40/` e de um venv com `UnityPy`, `pillow`, `numpy`, `scipy`; gere antes os originais com `extrair_strings.ps1` e `gen_orig.py`; valide com `validar.py <Classe>`).
2. Mapa dos diálogos: `dotnet run --project ferramentas/pacote/MapaDialogos -- map <DLL original> <DLL traduzida> <pasta Managed> instalador/dados/dialogos.tsv` (copie o `Mono.Cecil.dll` netstandard2.0 para a pasta do projeto).
3. Patches das cenas e da fonte: `python ferramentas/pacote/mkdelta.py <original> <traduzido> instalador/dados/cenas/<arquivo>.emdelta` para `level1`..`level4` e `resources.assets`.
4. Atualize os hashes MD5 no topo de `instalador/dados/instalar.ps1` se algum arquivo mudar.

Os caminhos nos scripts de tradução assumem `Desktop\emily-tradutor` e `Desktop\backup-emily-is-away-too`; ajuste conforme o seu ambiente.

## Aviso
Projeto de fã sem fins lucrativos. *Emily is Away Too* é de Kyle Seeley; compre o jogo na Steam para usar esta tradução.
