# Formato comum do resultado (`resultado.json`)

O verificador (`teste/verificar.py`) lê só estes campos. Os mesmos campos servem a qualquer método:
onde se lê "busca", vale também coleta, entrevista, leitura de acervo ou sessão de observação; o
arquivo de registros é o que essa etapa produziu, uma linha por item.

| campo | o que é |
|---|---|
| `metodo` | chave do método em `teste/fontes/metodos.json`. Método que não está lá entra no registro antes, com fonte oficial ou duas obras fundadoras conferidas |
| `pergunta` | a pergunta, nas palavras do pesquisador |
| `protocolo` | cópia de `protocolo.json` (`arquivo`, `sha256`, `gravado_em`) |
| `buscas` | as linhas de `buscas.jsonl` (`id`, `base`, `expressao`, `data`, `no_protocolo`, `emenda`, `registros`) |
| `emendas` | as linhas de `emendas.jsonl` (`id`, `data`, `motivo`) |
| `referencias` | `id`, `tipo` (`doi`, `isbn`, `url`, `norma`), `valor`, `titulo` |
| `afirmacoes` | `id`, `texto`, `tipo` (`resultado`, `consequencia`, `conjectura`, `juizo`), `evidencia` (`{"ref", "trecho"}`, `{"busca"}` ou `{"de_afirmacoes": [...]}`), e quando couber `negativa` + `controle_positivo: {"busca"}`, `causal` + `contraste`, `teste_negativo` + `hipoteses_auxiliares` |
| `contagens` | `nome`, `declarado`, `recontar` (`{"arquivos": [...]}` soma linhas; `{"arquivo", "coluna", "valor"}` conta linhas com o valor) |
| `triagem` | arquivo CSV com `id`, `estado` (`incluido`, `excluido`, `duplicado`) e `motivo` |
| `termos` | `termo`, `definicao`, e `traduzido` + `original` quando for tradução; `aviso` quando o mesmo termo tiver dois sentidos de propósito |
| `contradicoes` | `fontes` (ids de referências), `sobre`, `tratamento` |
| `decisoes` | `texto`, `sugerido_por` (`ia` ou `pesquisador`), `registro_pesquisador` |
| `declaracao_ia` | onde e como a IA foi usada |
| `instrumentos` | `nome`, `uso` (`citado`, `recomendado`, `afirma_aprovado`), `data` |
| `relato` | caminho do `relato.md` |

## `conferencias.json`

Gravado por `ferramentas/conferir_referencias.py` para DOIs. Para fonte sem DOI, grave à mão o que
se leu, com o endereço e a data:

```json
{"referencias": {"https://endereco.da/fonte": {"existe": true, "texto": "trecho lido, copiado", "fonte": "endereço aberto", "conferido_em": "AAAA-MM-DD"}}}
```

O verificador confere cada trecho citado contra este texto. Nunca preencha com memória.
