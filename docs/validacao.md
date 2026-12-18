# Relatório de validação — EduAI Studio v1.0.0

Data: 18/12/2026. Ambiente local Linux x86_64, Python 3.12.16. A carga horária da formação é 12 horas; a validação documenta o projeto posterior, não uma avaliação do curso.

## Resultado dos testes

| Componente | Resultado | Evidência |
|---|---|---|
| Grade curricular | 8/8 temas mapeados | [Trilha formativa](trilha-formativa.md) |
| Testes automatizados | 52 aprovados, 0 falhas | [Log pytest](evidencias/testes.txt) |
| Cobertura de código do pacote eduai | 98% (285 statements, 6 não cobertos) | Pytest-cov |
| Lint Ruff | Aprovado | Log de validação |
| Geração determinística offline | Executada | Testes, plano de exemplo |
| Inferência nativa GGUF em CPU | Executada, aproximadamente 10,95 s incluindo carregamento; fluxo via AppTest também executado | [JSON de inferência](../examples/llm-real.json) |
| Integração Ollama | Contrato HTTP validado com fixture | Teste em `tests/test_core.py`; servidor Ollama não executado |
| SQLite | Criação, edição, revisão, auditoria, consultas e exportações validadas | Testes e testes da interface |
| Interface Streamlit | Testes AppTest + navegador Chromium real | [Dashboard](assets/dashboard.png), [planejamento](assets/planejamento.png), [revisão](assets/revisao.png) |
| GitHub Actions | Workflow configurado | Executa após upload e habilitação no GitHub; não executado neste ambiente |
| Certificado | Imagem original incluída, conferida visualmente | [Certificado](evidencias/certificado-fundacao-itau.webp) |

## Fluxo de navegador

Execução real no Chromium headless: abertura da aplicação, carregamento do caso fictício, painel atualizado, navegação para planejamento, visualização do checklist, confirmação de todos os critérios e gravação do estado revisado em cenário de teste, sem erros JavaScript observados. Capturas do fluxo estão em `docs/assets/`. Essa confirmação automatizada demonstra o fluxo, não constitui aprovação pedagógica da atividade por professor.

## Critérios das verificações

- Duração distribuída com soma exata de 30 a 180 minutos.
- Validação de contexto, duas áreas distintas, URLs e limites.
- Entradas e sugestões com padrões de possíveis dados pessoais rejeitadas.
- Contrato JSON gerativo, ausência de fallback silencioso, estado rascunho.
- SQL parametrizado, exportação CSV com proteção básica contra fórmulas.
- Edição somente de rascunho, checklist completo e registro obrigatório; trilha de eventos.
- Navegação, formulário, exportação, indicadores e teste de falha de campo inválido.

## Limites

A cobertura é do pacote Python `eduai`, não inclui todo o código de interface nem prova ausência de defeitos. Testamos a interface com AppTest e Chromium real no Linux. Python 3.11 está na matriz de CI, mas não foi executado localmente nesta entrega. O adaptador Ollama foi testado por fixture e não com instalação nativa; a inferência GGUF foi realmente executada. O modelo não acompanha o ZIP. Não há dados reais de alunos, avaliação de impacto educacional, auditoria de acessibilidade ou prova de conformidade legal. O projeto não foi implantado em ambiente público.
