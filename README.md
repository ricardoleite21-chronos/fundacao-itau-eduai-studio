# EduAI Studio — IA para Educadores

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.68-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![SQLite](https://img.shields.io/badge/SQLite-local-003B57?logo=sqlite&logoColor=white)](https://sqlite.org/)
[![Plotly](https://img.shields.io/badge/Plotly-analytics-3F4F75?logo=plotly&logoColor=white)](https://plotly.com/python/)
[![GenAI](https://img.shields.io/badge/GenAI-Qwen2.5%20%7C%20GGUF-7256BC)](docs/inferencia-local.md)
[![Testes locais](https://img.shields.io/badge/Testes%20locais-52%20aprovados-238636)](docs/validacao.md)
[![Formação](https://img.shields.io/badge/Funda%C3%A7%C3%A3o%20Ita%C3%BA-12h-EC7000)](docs/trilha-formativa.md)
[![Licença](https://img.shields.io/badge/Licen%C3%A7a-MIT-238636)](LICENSE)

**Planejamento pedagógico interdisciplinar, educação midiática, acessibilidade e inteligência artificial responsável.**

Projeto autoral de portfólio que aplica os conhecimentos do curso **Inteligência Artificial para Educadores**, da Escola Fundação Itaú, à elaboração e revisão de práticas pedagógicas. Integra a formação multidisciplinar de Ricardo Oliveira Junqueira Leite em Filosofia, Educação, Ciência de Dados, IA e Educação Profissional e Tecnológica (EPT).

> Projeto independente e desenvolvido posteriormente à formação. Não é uma aplicação oficial da Fundação Itaú, nem foi homologado pela instituição.

## Formação e certificado

| Informação | Detalhe |
|---|---|
| Instituição | Escola Fundação Itaú |
| Curso | Inteligência Artificial para Educadores |
| Parceiro do curso | Instituto de Tecnologia e Sociedade (ITS) |
| Carga horária | 12 horas |
| Conclusão e emissão | 19 de agosto de 2025 |
| Validade | Sem prazo de validade, conforme informação do titular; o certificado não indica expiração |
| Autor | Ricardo Oliveira Junqueira Leite |

[**Visualizar certificado de conclusão**](docs/evidencias/certificado-fundacao-itau.webp) · [Oferta oficial](https://www.fundacaoitau.org.br/noticias/noticias/escola-fundacao-itau-lanca-curso-de-inteligencia-artificial-para-educadores) · [Grade curricular pública](https://conviva.convivaeducacao.org.br/cursos_ead/61)

![Certificado de conclusão — Escola Fundação Itaú](docs/evidencias/certificado-fundacao-itau.webp)

## O que o projeto entrega

- **Planejador interdisciplinar** com duração exata, objetivos, etapas e evidências de aprendizagem.
- **Motor determinístico offline** (não é inferência IA) e opção de geração por modelo local GGUF ou Ollama.
- **Educação midiática** com investigação de afirmações, fontes independentes e análise crítica da informação.
- **Acessibilidade** com sugestões textuais, atividade sem internet, linguagem simples e ritmo flexível.
- **Governança docente**: rascunho, edição, checklist de revisão, persistência e histórico de eventos.
- **Indicadores locais** de planos, situação de revisão, carga planejada e adaptações; exportação CSV e Markdown.
- **Laboratório pedagógico** e estudo de caso fictício em EPT (Filosofia + Ciência de Dados).

O instrumento não avalia estudantes automaticamente, não publica materiais, não acessa fontes externas para verificar fatos e não substitui o julgamento docente.

## Aderência à formação

| Tema curricular (síntese) | Evidência no projeto |
|---|---|
| 1. Fundamentos de IA e IA generativa | Briefing estruturado; comparação entre template e LLM |
| 2. Ética e responsabilidade | Revisão humana, triagem de identificadores e auditoria |
| 3. Direitos autorais | Registro de fontes e condições declaradas de uso |
| 4. Acessibilidade | Estratégias de inclusão e adaptação |
| 5. Educação midiática | Atividade de verificação crítica |
| 6. Produção de conteúdo | Planos de aula editáveis e exportáveis |
| 7. Técnicas generativas de ensino | Inferência local GGUF validada; adaptador Ollama |
| 8. Futuro da educação | Debate sobre autonomia, equidade e decisões humanas |

A distribuição de horas por unidade não está disponível na fonte pública. Consulte [trilha formativa](docs/trilha-formativa.md) para os objetivos e entregáveis.

## Arquitetura

```mermaid
flowchart TD
    A[Professor ou coordenador] --> B[Interface Streamlit]
    B --> C[Briefing validado]
    C --> D[Template offline]
    C --> E[GGUF local / Ollama local]
    D --> F[Plano estruturado]
    E --> F
    F --> G[(SQLite: rascunho e auditoria)]
    G --> H[Edição e revisão humana]
    H --> I[Plano revisado]
    G --> J[Indicadores Plotly]
    I --> K[Exportação Markdown]
    J --> L[Exportação CSV]
```

## Como executar

Requer Python 3.11 ou 3.12. A interface roda localmente, sem cadastro ou chave de API.

```bash
git clone https://github.com/ricardoleite21-chronos/fundacao-itau-eduai-studio.git
cd fundacao-itau-eduai-studio
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell (em vez do comando anterior):
# .venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Acesse `http://127.0.0.1:8501`. Em **Visão geral**, carregue um exemplo fictício ou crie um plano em **Novo plano de aula**. Em **Biblioteca e revisão**, edite as três etapas, preencha o checklist e confirme a revisão. Exporte o Markdown e acompanhe os indicadores.

### IA generativa local (opcional)

O modo padrão não exige download de modelos. A inferência real foi testada com **Qwen2.5-1.5B-Instruct GGUF Q4_K_M**, executado em CPU com llama-cpp-python. O modelo de cerca de 1,1 GB **não é incluído no ZIP**. O modo Ollama é uma alternativa local cujo contrato foi testado com fixture HTTP (não execução nativa do Ollama).

Consulte [instalação e inferência local](docs/inferencia-local.md) e a [resposta gerada de verdade](examples/llm-real.json), que permanece em rascunho. Não há fallback silencioso se o LLM falhar.

## Interface validada

As capturas são da execução local com dados fictícios (não representam alunos nem resultados reais).

![Visão geral do aplicativo](docs/assets/dashboard.png)

| Planejamento interdisciplinar | Revisão pedagógica |
|---|---|
| [Abrir captura da tela de planejamento](docs/assets/planejamento.png) | [Abrir captura da revisão](docs/assets/revisao.png) |

[Ver plano marcado como revisado em cenário de teste](docs/assets/revisado.png).

## Exemplos e validação

- [Plano determinístico de EPT](examples/plano-ept.md)
- [Saída GGUF real em JSON](examples/llm-real.json)
- [Evidências de teste e critérios](docs/validacao.md)
- [Governança e privacidade](docs/governanca.md)

```bash
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m pytest --cov=eduai --cov-report=term-missing
```

O workflow de CI está configurado para GitHub Actions em Python 3.11 e 3.12; será executado após publicação. Resultados locais registrados em [validacao.md](docs/validacao.md).

## Estrutura

```text
fundacao-itau-eduai-studio/
├── app.py                     # Interface e indicadores
├── eduai/                     # Domínio, geração, persistência, exportação
├── tests/                     # Testes do núcleo e da interface
├── examples/                  # Plano e inferência real
├── docs/                      # Formação, governança, qualidade e certificado
├── data/                      # SQLite criado na primeira execução
├── models/                    # Instruções de modelo (pesos não incluídos)
├── .github/workflows/ci.yml    # CI
├── .streamlit/config.toml      # Tema e acesso local
└── requirements*.txt          # Dependências
```

## Autor e licença

**Ricardo Oliveira Junqueira Leite** — [GitHub](https://github.com/ricardoleite21-chronos) · [LinkedIn](https://www.linkedin.com/in/ricardo-oliveira-junqueira-leite/)

Código autoral sob [licença MIT](LICENSE). Certificado, marcas institucionais e modelos externos não estão cobertos pela licença do código.
