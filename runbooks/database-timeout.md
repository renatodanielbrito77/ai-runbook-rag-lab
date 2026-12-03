# Runbook fictício: database-timeout

## Escopo
Este runbook descreve sinais documentados para consultas que excedem o tempo esperado em um banco de dados fictício.

## Sinais observáveis
Os sinais são mensagens de tempo excedido em consultas, aumento do tempo de espera percebido pela aplicação e registros de uma operação identificada como `db_timeout`.

## Evidências esperadas
Uma ocorrência é considerada documentada quando a solicitação contém o identificador da operação, o limite de tempo configurado e o nome lógico do banco. Sem esses três campos, este runbook não sustenta uma conclusão.

## Limites do documento
O texto não determina a causa, a severidade ou a ação a executar. Similaridade textual não confirma que uma ocorrência real seja o mesmo caso.
