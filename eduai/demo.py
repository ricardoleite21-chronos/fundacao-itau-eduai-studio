"""Exemplo fictício, sem informações de estudantes reais."""
from .domain import Brief, Source, ADAPTATIONS, LEVELS
from .planning import make_plan

def sample_brief():
    return Brief(
        topic="IA generativa, dados e pensamento crítico",
        discipline="Filosofia", partner="Ciência de Dados", level=LEVELS[0],
        objective="Distinguir argumento, evidência e opinião em uma resposta gerada por IA; justificar limites e decisões humanas.",
        minutes=60, adaptations=ADAPTATIONS,
        sources=(Source("Escola Fundação Itaú — apresentação do curso",
                 "https://www.fundacaoitau.org.br/noticias/noticias/escola-fundacao-itau-lanca-curso-de-inteligencia-artificial-para-educadores",
                 "Consulta e citação"),))

def sample_plan():
    return make_plan(sample_brief())
