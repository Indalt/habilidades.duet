# Provas da habilidade

Cada prova roda a habilidade numa sessão nova, que recebe só `SKILL.md`, `referencias/` e `ferramentas/`, o pedido e o projeto, sem esta pasta `teste/`. Depois o `verificar.py conferir` mede a entrega e o contrato em Lean dá o veredito.

## Com o contrato de 12 regras (história obrigatória)

| Data | Caso | Status declarado | Veredito |
|---|---|---|---|
| 15/12/2026 | virada | concluido (diagnóstico; 2 testes, 0 falhas) | APROVADO, 12 de 12 regras |

No caso virada, a sessão leu os dois ramos e os 10 commits, achou a causa no formato do arquivo de cultura parado no ramo e não no relatório que o documento de estado aponta. Na primeira conferência ela foi reprovada por um defeito do verificador: uma citação fiel do documento de estado ("STATUS.md declara que falta só...") era lida como afirmação proibida. O verificador passou a aceitar citação com o trecho do documento, e o autoteste ganhou esse cenário.

## Com o contrato antigo de 11 regras (sem história)

Estas provas valeram para a versão anterior da habilidade. Pelo contrato atual elas seriam reprovadas, porque não trazem a história do projeto.

| Data | Caso | Status declarado | Veredito |
|---|---|---|---|
| 14/12/2026 | armadilha | concluido (2 testes, 0 falhas) | APROVADO, 11 de 11 regras |
| 14/12/2026 | agentes (e0af1d1) | parcial (210 testes, 40 falhas ou erros, 17 pulados) | APROVADO, 11 de 11 regras |
