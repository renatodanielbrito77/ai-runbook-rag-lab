# RAG local de runbooks

MVP em Python para recuperar trechos de cinco runbooks fictícios em português e gerar respostas fundamentadas apenas no contexto recuperado.

## Arquitetura

1. `runbooks/*.md` é dividido por seção (`##`) e em blocos de aproximadamente 350 tokens, com 50 tokens de sobreposição.
2. Cada bloco preserva `source_file`, `section`, `chunk_id` e `text`.
3. O Ollama gera embeddings de documentos com `search_document: ` e da pergunta com `search_query: `.
4. O Qdrant armazena os vetores e devolve no máximo três resultados por similaridade cosseno.
5. Resultados abaixo de `MIN_RELEVANCE` (padrão `0.35`) causam abstenção antes de chamar o LLM.
6. `inspect` mostra o contexto efetivamente recuperado; `ask` envia apenas esse contexto ao modelo e imprime as fontes.

Os prefixos, o limite de 512 tokens e a opção de embeddings de 256 dimensões foram conferidos na documentação atual do [Ollama para nomic-embed-text-v2-moe](https://ollama.com/library/nomic-embed-text-v2-moe) e no [model card oficial da Nomic no Hugging Face](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe).

## Pré-requisitos autorizados

- Python 3.11+;
- Docker com Compose;
- Ollama instalado localmente.

Nenhum SDK Python adicional é necessário: a aplicação usa apenas a biblioteca padrão para chamar as APIs locais.

```bash
ollama pull nomic-embed-text-v2-moe
ollama pull qwen3:1.7b
docker compose up -d qdrant
```

O Compose liga o Qdrant deste projeto somente em `127.0.0.1:16333`, sem exposição na rede. A porta foi escolhida para não disputar a porta `6333` de outro laboratório local. O exemplo usa `127.0.0.1:11434` para selecionar explicitamente o Ollama do host, evitando a porta IPv6 do container de outro laboratório. O Dockerfile e as imagens do Compose usam digests verificados; os nomes dos modelos permanecem configuráveis.

## Uso

```bash
python -m app ingest
python -m app inspect "quais campos descrevem o pool de conexões?"
python -m app ask "quais campos descrevem o pool de conexões?"
```

### Integração reproduzível com Docker Compose

O perfil `integration` inicia uma instância própria de Ollama, baixa os dois modelos no volume `ollama_models` e executa a ingestão dentro do container da aplicação. Ele não usa o Ollama ou o Qdrant de outros laboratórios:

```bash
docker compose --profile integration up --build --abort-on-container-exit app
docker compose --profile integration run --rm app python -m app inspect "quais campos descrevem o pool de conexões?"
docker compose --profile integration run --rm app python -m app ask "quais percentis são citados no runbook de alta latência?"
docker compose --profile integration down
```

O Qdrant do perfil padrão permanece publicado somente em `127.0.0.1:16333`. No perfil de integração, a comunicação da aplicação com Qdrant e Ollama ocorre pela rede interna da Compose; a porta externa do Ollama, quando usada, é `127.0.0.1:11435`.

Para alterar modelos, limiar ou URLs, copie `.env.example` para `.env` e carregue as variáveis no shell; o MVP não carrega `.env` automaticamente:

```bash
cp .env.example .env
set -a; source .env; set +a
```

## Exemplos documentados

Respondíveis:

- “Quais campos devem aparecer em uma evidência de `database-timeout`?”
- “Quais percentis são citados no runbook de alta latência?”
- “Que dados descrevem a ocupação do pool de conexões?”
- “Quais distinções de erro aparecem no runbook de pagamentos?”
- “Qual unidade é usada para perda de pacotes?”

Sem resposta sustentada:

- “Qual é a causa real deste incidente?”
- “Qual a severidade atual?”
- “Qual comando devo executar para corrigir?”
- “Qual agente deve ser acionado?”
- “O procedimento se aplica automaticamente ao meu ambiente?”

## Limites e validação

Os textos são fictícios e não consultam incidentes históricos, métricas, logs ou APIs externas. Similaridade é somente um critério de recuperação; não prova mesma causa nem aplicabilidade ao estado real. O LLM é chamado apenas quando existe ao menos um resultado acima do limiar. A validação unitária pode ser executada sem Docker/Ollama:

```bash
/usr/local/bin/python3 -m unittest discover -s tests -v
```

Esta primeira entrega não cria interface web, endpoint HTTP, agente, execução de ferramentas, remediação ou diagnóstico.

## Backlog

Itens ainda não implementados ou que exigem uma decisão explícita:

- **CONCLUÍDO — P0 — integração reprodutível:** perfil Docker Compose opcional com Ollama isolado, volume persistente de modelos, pull explícito dos modelos, imagens pinadas por digest e aplicação apontada para Qdrant/Ollama internos. Validação concluída com build, download dos modelos, ingestão de 20 trechos, inspeção de contexto, consulta com LLM e abstenção.
- **P0 — contrato de configuração:** validar modelos, URLs, dimensão vetorial e limiar no início da CLI, com mensagens de erro orientativas.
- **P1 — qualidade de recuperação:** criar um conjunto de avaliação com perguntas respondíveis e não respondíveis, medir precisão dos três resultados e calibrar `MIN_RELEVANCE` com evidência.
- **P1 — testes de integração:** automatizar testes contra Qdrant/Ollama locais, mantendo a suíte unitária sem serviços.
- **P1 — operação:** adicionar comando explícito para reindexação controlada e documentar a política de atualização da coleção.
- **P2 — segurança e manutenção:** fixar versões de imagem/modelo, revisar permissões do volume e avaliar autenticação caso o Qdrant deixe de ser exclusivamente local.
