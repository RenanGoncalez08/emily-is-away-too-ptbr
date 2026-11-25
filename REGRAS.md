# Regras de tradução — Emily is Away Too (EN → PT-BR)

Projeto: tradução de fã do jogo **Emily is Away Too** (2017, passa-se nos EUA, 2006–2007, mensageiro estilo AIM).
Pasta de trabalho: `C:\Users\renan\Desktop\emily-tradutor`

## Arquivos
- Originais: `orig\<Classe>.txt` — **uma string por linha; o número da linha é o índice (idx), começando em 1.**
- Sua saída: `pt\<Classe>.txt`, uma linha por string que **muda**: `idx|texto traduzido`.
  Strings que ficam iguais (códigos de cor, `!`, `~`, nomes técnicos etc.) simplesmente **não entram** no arquivo.
- Arquivos grandes podem ser escritos em partes: `pt\<Classe>.part01.txt`, `.part02.txt`... (o validador junta todas).
- Referência de estilo já pronta: `pt\Chapter1EvelynScript.txt` (leia junto com `orig\Chapter1EvelynScript.txt`).
- Validação (obrigatória, rode até zerar os ERROS):
  `C:\Users\renan\Desktop\emily-tradutor\venv\Scripts\python.exe C:\Users\renan\Desktop\emily-tradutor\validar.py <Classe>`
  (use `-v` para ver o texto final das linhas digitadas, já com os `<` aplicados — confira se leem bem).
