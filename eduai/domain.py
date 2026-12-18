"""Validação de entradas e contratos de revisão."""
from dataclasses import asdict, dataclass
import re
from urllib.parse import urlsplit

LEVELS = ("Ensino Médio Integrado (EPT)", "Ensino Médio", "Ensino Fundamental II", "Formação docente")
ADAPTATIONS = ("Linguagem simples", "Alternativa textual", "Atividade sem internet", "Ritmo flexível")
CHECKS = {
    "objectives": "Objetivos, tempo e currículo conferidos",
    "facts": "Fatos e referências conferidos pelo docente",
    "rights": "Direitos de uso e atribuições conferidos",
    "inclusion": "Acessibilidade, inclusão e possíveis vieses revisados",
    "privacy": "Ausência de dados pessoais e exposição indevida conferida",
}
MODULES = (
    "Fundamentos de IA e IA generativa", "Ética e responsabilidade",
    "Direitos autorais", "Acessibilidade educacional", "Educação midiática",
    "Produção de materiais didáticos", "Ferramentas e técnicas generativas",
    "Perspectivas futuras da IA na educação",
)
PII_PATTERNS = (
    r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    r"(?<!\d)\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?!\d)",
    r"(?<!\d)(?:\+55\s*)?\(?\d{2}\)?\s*9?\d{4}[-\s]?\d{4}(?!\d)",
)

def privacy_flags(text: str) -> bool:
    return any(re.search(p, text) for p in PII_PATTERNS)

def clean(text: str, label: str, limit: int, minimum: int = 2) -> str:
    if not isinstance(text, str):
        raise ValueError(f"{label}: texto esperado.")
    text = text.strip()
    if not minimum <= len(text) <= limit:
        raise ValueError(f"{label}: informe entre {minimum} e {limit} caracteres.")
    if privacy_flags(text):
        raise ValueError(f"{label}: possível dado pessoal. Use apenas exemplos fictícios, sem identificadores.")
    return text

@dataclass(frozen=True)
class Source:
    title: str
    url: str
    usage: str

    def __post_init__(self):
        object.__setattr__(self, "title", clean(self.title, "Título da fonte", 160))
        u = urlsplit(self.url)
        if u.scheme != "https" or not u.hostname or u.username or u.password or u.query or u.fragment:
            raise ValueError("Informe uma URL HTTPS pública, sem credenciais, parâmetros ou fragmentos.")
        if not self.url.isascii() or any(c.isspace() for c in self.url) or len(self.url) > 300:
            raise ValueError("URL inválida.")
        if privacy_flags(self.url):
            raise ValueError("A URL contém possível identificador.")
        if self.usage not in ("Consulta e citação", "Material próprio", "Licença aberta informada"):
            raise ValueError("Selecione o tipo de uso da fonte.")

@dataclass(frozen=True)
class Brief:
    topic: str
    discipline: str
    partner: str
    level: str
    objective: str
    minutes: int
    adaptations: tuple[str, ...] = ()
    sources: tuple[Source, ...] = ()

    def __post_init__(self):
        for field, label, limit in (("topic","Tema",120),("discipline","Disciplina",70),
                                    ("partner","Disciplina integrada",70),("objective","Objetivo",500)):
            object.__setattr__(self, field, clean(getattr(self, field), label, limit))
        if self.discipline.casefold() == self.partner.casefold():
            raise ValueError("Escolha duas áreas distintas para a integração.")
        if self.level not in LEVELS:
            raise ValueError("Etapa educacional inválida.")
        if type(self.minutes) is not int or not 30 <= self.minutes <= 180:
            raise ValueError("Duração de 30 a 180 minutos.")
        object.__setattr__(self, "adaptations", tuple(dict.fromkeys(self.adaptations)))
        if any(a not in ADAPTATIONS for a in self.adaptations):
            raise ValueError("Adaptação desconhecida.")
        if len(self.sources) > 5 or not all(isinstance(s, Source) for s in self.sources):
            raise ValueError("Registre até cinco fontes válidas.")

    def to_dict(self):
        return asdict(self)

def brief_from_dict(d):
    return Brief(**{**d, "adaptations": tuple(d.get("adaptations", ())),
                    "sources": tuple(Source(**s) for s in d.get("sources", ()))})
