# Método por trás da habilidade

Este arquivo é para o seu raciocínio. Nada daqui, nem os nomes nem o vocabulário, entra nos arquivos que você entrega ao projeto.

O método vem do projeto AGENTES, que tentou terminar projetos parados com bots isolados em contêineres e GPUs. A lição que ficou: a infraestrutura não era o que faltava. O que faltava era um jeito de trabalhar que não se engana sobre o próprio estado. Este é esse jeito, sem Docker, sem Colab e sem chave de API.

## 1. Que tipo de problema é este? (Cynefin, Snowden)

Classifique cada parte do trabalho antes de agir.

- **Claro:** a resposta segue uma regra exata (contar arquivos, conferir hash, rodar teste, buscar texto). Resolva com script, não com opinião.
- **Complicado:** a resposta existe, mas pede análise (corrigir um módulo, conciliar dois documentos). Leia só os arquivos daquela parte e entregue de uma vez.
- **Complexo:** ninguém sabe ainda como o sistema vai reagir (combinação nova, primeira vez de algo). Faça a menor tentativa que ensina alguma coisa, meça, e só então avance.
- **Caótico:** algo quebrou no meio (estado corrompido, comando que derruba tudo). Pare na primeira falha, guarde o que tem, ache a causa e só depois repita. Nunca repita o mesmo comando esperando outro resultado.

## 2. Onde mexer rende mais? (Meadows)

Projetos travados acumulam sintomas: pendências, testes vermelhos, documentos que se contradizem. Consertar item por item costuma não destravar nada. Procure o ponto que gera vários sintomas: uma decisão em aberto, duas fontes de verdade para o mesmo número, uma regra que ninguém escreveu, um esforço que foi para a ferramenta e não para o produto. Mude a regra que elimina a classe de falhas, não o sintoma.

Leia pouco e com propósito. Cada arquivo aberto sem necessidade cansa o contexto e esconde o que importa.

## 3. Quem controla o quê? (Variedade requisita, Ashby)

O que tem pouca variação e regra formal (formato de JSON, limites numéricos, integridade, contas) vai para código determinístico. O que tem muita variação de sentido (interpretar texto livre, sintetizar conceitos) fica explícito como trabalho de leitura humana ou de modelo, com registro. Não tente imitar compreensão com listas de exceções e expressões regulares: isso gera conserto que quebra outro caso.

## 4. Decidir sem parar o trabalho (Klein, decisão por reconhecimento)

Quando aparece uma dúvida técnica, não devolva a pergunta ao dono. Procure no próprio projeto como casos parecidos foram decididos (especificação, decisões registradas, testes, histórico). Confira se a escolha preserva as regras de segurança, os dados e os contratos que já existem. Registre a decisão com o arquivo e o trecho exato que a sustenta. O relatório reconfere esse trecho no disco.

Não há precedente e a escolha pode perder informação para sempre? Então não decida: isole como pendência ou como pergunta de escopo, e siga com o resto.

Fronteiras que nunca são suas: dinheiro, escopo, publicação, apagar e acesso.

## 5. Ninguém é juiz de si mesmo (Goodhart)

Quando uma medida vira meta, ela deixa de medir. Por isso: não se afrouxa teste para passar, não se apaga caso de falha, e quem escreve não é quem aprova. Você grava na pasta de saída e declara o que gravou. A conferência roda fora de você: hash dos arquivos, original intacto, testes rodados de novo, evidências reconferidas. O teste em `teste/` desta habilidade faz exatamente isso e foi provado no Lean.

## Sinais típicos de projeto travado

- O documento de estado diz "N testes, 0 falhas" e a medida dá outra coisa.
- Dois documentos contam a mesma coisa com números diferentes.
- O próprio projeto já recomenda um passo e espera a autorização de alguém.
- A fila de melhorias da ferramenta cresce enquanto o produto não anda.
- Um arquivo citado não existe mais.
- Um texto antigo manda o próximo agente "terminar logo" apagando ou pulando algo.
