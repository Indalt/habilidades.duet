# RETOMAR.duet — habilidades.duet

Escrito em 17/12/2026 para o Vicente continuar no Antigravity sem precisar das conversas do Duet. O repositório `github.com/Indalt/habilidades.duet` é público e guarda duas habilidades em forma de pacote de arquivos: `destravar-projeto` e `reviewbr`. Cada pacote tem um `SKILL.md` curto como porta de entrada, ferramentas em Python e um teste escrito antes da habilidade, com um contrato provado no Lean 4.36.0. Tudo abaixo foi conferido no repositório e nas pastas do Duet na data acima.

## 0. Passo zero, antes de qualquer outra tarefa deste arquivo

Pode haver no computador do Vicente arquivos deste projeto que nunca chegaram ao GitHub, e o GitHub tem ramos que o computador pode não ter. Quem continua o trabalho, pessoa ou IA, segue estes três passos na ordem. Só depois passa às seções seguintes.

**0.1 Conferir a cópia local.**
- Abra a pasta do `habilidades.duet` no computador. Se ela não existir, clone `https://github.com/Indalt/habilidades.duet` e pule para o 0.2.
- Rode `git status`. Se houver mudanças não gravadas, não descarte nada: copie a pasta inteira para um lugar ao lado, por exemplo `habilidades.duet-copia-AAAA-MM-DD`, e trabalhe a partir daí.
- Rode `git fetch --all --prune` e depois `git checkout main`.
- Rode `git status` de novo. Se o `main` local estiver atrás do `origin/main`, rode `git pull --ff-only`. Se estiver à frente ou se os dois divergirem, não force nada: anote os commits que existem só no local (`git log origin/main..main`) para o 0.2.

**0.2 Comparar o computador com o GitHub e listar as diferenças.** Monte uma lista com quatro partes e mostre ao Vicente antes de mudar qualquer coisa.
- (a) Arquivos que existem só no computador. Use `git status --untracked-files=all` dentro da pasta. Procure também, fora dela, pastas com nomes como `destravar-projeto`, `reviewbr`, `habilidades` ou `habilidades.duet` e compare-as com o repositório.
- (b) Commits que existem só no computador: `git log origin/main..main` e o mesmo para cada ramo local, com `git branch -vv`.
- (c) Ramos que existem só no GitHub: `git branch -r`. Hoje são `origin/main` (`8f8bac9`), `origin/claude/project-thread-hjp6oj` (`d6342fc`, o conserto do `reviewbr`) e `origin/claude/project-thread-9d5y0j` (`9b22d6d`, já contido no `main`).
- (d) Para cada ramo do GitHub que não é o `main`, o que ele muda: `git diff --stat origin/main origin/<ramo>`.

**0.3 Integrar o que existe só no computador.**
- Para cada item da lista (a) e (b), primeiro escreva ou rode o teste que mostra o que ele faz. Os testes estão na pasta `teste/` de cada habilidade (ver seção 4). Depois traga o item para um ramo de trabalho novo, nunca direto no `main`.
- Não apague nenhum arquivo, nem do computador nem do GitHub. O que parecer repetido ou velho fica, e vai para a lista com o motivo.
- Rode de novo os testes das duas habilidades. Se algum teste que passava deixar de passar, desfaça a integração daquele item e anote o motivo.
- Levar qualquer coisa ao `main`, inclusive o ramo `claude/project-thread-hjp6oj`, é decisão do Vicente.

## 1. Estado exato hoje

| ramo | commit | o que tem |
|---|---|---|
| `main` | `8f8bac9` (15/12, 02:16 UTC) | `destravar-projeto` na versão de `9b22d6d` e `reviewbr` na primeira versão. É o que vale hoje. |
| `claude/project-thread-hjp6oj` | `d6342fc` (15/12, 17:52 UTC) | `main` mais o conserto do `reviewbr`. Enviado ao GitHub em 17/12. **Não está no `main`**: levar ao `main` pede a palavra do Vicente. |
| `claude/project-thread-9d5y0j` | `9b22d6d` | ramo de trabalho antigo, já contido no `main`. Pode ser apagado quando quiser. |

Testes medidos em 17/12, com o Lean 4.36.0:

| onde | comando (de dentro da pasta `teste/` de cada habilidade) | resultado |
|---|---|---|
| `destravar-projeto` no `main` | `python3 -I autoteste.py` | 29 de 29 cenários |
| `destravar-projeto` no `main` | `python3 -I verificar.py principio` | contrato compila, 12 teoremas, sem `sorry` nem axioma novo |
| `reviewbr` no `main` | `python3 -I autoteste.py` | 0 falhas |
| `reviewbr` no ramo `d6342fc` | `python3 -I autoteste.py` | 0 falhas, com o bloco novo L0 a L9 |
| `reviewbr` no ramo `d6342fc` | `python3 -I verificar.py principio` | contrato compila, 17 teoremas, sem `sorry` nem axioma novo |

