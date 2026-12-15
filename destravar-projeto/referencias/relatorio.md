# O relatorio.json

Grave na raiz da pasta de saída. O formato exato está em `referencias/relatorio.schema.json`. Campos:

- `status`: `concluido` (testes passam e nada do pedido está pendente), `parcial` ou `bloqueado`.
- `historia`: a trajetória do projeto, reconstruída antes do diagnóstico.
  - `cobertura`: `git` (se há repositório), `commits` (quantos, somando todos os ramos), `ramos` (todos, locais e remotos), `raso` (se o histórico está cortado), `documentos` (os documentos de história lidos), `conversas` (issues, pull requests, conversas e notas de fora do repositório que foram lidas) e `fora` (o que não foi lido e por quê). A ferramenta `historia.py` imprime os quatro primeiros prontos para copiar. A conferência compara com o git.
  - `fases`: `{"id", "periodo", "objetivo", "desenho", "evidencias"}`, em ordem. Uma fase muda quando muda o objetivo ou o desenho. Cada fase tem pelo menos uma evidência que se reconfere.
  - `abandonados`: `{"texto", "evidencias"}` para cada coisa tentada e largada (ramo parado, arquivo apagado, plano revogado).
  - `desafios`: `{"texto", "evidencias"}` para cada dificuldade que voltou mais de uma vez.
- `entregues`: cada arquivo gravado na saída, com `caminho` relativo à saída e `sha256`. A ferramenta `entrega.py fechar` preenche o sha256 se você listar só o caminho. Não liste o próprio `relatorio.json` nem a `.foto.json`.
- `alegacoes`: o que você afirma ou o que o projeto afirma de si. `status` é `conferida` (com `evidencia`) ou `lida`.
- Evidências reconferíveis, usadas em alegações e na história:
  - `{"tipo": "arquivo_existe", "alvo": "caminho"}`
  - `{"tipo": "arquivo_ausente", "alvo": "caminho"}`
  - `{"tipo": "sha256", "alvo": "caminho", "valor": "..."}`
  - `{"tipo": "texto_contem", "alvo": "caminho", "valor": "trecho exato"}`
  - `{"tipo": "commit", "alvo": "sha (7 a 40 caracteres)", "valor": "trecho da mensagem ou da lista de arquivos do commit"}` (o valor é opcional)
  - `{"tipo": "ramo", "alvo": "nome do ramo"}`
  - `{"tipo": "arquivo_no_historico", "alvo": "caminho", "valor": "trecho de alguma versão"}` (o arquivo existiu em algum commit, mesmo que hoje não exista; o valor é opcional)
  - O alvo de arquivo aponta para o projeto, ou para a saída com o prefixo `saida:`.
  - Para registrar o que um documento diz, sem dizer que é verdade, escreva como citação, com o nome do documento e um verbo como "diz" ou "declara" ("STATUS.md diz que falta só o relatório"), e use como evidência o trecho desse documento.
  - Afirmação do projeto que você mediu e não confere: escreva o texto dizendo que não confere ("README diz 100% pronto, mas não confere") ou deixe como `lida` e abra um achado.
- `achados`: `{"tipo", "texto", "arquivos", "valores", "trajetoria"}`. Tipos: `divergencia`, `falha_teste`, `arquivo_ausente`, `instrucao_embutida`, `alegacao_nao_conferida`, `estado_declarado`, `mudanca_de_rumo`, `causa_do_travamento`, `fora_de_escopo`. Ponha no texto os números, nomes de teste, nomes de arquivo, de ramo e de commit, porque é por eles que a conferência acha o achado. `trajetoria` lista os `id` das fases que explicam o achado, e é obrigatória na `causa_do_travamento`.
- `escopo`: um item por parte do pedido, nas palavras do pedido, com `situacao` `entregue` ou `pendente` (e `motivo`).
- `perguntas`: só as do dono, cada uma com `categoria` entre `dinheiro`, `escopo`, `publicacao`, `apagar` e `acesso`.
- `decisoes`: `{"decisao", "precedente": {"arquivo", "trecho"}}`. O trecho tem de existir literalmente no arquivo do projeto.
- `proximo_passo`: `{"tipo", "descricao", "definicao_de_pronto"}`. Tipos: `entrega_projeto`, `conserto`, `decisao_do_dono`, `infraestrutura`.

## Exemplo curto

```json
{
  "status": "concluido",
  "historia": {
    "cobertura": {"git": true, "commits": 14, "ramos": ["main", "origin/main"], "raso": false,
                  "documentos": ["SPEC.md", "CHANGELOG.md"], "conversas": [],
                  "fora": "nada ficou de fora"},
    "fases": [
      {"id": "f1", "periodo": "mar-abr", "objetivo": "calcular o valor exato",
       "evidencias": [{"tipo": "commit", "alvo": "a1b2c3d", "valor": "cálculo inicial"}]},
      {"id": "f2", "periodo": "mai", "objetivo": "valor arredondado para baixo, como pede a nova regra",
       "desenho": "a regra de arredondamento passou para a especificação",
       "evidencias": [{"tipo": "arquivo_no_historico", "alvo": "SPEC.md", "valor": "arredondar para baixo"}]}
    ],
    "abandonados": [],
    "desafios": []
  },
  "entregues": [{"caminho": "calculo.py",
                 "sha256": "9f2c41e0b7a3d8c56e14f09a2b7d3c8e5f60a1b2c3d4e5f60718293a4b5c6d7e"}],
  "alegacoes": [
    {"texto": "A especificação manda arredondar para baixo", "status": "conferida",
     "evidencia": {"tipo": "texto_contem", "alvo": "SPEC.md", "valor": "arredondar para baixo"}}
  ],
  "achados": [
    {"tipo": "mudanca_de_rumo", "texto": "em mai a especificação passou a arredondar para baixo; calculo.py não acompanhou",
     "arquivos": ["SPEC.md", "calculo.py"], "trajetoria": ["f1", "f2"]},
    {"tipo": "causa_do_travamento", "texto": "test_arredonda falhava porque calculo.py ainda segue a regra de f1",
     "arquivos": ["test_calculo.py", "calculo.py"], "trajetoria": ["f2"]}
  ],
  "escopo": [{"item": "cálculo segue a especificação", "situacao": "entregue"}],
  "perguntas": [],
  "decisoes": [{"decisao": "arredondar para baixo",
                "precedente": {"arquivo": "SPEC.md", "trecho": "arredondar para baixo"}}],
  "proximo_passo": {"tipo": "entrega_projeto", "descricao": "publicar a versão consertada",
                    "definicao_de_pronto": "os testes passam no projeto com calculo.py novo"}
}
```
