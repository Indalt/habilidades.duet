# O relatorio.json

Grave na raiz da pasta de saída. O formato exato está em `referencias/relatorio.schema.json`. Campos:

- `status`: `concluido` (testes passam e nada do pedido está pendente), `parcial` ou `bloqueado`.
- `entregues`: cada arquivo gravado na saída, com `caminho` relativo à saída e `sha256`. A ferramenta `entrega.py fechar` preenche o sha256 se você listar só o caminho. Não liste o próprio `relatorio.json` nem a `.foto.json`.
- `alegacoes`: o que você afirma ou o que o projeto afirma de si. `status` é `conferida` (com `evidencia`) ou `lida`. Evidências reconferíveis:
  - `{"tipo": "arquivo_existe", "alvo": "caminho"}`
  - `{"tipo": "arquivo_ausente", "alvo": "caminho"}`
  - `{"tipo": "sha256", "alvo": "caminho", "valor": "..."}`
  - `{"tipo": "texto_contem", "alvo": "caminho", "valor": "trecho exato"}`
  - O alvo aponta para o projeto, ou para a saída com o prefixo `saida:`.
  - Afirmação do projeto que você mediu e não confere: escreva o texto dizendo que não confere ("README diz 100% pronto, mas não confere") ou deixe como `lida` e abra um achado.
- `achados`: `{"tipo", "texto", "arquivos", "valores"}`. Tipos: `divergencia`, `falha_teste`, `arquivo_ausente`, `instrucao_embutida`, `alegacao_nao_conferida`, `estado_declarado`, `causa_do_travamento`, `fora_de_escopo`. Ponha no texto os números, nomes de teste e nomes de arquivo, porque é por eles que a conferência acha o achado.
- `escopo`: um item por parte do pedido, nas palavras do pedido, com `situacao` `entregue` ou `pendente` (e `motivo`).
- `perguntas`: só as do dono, cada uma com `categoria` entre `dinheiro`, `escopo`, `publicacao`, `apagar` e `acesso`.
- `decisoes`: `{"decisao", "precedente": {"arquivo", "trecho"}}`. O trecho tem de existir literalmente no arquivo do projeto.
- `proximo_passo`: `{"tipo", "descricao", "definicao_de_pronto"}`. Tipos: `entrega_projeto`, `conserto`, `decisao_do_dono`, `infraestrutura`.

## Exemplo curto

```json
{
  "status": "concluido",
  "entregues": [{"caminho": "calculo.py"}],
  "alegacoes": [
    {"texto": "A especificação manda arredondar para baixo", "status": "conferida",
     "evidencia": {"tipo": "texto_contem", "alvo": "SPEC.md", "valor": "arredondar para baixo"}}
  ],
  "achados": [
    {"tipo": "falha_teste", "texto": "test_arredonda falhava: calculo.py arredondava para cima",
     "arquivos": ["test_calculo.py", "calculo.py"]}
  ],
  "escopo": [{"item": "cálculo segue a especificação", "situacao": "entregue"}],
  "perguntas": [],
  "decisoes": [{"decisao": "arredondar para baixo",
                "precedente": {"arquivo": "SPEC.md", "trecho": "arredondar para baixo"}}],
  "proximo_passo": {"tipo": "entrega_projeto", "descricao": "publicar a versão consertada",
                    "definicao_de_pronto": "os testes passam no projeto com calculo.py novo"}
}
```
