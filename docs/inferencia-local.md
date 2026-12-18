# Inferência por IA generativa

## Modos

- **Template offline:** funciona com as dependências principais, sem modelo, sem API e sem inferência.
- **GGUF local:** inferência CPU registrada no exemplo real, com Qwen2.5-1.5B-Instruct Q4_K_M e llama-cpp-python 0.3.38.
- **Ollama local:** integração alternativa ao endpoint loopback `POST /api/chat`; contrato testado com fixture HTTP. O servidor Ollama nativo não foi executado nesta validação.

## Preparar GGUF

Instale a dependência opcional. Use wheel CPU compatível ou siga instruções de compilação do projeto externo, se necessário.

```bash
python -m pip install -r requirements-local-llm.txt --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu
```

Baixe o GGUF da origem oficial:
[Qwen2.5-1.5B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF).
Coloque o arquivo `qwen2.5-1.5b-instruct-q4_k_m.gguf` em `models/`; tamanho aproximado 1,1 GB, fora do ZIP. Consulte licença e compatibilidade na origem. Reserve memória suficiente (por exemplo 4 GB livres; consumo varia).

SHA-256 do arquivo usado na validação:
```text
6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e
```

Defina `EDUAI_MODEL_PATH` caso ele esteja em outro local. Rode:

```bash
python -m eduai.validate_llm --model models/qwen2.5-1.5b-instruct-q4_k_m.gguf --output examples/llm-local.json
python -m streamlit run app.py
```

Selecione **LLM local GGUF** no formulário. A saída terá somente três sugestões; a estrutura do plano, duração, objetivos e referências são preservados. Não há substituição automática por template em caso de falha.

## Alternativa Ollama

Instale pelo [site oficial](https://ollama.com/), obtenha o modelo local `ollama pull qwen2.5:1.5b` e mantenha o servidor local ativo (`ollama serve`, se não estiver em execução). Se necessário ajuste a variável `EDUAI_OLLAMA_MODEL` para uma variante local. Escolha **Ollama local** no formulário. Não use modelos cloud, proxies ou servidores remotos com dados pedagógicos.

## Avaliação da saída real

[JSON gerado em CPU](../examples/llm-real.json) contém duração da inferência, hash do modelo, versão do runtime, referência aos objetivos do briefing e três sugestões produzidas pelo modelo. A execução confirma inferência e contrato de estrutura, não qualidade pedagógica ou veracidade automática. A resposta permanece como rascunho, sem aprovação de docente. O modelo pequeno apresentou sugestões genéricas e não explicita todas as conexões esperadas entre Filosofia e Ciência de Dados; edição humana é adequada. Não se exige reprodução textual exata de resultados generativos.

Referências técnicas:
- [llama-cpp-python](https://github.com/abetlen/llama-cpp-python)
- [Documentação da API Ollama](https://docs.ollama.com/api/chat)
- [Streamlit AppTest](https://docs.streamlit.io/develop/api-reference/app-testing)