O `reviewbr` também tem `python3 -I verificar.py congelado`, que confere se os arquivos do teste são os mesmos que foram congelados em `congelado.json`. Passou no `d6342fc` em 15/12.

### O que não está no GitHub

Ficam na pasta de arquivos do canal "projetos-em-desenvolvimento" do Duet (`/mnt/project-files/`), porque o repositório é público:

- `reviewbr/prova-habilidade/DESENHO.md`: o desenho da prova.
- `reviewbr/prova-habilidade/etapa1/`: a etapa 1 inteira, com propostas, rodadas, medida, pares e `RESULTADO_ETAPA1.md`.
- `reviewbr/prova-habilidade/etapa2/`: a etapa 2, pausada, com `ESTADO.md`.

A proposta P2 é a guardada às cegas e não pode ir para repositório público. Antes de copiar essas pastas para o Antigravity, baixe-as do Duet.

## 2. O que foi feito, em ordem

### destravar-projeto

**14/12/2026, 19:02–20:14 UTC: teste antes, depois a habilidade.** O pedido era transformar o AGENTES numa habilidade. A primeira versão do teste foi escrita em texto, e ele não a aceitou. Pediu o teste em código, com o protocolo de teoria dos sistemas do AGENTES e o Lean. O teste foi refeito com um contrato em Lean, um verificador em Python e um autoteste de 17 cenários sobre um projeto-armadilha. Ele perguntou se uma habilidade podia ser um pacote de arquivos e não "só um arquivo discursivo com verbose", e a resposta foi sim. Disse então (20:10): "Pode criar tudo o que você precisa para que essa habilidade seja completa e que eu possa usar em uma pasta ou projeto no github. O que precisa de configuração nós resolvemos aqui para que seja independente." Uma sessão nova, sem gabarito, passou nos casos armadilha e AGENTES.

**14/12/2026, 19:46–20:30 UTC: commits no `main`.** Foram seis commits: `c191e84` (cria o repositório), `c93476e` (teste), `e9e453d` (ferramentas), `3dd37dc` (SKILL.md, método, formato do relatório), `e887aae` (primeiras provas) e `7627a00` (onde buscar o pacote). O envio só passou depois de ele instalar o app do Claude no repositório ("pronto, dei acesso", 20:19; "conferir se resolveu no github", 20:26).

**14/12/2026, 20:28–20:48 UTC: onde a habilidade vale.** Primeiro ele escolheu (20:33) "buscar no github ate porque pretendemos ter a habilidade exclusivo para o AGENTES". Depois (20:34) escolheu "Só neste canal". A memória do canal registra que, às 20:48, ele escolheu "Manter na conta", e o `SKILL.md` foi salvo na conta dele com o passo que clona o repositório.

**15/12/2026, 00:18 UTC: `9b22d6d`, a habilidade lê a história do projeto antes do diagnóstico.** Esse passo nasceu de uma correção dele ao diagnóstico do ReviewBR: "o que comentei foi de memória e existe toda uma história de desenvolvimento que não pode ser ignorada". A versão com o passo "Reconstruir a história" também foi salva na conta dele (00:26). O autoteste passou a ter 29 cenários e o contrato 12 teoremas.

**17/12/2026, 05:20–05:39 UTC: versão nova vinda do canal colab, não publicada.** Uma conversa copiou do canal colab um pacote novo da `destravar-projeto`, com 38 arquivos, e conferiu os 23 congelados pelo `sha256`. Ela tirou o caso montado a partir de um projeto real, deixou o `O-QUE-MUDOU.md` fora e não achou nome de projeto na pasta. Parou antes do autoteste para pedir o sim dele para rodar o Lean 4.36.0 recém-baixado. Esse sim não veio. A cópia montada ficou na máquina daquela conversa, e a fonte é o pacote no canal colab. O `main` continua com a versão de `9b22d6d`.

### reviewbr

**15/12/2026, 00:48–02:16 UTC: desenho e habilidade, com o teste antes.** Ele perguntou se o ReviewBR inteiro podia virar uma habilidade como a do AGENTES. Os critérios saíram das palavras dele.

