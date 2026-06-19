# Projeto 06 - Agentes Inteligentes (Pesquisa + Sumarização)

Este projeto implementa uma aplicação simples com agentes inteligentes para pesquisar e resumir textos sobre tópicos da Wikipédia. O objetivo é demonstrar a colaboração entre agentes, uso de uma ferramenta marcada com `@tool` (busca na Wikipédia) e a opção de sumarização com um LLM local (Ollama) ou um método heurístico.

## Estrutura do Projeto

- **tp06_agents.py**: Script principal contendo os agentes, a ferramenta `wiki_search` (decorada com `@tool`) e a lógica de execução via linha de comando.
- **README.md**: Este arquivo.
- **resumo_<Tópico>.txt**: Arquivos gerados quando executado com a opção `--save` (texto bruto + resumo).

## Funcionalidades

### Agentes
- **ResearchAgent**: consulta a Wikipédia (ferramenta `wiki_search`) e retorna o texto introdutório da página.
- **SummarizerAgent**: gera um resumo do texto obtido. Pode operar em dois modos:
  - `heuristic`: extrai as primeiras sentenças do texto (método simples, totalmente local).
  - `llm`: envia prompt ao Ollama local (`http://localhost:11434/api/generate`) e faz uma limpeza básica na resposta.
- **Coordinator**: orquestra a execução entre ResearchAgent e SummarizerAgent e salva resultados se solicitado.

### Ferramenta
- **wiki_search (decorada com `@tool`)**: consulta a API da Wikipédia e retorna o texto introdutório. Define `User-Agent` para evitar bloqueios (HTTP 403).

## Parâmetros padrão do script

- Idioma da Wikipédia: `pt` (padrão)
- Método de sumarização: `heuristic` (padrão)
- Exemplos de execução no trabalho: usar `--method llm` para demonstrar integração com Ollama quando disponível

## Como Executar

1. Criar e ativar ambiente virtual (recomendado):

```bash
python -m venv venv
# Windows (PowerShell)
.\venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install requests
```

> Observação: o uso de `venv` é recomendado como boa prática, mas não é obrigatório — se `requests` já está instalado no seu Python global, o script pode ser executado diretamente.

2. Executar o script:

- Modo LLM (usa Ollama local):

```bash
python tp06_agents.py --topic "Buraco Negro" "Sistema Solar" --lang pt --method llm --save
```

- Modo heurístico (não usa Ollama):

```bash
python tp06_agents.py --topic "Buraco Negro" --lang pt --method heuristic --save
```

Parâmetros:
- `--topic` (obrigatório): um ou mais tópicos (entre aspas se multi-palavra).
- `--lang`: idioma da Wikipedia (ex.: `pt`, `en`).
- `--method`: `heuristic` ou `llm`.
- `--save`: salva saída em arquivos `resumo_<Tópico>.txt`.

## Saída Esperada

Ao executar com `--save`, serão gerados arquivos `resumo_<Tópico>.txt` contendo:
- `*** Tópico: <Tópico>`
- `=== Texto (parcial) ===` (texto bruto obtido da Wikipédia)
- `=== Resumo ===` (resumo gerado pelo agente)

No terminal, o script também imprime os resumos e mensagens de progresso dos agentes.


**Notas adicionais (com base no código):**
- O trecho obtido da Wikipédia é truncado a 2000 caracteres por padrão (`max_chars=2000` no `wiki_search`).
- Em caso de falha na consulta à Wikipédia, `wiki_search` pode devolver uma string do tipo `[ERRO WIKI: <mensagem>]`; isso pode aparecer nos arquivos `resumo_*.txt`.
- O `SummarizerAgent` usa por padrão o modelo `smollm2:135m` e passa opções para o Ollama (`temperature`, `top_p`, `num_predict`, `seed=42`).
- O parser de sentenças (`_split_into_sentences`) é simples (divide por `. ! ?`) e pode falhar com abreviações ou siglas — é uma limitação da versão.

## Conclusão

Este trabalho apresenta uma implementação funcional e didática de agentes inteligentes que colaboram para pesquisar e resumir conteúdos da Wikipédia. Os pontos principais são:

- Implementação clara e reproduzível de dois agentes com responsabilidades distintas: ResearchAgent (consulta) e SummarizerAgent (sintetiza).
- Uso explícito de uma ferramenta marcada com @tool (wiki_search) para demonstração do padrão “agente + ferramenta”.
- Integração opcional com um LLM local (Ollama) para sumarização, com fallback para um método heurístico simples quando o LLM não está disponível ou falha — isso garante que o sistema produza resultados de forma robusta.
- Limitações identificadas: qualidade do resumo depende do modelo local e do prompt; respostas do LLM podem conter artefatos (repetições, ecos de instrução, fragmentos truncados).

## Autores

- Lucas de Oliveira Pereira  
- Renan Augusto Da Silva

## Link para o vídeo de apresentação

- https://youtu.be/ntbVNxAcHzk