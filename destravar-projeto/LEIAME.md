# destravar-projeto

Habilidade que dá ao Claude um jeito de retomar um projeto de software parado e levá-lo até o fim sem se enganar sobre o próprio estado. Nasceu do projeto AGENTES e funciona sem Docker, sem Colab e sem chave de API: só precisa de Python 3 na máquina onde o Claude trabalha.

## O que tem aqui

- `SKILL.md`: a porta de entrada, com as regras e os oito passos.
- `referencias/metodo.md`: o raciocínio por trás dos passos.
- `referencias/relatorio.md` e `referencias/relatorio.schema.json`: o formato do relatório que toda entrega leva.
- `ferramentas/radiografia.py`: mapa do projeto (arquivos, testes, frases de estado, caminhos citados que sumiram).
- `ferramentas/entrega.py`: fotografa o projeto antes e confere a entrega no fim.
- `teste/`: a prova da habilidade, com contrato em Lean e casos com gabarito. Não precisa ir junto para usar a habilidade; serve para conferir se ela faz o que diz.

## Como usar

**Num repositório do GitHub com o Claude Code:** copie esta pasta para `.claude/skills/destravar-projeto/` do repositório. O Claude encontra a habilidade sozinho quando você pedir para retomar ou terminar o projeto.

**No claude.ai:** compacte esta pasta (sem a pasta `teste/`) num arquivo .zip e envie em Configurações, na parte de habilidades.

**Neste canal:** o Claude lê a habilidade direto deste repositório.

Depois é só pedir em palavras simples, por exemplo "retome o projeto X e termine a parte Y". A entrega vem numa pasta separada, com um `relatorio.json` que diz o que ficou pronto, o que falta e a pergunta que só você responde.

## Como conferir uma entrega

Dentro de `teste/`, o `verificar.py conferir` mede a entrega no disco e o contrato em Lean dá o veredito. Veja `teste/LEIAME.md`.