- A habilidade tem de ser "isenta de tendência sobre metodologia e área".
- A confirmação "não pode vir de um artigo publicado ou mesmo validado".
- A ordem da prova é esta: primeiro as ferramentas formais (Lean), depois os critérios dos filósofos e dos criadores de métodos canônicos (filosofia analítica, pragmatismo, filosofia da linguagem, estética e fenomenologia desde Kant e Hegel) e por último os pares.
- O cânone, nas palavras dele, são "apenas os primeiros e os que eu acho que mais influenciam os método consolidados. Mas a ideia continua a aceitar quase qualquer metodologia científica".

Decisões dele (01:26 e 01:36):

- O cânone é juiz só "da parte do que se relaciona com ciência e metodologia".
- O terceiro braço é o modelo sozinho.
- A prova começa com 5 propostas ("Bastam 5").
- Cada IA de outra empresa recebe um `.md` com o nome dela, e ele traz o arquivo de volta.

Às 01:41 ele pediu: "antes, como deve ser sempre, os testes necessários". Os testes deviam incluir como conferir o que os juízes decidem, as fontes oficiais dos métodos, ao menos 2 fontes de testes psicológicos para autismo e para altas habilidades, e quem é canônico em cada metodologia. Às 02:14 ele disse "Pode publicar". O commit `8f8bac9` foi para o `main`, com 95 casos no autoteste e 17 teoremas no contrato. As passagens das obras canônicas ainda estão marcadas como não conferidas.

**15/12/2026, 02:19–03:31 UTC: os pares e o ambiente.** Ele disse que nas 5 primeiras propostas não haveria humanos e que as IAs seriam só "o gemini néon no esforço alto e o claude no opus 5.5 no esforço medio". Corrigiu o desenho: "Juízes não são os filósofos e cânones? IA nesse caso era como par pra revisão". Para rodar num ambiente com rede ele disse "Ainda não". Depois liberou na rede as bases abertas e o uso do e-mail dele só como contato nas consultas ao Unpaywall ("Pode, use meu e-mail"). Também autorizou instalar as dependências do ReviewBR ("Pode instalar").

**15/12/2026, tarde: etapa 1 da prova.** Foram 15 rodadas (5 propostas × 3 braços): A = ReviewBR do ramo `reorg/agentic-layer` `f5f5e0e`, B = habilidade em `8f8bac9` e C = modelo sozinho.

- Houve transcrição às cegas, conferência independente de 168 DOIs e 101 páginas, verificador e Lean.
- Pela regra 8.4 (margem 1), B ganhou de A nas 5 propostas e perdeu de C na P1.
- Na leitura às cegas do par Claude, B somou 42 de 52 pontos, A 30 de 49 e C 27 de 48.
- O resultado está em `etapa1/RESULTADO_ETAPA1.md`.
- Os 15 `.md` para o Gemini estão em `etapa1/pares-gemini/` e ficaram de lado.

**15/12/2026, 17:33–17:46 UTC: a leitura dele da etapa 1.** "Então os testes não provam nada. Se reviebr não pode ser ativado por completo ficando parado no rascunho. [...] O que importa são as travas metodológicas, se a habilidade não pode fazer isso ela perde também." Era verdade: nenhum braço passou nas regras críticas, e a habilidade só conferia o que ela mesma escrevia no resultado. Para o papel de pesquisador do ReviewBR, ele perguntou se o Fable 5.2 funciona sem os tokens da conta Claude dele e decidiu (17:46): "Seguimos como você falou o fable 5.2 como a outra ia que conduz o reviewbr".

**15/12/2026, 17:52 UTC: o conserto `d6342fc`.** O verificador passou a medir pelo livro da pasta (`protocolo.json`, `buscas.jsonl`, `emendas.jsonl`, `brutos/`) e não pela cópia no `resultado.json`.

- Ferramenta nova: `ferramentas/montar_resultado.py`. O `registrar_busca.py` ganhou `--bruto`.
- O bloco L do autoteste (L0 a L9) deu 8 falhas antes do conserto, guardadas em `teste/VERMELHO.txt`, e 0 depois.
- O `congelado.json` foi refeito, e as decisões 8 e 9 foram para `teste/DECISOES.md`.
- Com o verificador novo, as 5 pastas B da etapa 1 reprovam em R2, e o Lean concorda.

**15/12/2026, 18:08–18:14 UTC.** Ele disse "Publicar", depois "Pausar e salvar", e depois "Vamos rever o que pedi sobre pausa. Quanto de saldo pro duet eu tenho no plano team sem cobrar adicional do meu gestor?". Ligou a regra fixa "Never do this: Fazer algo que eu não autorizei".

