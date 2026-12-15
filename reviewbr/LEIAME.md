# reviewbr (habilidade enxuta)

Pacote no formato do `destravar-projeto`: `SKILL.md` curto, sem método nem área preferidos; cinco
ferramentas determinísticas (`ferramentas/`, entre elas `montar_resultado.py`, que monta o resultado a
partir do livro da pasta); o formato comum do resultado (`referencias/formato.md`);
e o teste em `teste/`, escrito antes da habilidade (`teste/VERMELHO.txt` guarda as falhas de antes).

## O teste

- `teste/Contrato.lean`: as regras R1 a R13 do desenho (R1 a R6 críticas), a comparação entre braços
  com margem 1, e 17 teoremas provados pelo Lean 4.36.0, sem sorry, sem axioma novo, sem native_decide.
- `teste/verificar.py`: mede os fatos nos arquivos do resultado e nas conferências externas e pede o
  veredito ao Lean; quando a pasta tem o livro (`buscas.jsonl`, `brutos/`), mede pelo livro e não pela
  cópia que o resultado faz dele; um espelho em Python tem de concordar com o Lean.
- `teste/conferir_fontes.py`: confere o registro das fontes oficiais (`teste/fontes/`): quem é canônico
  em cada método, a diretriz oficial de cada um, 2 fontes oficiais para autismo e para altas
  habilidades, e se um instrumento pode ser usado numa data (lista do CFP).
- `teste/juizes/conferir_juizes.py`: confere o que os juízes decidem (cegueira, evidência literal,
  perguntas de controle, concordância, recálculo do veredito formal) e gera e lê o arquivo `.md` que
  cada IA de outra empresa responde.
- `teste/autoteste.py`: prova que o teste não é vazio (aprova o caso honesto e reprova cada mentira
  conhecida pela regra certa). `python3 -I teste/autoteste.py`
- `teste/rubrica.json`: os critérios do cânone, só para o juiz. Nenhuma passagem foi lida ainda.

## O que ainda não está conferido

- As passagens das obras canônicas (todas `nao_conferido`) e a CID-11 em página da OMS.
- A conferência de DOIs na rede: o registro da Crossref recusou conexão neste ambiente em 15/12/2026.
- O teste não está congelado (`verificar.py congelar` só com o aceite do dono).
