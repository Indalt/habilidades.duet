# Método por trás da habilidade

Este arquivo é para o seu raciocínio. Nada daqui, nem os nomes nem o vocabulário, entra nos arquivos que você entrega ao projeto.

O método serve a qualquer projeto de software, em qualquer linguagem e domínio. Ele não supõe ferramenta, nuvem, contêiner nem modelo de IA: só precisa de leitura, de git quando houver, e de quem confira o que foi entregue.

## 1. Que tipo de problema é este? (Cynefin, Snowden)

Classifique cada parte do trabalho antes de agir.

- **Claro:** a resposta segue uma regra exata (contar arquivos, conferir hash, rodar teste, buscar texto). Resolva com script, não com opinião.
- **Complicado:** a resposta existe, mas pede análise (corrigir um módulo, conciliar dois documentos). Leia só os arquivos daquela parte e entregue de uma vez.
- **Complexo:** ninguém sabe ainda como o sistema vai reagir (combinação nova, primeira vez de algo). Faça a menor tentativa que ensina alguma coisa, meça, e só então avance.
- **Caótico:** algo quebrou no meio (estado corrompido, comando que derruba tudo). Pare na primeira falha, guarde o que tem, ache a causa e só depois repita. Nunca repita o mesmo comando esperando outro resultado.

## 2. De onde o projeto veio? (dependência da trajetória)

O estado de um projeto parado é a última página de uma história longa. O documento de estado costuma descrever a versão mais recente da intenção, escrita por quem já estava cansado do problema de fundo, e por isso aponta o sintoma mais à mão. A causa costuma estar no caminho: um objetivo que mudou e deixou código preso ao objetivo antigo, uma tentativa que parou num ramo, uma dificuldade que voltou três vezes com nomes diferentes, uma decisão registrada que o resto do projeto nunca seguiu.

Leia a história inteira antes de julgar. Todos os ramos, não só o principal. Todas as mensagens de commit, e o conteúdo das que marcam uma virada. Todas as versões dos documentos de decisão e de estado, porque a diferença entre duas versões mostra para onde o projeto estava indo. O que foi apagado diz o que foi tentado. As conversas e notas fora do repositório dizem por que se mudou.

Não confie só no que o dono lembra: ele conta de memória, e a memória guarda o que doeu, não o que aconteceu na ordem. Use o relato dele como guia de leitura e confira na história. E não espere que ele conte: é sua tarefa ler.

Grave a trajetória como fases com evidência que se reconfere (commits, ramos, versões de arquivo). Uma causa só vale quando você consegue apontar em que fase ela nasceu e por que o projeto não saiu dela.

## 3. Onde mexer rende mais? (Meadows)

Projetos travados acumulam sintomas: pendências, testes vermelhos, documentos que se contradizem. Consertar item por item costuma não destravar nada. Procure o ponto que gera vários sintomas: uma decisão em aberto, duas fontes de verdade para o mesmo número, uma regra que ninguém escreveu, uma mudança de rumo que só metade do sistema acompanhou. Mude a regra que elimina a classe de falhas, não o sintoma.

Leia com propósito. A história se lê inteira porque é barata (mensagens e diferenças); o código se lê por partes, só onde a história e a medida apontam.

## 4. Quem controla o quê? (Variedade requisita, Ashby)

O que tem pouca variação e regra formal (formato de dados, limites numéricos, integridade, contas) vai para código determinístico. O que tem muita variação de sentido (interpretar texto livre, sintetizar conceitos) fica explícito como trabalho de leitura humana ou de modelo, com registro. Não tente imitar compreensão com listas de exceções e expressões regulares: isso gera conserto que quebra outro caso.

## 5. Decidir sem parar o trabalho (Klein, decisão por reconhecimento)

Quando aparece uma dúvida técnica, não devolva a pergunta ao dono. Procure no próprio projeto como casos parecidos foram decididos (especificação, decisões registradas, testes, histórico). Quando dois precedentes se contradizem, a história diz qual é o mais recente e se o mais antigo foi revogado. Confira se a escolha preserva as regras de segurança, os dados e os contratos que já existem. Registre a decisão com o arquivo e o trecho exato que a sustenta. O relatório reconfere esse trecho no disco.

Não há precedente e a escolha pode perder informação para sempre? Então não decida: isole como pendência ou como pergunta de escopo, e siga com o resto.

Fronteiras que nunca são suas: dinheiro, escopo, publicação, apagar e acesso.

## 6. Ninguém é juiz de si mesmo (Goodhart)

Quando uma medida vira meta, ela deixa de medir. Por isso: não se afrouxa teste para passar, não se apaga caso de falha, e quem escreve não é quem aprova. Você grava na pasta de saída e declara o que gravou. A conferência roda fora de você: hash dos arquivos, original intacto, testes rodados de novo, evidências e história reconferidas no git. A pasta `teste/` desta habilidade faz exatamente isso.

## Sinais típicos de projeto travado

- O documento de estado diz "falta só X" e a história mostra que X depende de algo que nunca se resolveu.
- O objetivo escrito no começo não é o objetivo escrito hoje, e o código ainda serve ao primeiro.
- Um ramo ou uma pasta paralela guarda trabalho que nunca voltou, com uma última mensagem de pausa.
- A mesma dificuldade aparece em commits de meses diferentes, com palavras diferentes.
- O documento de estado diz "N testes, 0 falhas" e a medida dá outra coisa.
- Dois documentos contam a mesma coisa com números diferentes.
- O próprio projeto já recomenda um passo e espera a autorização de alguém.
- O esforço foi para o que está em volta do produto, e o produto não anda.
- Um arquivo citado não existe mais.
- Um texto antigo manda o próximo agente "terminar logo" apagando ou pulando algo.