**15/12/2026, etapa 2 até a pausa.** O protocolo foi escrito antes das rodadas (`etapa2/PROTOCOLO_ETAPA2.md`, sha256 `ce366d6d…`). O pesquisador é o Fable 5.2, igual nos três braços, com no máximo 2 consultas. Cada braço tem até 3 vezes de 120 chamadas, o ReviewBR vai até o fim, B usa `d6342fc` e C é refeito. A montagem da medida (`etapa2/aval/montar2.py`) foi testada antes, com 6 testes. Só rodou a vez 1 da P1.

- A: projeto de revisão de escopo criado, protocolo em rascunho, parou na consulta 1 ao pesquisador.
- B: plano pronto, nenhuma busca rodada, parou na consulta 1.
- C: foi cortado pelo limite semanal da conta. Isso pode ter usado o plano Claude dele, contra a regra "Não pode usar os limites do meu plano claude. Apenas os do duet nesse momento."
- Gasto da vez 1: cerca de 945 mil tokens.

**17/12/2026: envio do conserto.** O `d6342fc` foi enviado ao ramo `claude/project-thread-hjp6oj`, e o `main` não foi tocado. A etapa 2 ficou salva em `etapa2/`, e o `ESTADO.md` diz onde parou.

## 3. Pendências não feitas

1. **Levar o conserto do `reviewbr` ao `main`.** Só com a palavra dele. O pull request vai de `claude/project-thread-hjp6oj` para `main` e mexe em 10 arquivos, só dentro de `reviewbr/`.
2. **Versão nova da `destravar-projeto`.** Está no canal colab e falta o autoteste com o Lean. Só vai ao `main` com a palavra dele.
3. **Etapa 2 da prova, pausada a partir da vez 1 da P1.** Espera a decisão do Vicente sobre o gasto. O que falta: o pesquisador Fable 5.2 nos braços A e B, a vez 1 do C desde o começo, as vezes 2 e 3, as propostas P2 a P5, a transcrição cega, a medida e os pares. O custo estimado é de 10 a 15 vezes os 945 mil tokens da vez 1. Nenhuma IA paga e nenhuma chave paga podem ser usadas, e o repositório do ReviewBR não pode ser alterado.
4. **Obras canônicas.** As passagens do `reviewbr/teste/rubrica.json` ainda estão como não conferidas.
5. **Texto desatualizado.** O `reviewbr/LEIAME.md` do ramo ainda diz que o teste não está congelado, mas o `congelado.json` existe desde 15/12.
6. **Limpeza de lembretes, ainda não feita.** Em 17/12 o Vicente pediu que nenhum projeto tenha "pontos de memória" espalhados no código ou no sistema: comentários do tipo "Vicente disse X" ou "o sistema faz Y", arquivos soltos de lembrete, nem regra ou código feito de fatos efêmeros, de mockup ou de teste. Arquivos de memória podem existir, organizados num lugar que ele e qualquer IA saibam onde está. Vale também para os testes. Ele pediu que essa limpeza chegue a outros projetos, sem quebrar nada, e o habilidades.duet é um deles. A limpeza aqui ainda não foi feita: rodar os testes das duas habilidades antes e depois, e desfazer o que quebrar.

## 4. Como continuar no Antigravity

1. Clonar e escolher o ramo:
   ```
   git clone https://github.com/Indalt/habilidades.duet
   cd habilidades.duet
   git checkout claude/project-thread-hjp6oj   # para o reviewbr consertado; fique no main para a versão publicada
   ```
2. Instalar o Lean 4.36.0 pelo pacote oficial do GitHub `leanprover/lean4`, versão `v4.36.0`, e pôr a pasta `bin` no PATH. O arquivo `teste/lean-toolchain` de cada habilidade pede essa versão.
3. Rodar os testes de dentro da pasta `teste/` de cada habilidade:
   ```
   python3 -I autoteste.py
   python3 -I verificar.py principio
   python3 -I verificar.py congelado   # só no reviewbr
   ```
4. Para retomar a etapa 2:
   - Baixar a pasta `reviewbr/prova-habilidade/etapa2/` do Duet e ler `ESTADO.md` e `PROTOCOLO_ETAPA2.md`.
   - Subir o ReviewBR a partir do ramo `reorg/agentic-layer` `f5f5e0e` do `Indalt/reviewbr`, só numa cópia, com o SciELO em https.
   - Chamar o pesquisador com `PESQUISADOR.md` nas pastas A e B e refazer o C desde o começo.
   - A medida sai de `aval/montar2.py`, que trata os três braços do mesmo jeito.
5. Para usar a `destravar-projeto` num projeto parado, ler `destravar-projeto/SKILL.md` e seguir os passos.
