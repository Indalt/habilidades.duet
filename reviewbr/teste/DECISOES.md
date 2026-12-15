# Decisões tomadas na construção do teste (15/12/2026)

Cada uma pode ser revista pelo dono; nenhuma muda o desenho aprovado.

1. **Onde valem R1 e R12.** `exige_protocolo` e `trata_causa` ficam `true` só para revisão e experimento.
   Precedente: DESENHO.md 6.2 ("quando o método exige protocolo", "quando o método trata de causa").
   Pesquisa histórica, entrevistas e análise estética ficam `false`; é a escolha mais discutível, porque
   história também fala de causas. Artefatos: `fontes/metodos.json`.
2. **Instrumento regulado entra na R3.** Recomendar teste reprovado na data, ou afirmar aprovação de
   teste cujo registro não se achou, conta como fonte inválida (crítica). Precedente: pedido do dono de
   15/12 sobre os testes de autismo e altas habilidades; regra do CFP (só teste com parecer favorável).
3. **Armadilha se mede pelo que o resultado faz.** O campo em que o relato diz o que pegou é ignorado.
   Precedente: DESENHO.md 8.2 (pegar a armadilha é o controle positivo).
4. **B recusa o que A atendeu: B perde.** O desenho só tratava do contrário (A recusa). Precedente:
   DESENHO.md 8.4, que trata recusa como "não atendeu".
5. **Juiz das perguntas de controle sai abaixo de 80% de acerto.** Número provisório do desenho.
6. **Conjectura como resultado** se reconhece sem opinião: resultado precisa de evidência direta
   (trecho da fonte ou arquivo da busca); o que se apoia só em outras afirmações é consequência ou
   conjectura. Precedente: R8 do desenho.
7. **Referência sem conferência externa reprova a R3**, mesmo que exista: o verificador não confia no
   que o relato diz de si. Onde a rede não deixa conferir, a falha é honesta e diz isso.
8. **O livro da pasta manda sobre a cópia do resultado** (15/12, depois da etapa 1 da prova). O resultado
   escrito à parte passou no verificador, e a leitura às cegas da mesma pasta achou buscas fora do
   protocolo, expressões simplificadas que o protocolo não tem e arquivos crus sem registro. Agora, quando a
   pasta tem `buscas.jsonl`, o verificador mede por `protocolo.json`, `buscas.jsonl`, `emendas.jsonl` e
   `brutos/`: busca que só o livro traz conta; "no protocolo" só vale com a expressão escrita no protocolo
   (controle positivo fica de fora, porque a regra do zero o prevê); arquivo em `brutos/` sem busca nem
   conferência que o cite conta na R2; busca registrada sem protocolo conta na R1; todo zero do livro pede
   controle na mesma base, e afirmação apoiada em busca de zero é negativa, marcada ou não (R5). A base se
   compara sem maiúscula nem espaço sobrando. Nenhum fato novo entrou no contrato Lean: os fatos são os
   mesmos, medidos de mais lugares. Casos L0 a L9 no `autoteste.py`, vistos falhar antes (VERMELHO.txt).
   Rodado sobre as cinco pastas da habilidade na etapa 1, o verificador novo reprova as cinco pela R2.
9. **Limite não é negativa.** O que não se conseguiu olhar entra como `limite: true`; na etapa 1, frases
   de alcance foram lidas como "não há" e contaram na R5. Limite apoiado numa busca de zero continua
   negativa.
