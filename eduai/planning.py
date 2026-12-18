"""Plano estruturado: estrutura e tempo determinísticos; sugestões opcionais por LLM."""
from dataclasses import dataclass
from .domain import Brief, privacy_flags, clean

SUGGESTION_KEYS = ("opening", "practice", "reflection")
PROMPT_VERSION = "eduai-plan-v1"

@dataclass(frozen=True)
class Suggestions:
    opening: str
    practice: str
    reflection: str

    def __post_init__(self):
        for key in SUGGESTION_KEYS:
            object.__setattr__(self, key, clean(getattr(self, key), key, 650, 10))

class TemplateProvider:
    name = "template"
    model = "deterministico-v1"

    def suggest(self, brief):
        return Suggestions(
            f"Apresente uma situação fictícia sobre {brief.topic}. Peça hipóteses e registre o que a turma já sabe.",
            f"Em pequenos grupos, relacione {brief.discipline} e {brief.partner} ao objetivo proposto. Compare duas explicações, indique evidências e proponha uma solução justificada.",
            "Cada grupo socializa uma descoberta, uma dúvida e um limite da proposta. Docente oferece devolutiva e retoma o objetivo.",
        )

ADAPTATION_ACTIONS = {
    "Linguagem simples": "Use instruções curtas, um exemplo por etapa e explique termos técnicos.",
    "Alternativa textual": "Ofereça descrição das imagens e gráficos, leitura em texto e instruções que não dependam de cor.",
    "Atividade sem internet": "Disponibilize a ficha impressa antes da aula; não exija conta ou celular.",
    "Ritmo flexível": "Permita tempo adicional, resposta oral ou escrita e pausas conforme necessidade.",
}

def make_plan(brief: Brief, provider=None):
    provider = provider or TemplateProvider()
    s = provider.suggest(brief)
    # Provider cannot change time, attribution, review rules or the original goal.
    opening = brief.minutes // 5
    practice = brief.minutes // 2
    closing = brief.minutes - opening - practice
    plan = {
        "version": PROMPT_VERSION,
        "brief": brief.to_dict(),
        "engine": provider.name,
        "model": provider.model,
        "stages": [
            {"name":"Abertura e diagnóstico", "minutes": opening, "task":s.opening},
            {"name":"Investigação interdisciplinar", "minutes":practice, "task":s.practice},
            {"name":"Síntese e avaliação formativa", "minutes":closing, "task":s.reflection},
        ],
        "assessment": [
            {"criterion":"Compreensão conceitual", "evidence":"Explica o tema em suas palavras, com exemplo."},
            {"criterion":"Integração das áreas", "evidence":"Relaciona as duas disciplinas e justifica a conexão."},
            {"criterion":"Pensamento crítico", "evidence":"Distingue afirmação, evidência e dúvida; revê conclusão após feedback."},
        ],
        "adaptation_actions": [ADAPTATION_ACTIONS[a] for a in brief.adaptations],
        "media_lab": {
            "scenario": "Um texto gerado por IA afirma, sem indicar fonte, que uma nova tecnologia resolve todos os problemas de aprendizagem.",
            "steps": ["Identifique a afirmação verificável e separe opinião de evidência.",
                      "Procure duas fontes independentes, registrando autoria e data.",
                      "Compare evidências, identifique lacunas e reescreva a conclusão com incertezas.",
                      "Declare se IA foi utilizada e o que foi modificado pelo grupo."],
        },
        "future_question":"Quais decisões devem permanecer sob responsabilidade humana mesmo quando a IA apoia o ensino?",
        "review_note":"Rascunho. Revisar pedagogia, fatos, vieses, acessibilidade, privacidade e direitos de uso; não atribuir nota automática.",
    }
    # JSON serialization is the persistence contract; outputs may not contain potential identifiers.
    if privacy_flags(" ".join(stage["task"] for stage in plan["stages"])):
        raise ValueError("Sugestão com possível dado pessoal; não será armazenada.")
    return plan

def render_markdown(plan, status="draft"):
    b = plan["brief"]
    lines = [f"# Plano de aula — {b['topic']}", "",
             f"**Situação:** {'Revisado pelo docente' if status == 'reviewed' else 'Rascunho — requer revisão'}",
             f"**Etapa:** {b['level']} | **Áreas:** {b['discipline']} + {b['partner']} | **Duração:** {b['minutes']} min",
             f"**Motor:** {plan['engine']} ({plan['model']})", "",
             "## Objetivo", b["objective"], "", "## Sequência"]
    for stage in plan["stages"]:
        lines += [f"- **{stage['name']} ({stage['minutes']} min):** {stage['task']}"]
    lines += ["", "## Avaliação formativa"]
    for row in plan["assessment"]:
        lines += [f"- **{row['criterion']}:** {row['evidence']}"]
    lines += ["", "## Acessibilidade"]
    lines += [f"- {a}" for a in plan["adaptation_actions"]] or ["- Nenhuma adaptação selecionada; revisar necessidades da turma."]
    lines += ["", "## Educação midiática", plan["media_lab"]["scenario"]]
    lines += [f"- {s}" for s in plan["media_lab"]["steps"]]
    lines += ["", "## Reflexão sobre IA e educação", plan["future_question"], "", "## Fontes informadas"]
    lines += [f"- {s['title']} — {s['url']} ({s['usage']}; verificar autorização e contexto)" for s in b["sources"]] or ["- Nenhuma fonte informada; inserir antes de usar afirmações factuais."]
    lines += ["", "## Governança", plan["review_note"], ""]
    return "\n".join(lines)