- **Não mexa** em nenhum outro arquivo, nem na pasta do jogo, nem em `orig\`. Só crie/edite seus `pt\...`.

## Critério da tradução (decisão do usuário)
1. **Traduza o sentido e o tom; não localize para a cultura brasileira.** O jogo se passa nos EUA nos anos 2000.
   Nada de gírias/abreviações "de MSN brasileiro" (vc, tb, blz, kkk, pq, hj...). Português claro e natural, coloquial de adolescente.
   Pode usar contrações faladas normais: "tá", "pra", "né", "tô", "a gente".
2. **Mantenha** nomes, usernames, títulos de filmes/jogos/bandas/músicas/sites (Harry Potter, Warped Tour, Senses Fail, Final Destination...),
   marcas, lugares e referências culturais americanas. Só explique/adapte se a frase deixar de fazer sentido.
3. **Piadas, trocadilhos e expressões fixas**: troque por algo que diga o mesmo em português, sem inventar humor novo nem trazer referências brasileiras.
4. **A frase tem que fazer sentido em português.** Leia o contexto (falas vizinhas) antes de traduzir; evite tradução palavra por palavra.
5. Siglas da internet: mantenha `lol`, `haha`, `omg`, `wtf`, `lmao`, `brb`. Traduza as menos óbvias:
   idk→"sei lá", jk→"brincadeira"/"tô brincando", tbh→"sinceramente", ikr→"pois é", btw→"aliás", imo→"na minha opinião",
   ty→"valeu", np→"de nada", gtg→"preciso ir", ttyl→"falo com você depois". Emoticons (`=p :p :) ;) xD D: <3 =]`) ficam iguais.
6. **Glossário fixo**: buddy list→lista de contatos · buddy info/profile→perfil · screenname→nome de usuário · away message→mensagem de ausência ·
   sign on/off→entrar/sair · icon→ícone · chat log→histórico de conversa · highschool→ensino médio · senior year→último ano do ensino médio ·
   college→faculdade · prom→baile de formatura · Mr./Mrs./Ms.→sr./sra./srta. · mom/dad→mãe/pai · "awesome/sick/cool" → incrível/demais/legal (varie).
7. **Gênero**: Emily e Evelyn são mulheres (fale delas e por elas no feminino: "obrigada", "animada"). **O jogador não tem gênero definido**:
   evite adjetivos/particípios flexionados para o jogador ("valeu" em vez de "obrigado", "tá certo" em vez de "tem razão"... reformule).
   Se for inevitável, use a forma masculina genérica, mas tente reformular antes.
8. **Vozes**: Evelyn (punk4eva) é enérgica, estica as últimas letras ("yoooo", "chillinn" → "eaaai", "relaxandoo"), tudo minúsculo, quase sem apóstrofo.
   Emily (emerz35) é mais doce/tímida no começo, usa "haha", "=p", minúsculas. Mantenha as marcas de personalidade (esticar letra, minúsculas, emoticons).
   Mantenha letras minúsculas onde o original é minúsculo. **Mantenha os acentos corretos** (a fonte do jogo já suporta á à â ã é ê í ó ô õ ú ü ç).
9. Não aumente demais o texto. Opções do jogador aparecem em caixa pequena (3 linhas): **opção ≤ ~34 caracteres**. Falas longas de NPC podem quebrar em várias linhas.

## Mecânica do jogo (NÃO quebre)
- Cada diálogo tem: fala do NPC → **3 opções** curtas do jogador → **3 versões "digitadas"** (uma por opção, terminam em `~`) que o jogo escreve letra por letra.
- Na versão digitada, **`<` significa apagar o caractere anterior** (backspace), e `~` no fim = enviar a mensagem.
  Os erros de digitação e o `<` são propositais: `hey em<velyn!~` aparece como "hey evelyn!".
  Na tradução, **recrie o efeito em português** com erros plausíveis; o texto final (depois de aplicar os `<`) tem que ser a frase correta.
  Cuidado com a CONTAGEM: cada `<` apaga 1 caractere já digitado. Exemplo: `oi evr<elyn!~` → digita "oi evr", apaga o "r", digita "elyn!" → "oi evelyn!".
  Padrões comuns do original: errar uma letra e apagar (`mei<<édio` → "médio"); começar a frase errada, apagar tudo e recomeçar
  (`uhh <<<<tá bom~` — 4 `<` apagam "uhh "); digitar um pedaço que será apagado com vários `<` (`eu conheço o stx<eve?~`).
  Deve haver **no máximo tantos `<` quanto caracteres digitados antes**; o validador acusa se passar.
- A versão digitada de uma opção deve **dizer o mesmo que a opção** (mais a continuação que o original acrescenta), e a **ordem** das 3 versões
  tem que casar com a ordem das 3 opções.
- Cada string é **1:1**: não junte, não divida, não reordene linhas. Se uma linha original é só `~`, `!`, `00FFFF`, nome técnico etc., **não a inclua**.
- Fragmentos: algumas strings são pedaços montados no código (ex.: `"yoooo "` + nome do jogador + `"!"`). Mantenha **espaços iniciais e finais**
  exatamente como no original e escreva o pedaço de modo que a frase final funcione com o nome/valor encaixado no mesmo ponto.
  **Espaço no começo ou no FIM da linha**: o editor corta espaços no fim, então escreva `\s` no lugar do espaço (ex.: `3|eaaai\s`). `\s` vale em qualquer posição.
- Preserve **exatamente**: tags `<color=#...>`, `</color>`, `<size=..>`, `<link>`, `{0}`, `\n` (barra + n, literal, é quebra de linha) e `\\n`.
  Código de cor / nomes de arquivo / URLs / usernames / chaves internas **não** se traduzem.
- Caracteres permitidos (os únicos com glifo na fonte): ASCII comum + `áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇ…`.
  **Não use** travessão (—, –), aspas curvas (“ ” ‘ ’), « », ¿ ¡, º ª. Use `-`, `"` e `'` retos. O validador acusa.

## Como trabalhar
1. Leia o `orig\<Classe>.txt` INTEIRO antes de começar (a conversa ramifica; a coerência depende do contexto).
2. Traduza em ordem, em blocos (~200–300 linhas por vez), gravando em `pt\<Classe>.partNN.txt` ou direto em `pt\<Classe>.txt`.
3. Rode o validador, corrija todos os ERROS (avisos de "opção longa" só se forem mesmo opções do jogador), rode `-v` e leia as linhas digitadas.
4. No fim, responda com um resumo curto: classes feitas, nº de strings traduzidas/ignoradas, decisões de tradução relevantes (apelidos, termos que você fixou) e dúvidas.
