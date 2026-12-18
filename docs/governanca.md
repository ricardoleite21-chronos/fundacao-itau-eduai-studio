# Governança pedagógica, segurança e privacidade

## Uso pretendido

Planejamento local de aulas por adultos (docentes e coordenadores). Não é um tutor infantil, diário escolar, ferramenta de classificação, auditoria institucional ou plataforma de publicação. Nenhum módulo solicita identificadores de estudantes.

## Controles e limites

| Risco | Controle implementado | Limite residual |
|---|---|---|
| Dados pessoais nos prompts | Detecção básica de padrões de e-mail, CPF e telefone nos campos textuais, resultados e notas; operação local | Não detecta nomes, todos os identificadores ou dados contextuais; usuário deve excluir dados reais |
| Alucinação e viés | Instruções restritivas, saída JSON estruturada, checklist e edição | Modelo pode errar/inventar; não há verificador de factualidade |
| Direitos de uso | Campos de autoria/fonte/uso, revisão docente | Não consulta termos/licenças nem comprova autorização |
| Inacessibilidade | Estratégias de inclusão, interface textual | Não constitui auditoria WCAG, laudo ou adaptação individual validada |
| Uso sem revisão | Status rascunho por padrão; revisão exige cinco declarações e registro | Rascunhos podem ser exportados com aviso; aprovação não certifica qualidade nem identidade do docente |
| Injeção SQL e fórmulas CSV | SQL parametrizado; neutralização de prefixos de fórmulas no CSV | Não é teste de invasão nem garantia de proteção integral |
| Envio externo indevido | GGUF local, Ollama no loopback sem proxy/redirecionamento; Streamlit em loopback, telemetria desativada | Se o host Ollama estiver configurado para nuvem, não se pode assegurar processamento local; use apenas modelo local. Não exponha a aplicação em rede. |
| Prompt injection | Briefing tratado como dados; contrato de três sugestões; contexto e objetivos fixos | Instruções adversariais ainda podem influenciar conteúdo, exigindo revisão |
| Persistência | SQLite local e trilha de criação, edição e revisão; revisão impede edição posterior | Sem autenticação, criptografia em repouso ou trilha imutável; quem controla o arquivo pode alterá-lo |

Para descartar a base, encerre a aplicação e remova somente o arquivo SQLite correspondente ao ambiente (por padrão `data/studio.sqlite`), preservando cópias caso necessárias. Nunca publique a base real ou os prompts contendo dados de estudantes. A aplicação deve permanecer local; não foi projetada para serviço multiusuário público.

## Política de revisão

Antes de marcar um plano como revisado: confira objetivo, duração e currículo; verifique fatos e referências; confira direitos autorais; avalie inclusão e vieses; confirme a ausência de dados pessoais. A revisão é uma declaração registrada, não uma certificação independente, e não substitui a responsabilidade profissional. Ao corrigir um plano já revisado, gere outro rascunho.
