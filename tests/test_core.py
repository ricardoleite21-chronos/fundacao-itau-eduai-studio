import csv
import io
from dataclasses import replace
import json
from pathlib import Path
from types import SimpleNamespace
import pytest
from eduai.analytics import csv_bytes
from eduai.demo import sample_brief, sample_plan
from eduai.domain import CHECKS, Source, privacy_flags, brief_from_dict
from eduai.planning import make_plan, render_markdown, TemplateProvider
from eduai.providers import parse, message, GGUFProvider, OllamaProvider
from eduai.store import Store

@pytest.mark.parametrize("minutes",[30,31,59,60,95,179,180])
def test_exact_duration(minutes):
    p=make_plan(replace(sample_brief(),minutes=minutes))
    assert sum(s["minutes"] for s in p["stages"])==minutes
    assert min(s["minutes"] for s in p["stages"])>0
    assert p["engine"]=="template"

@pytest.mark.parametrize("field,value",[("minutes",29),("minutes",181),("minutes",True),
    ("topic",""),("discipline","Ciência de Dados"),("level","inválido"),
    ("objective","nome@exemplo.test"),("adaptations",("desconhecida",))])
def test_invalid_brief(field,value):
    with pytest.raises(ValueError):
        replace(sample_brief(),**{field:value})

@pytest.mark.parametrize("text",["professor@exemplo.test","123.456.789-00","(11) 99999-1234"])
def test_privacy(text):
    assert privacy_flags(text)

@pytest.mark.parametrize("url",["http://example.org","https://a:b@example.org","https://example.org?token=secret","https://"])
def test_bad_source(url):
    with pytest.raises(ValueError):
        Source("Fonte",url,"Consulta e citação")

def test_roundtrip():
    b=sample_brief()
    assert b==brief_from_dict(json.loads(json.dumps(b.to_dict())))
    assert b.sources[0].url not in message(b)
    assert len(sample_plan()["adaptation_actions"])==4

def test_markdown():
    text=render_markdown(sample_plan())
    assert "Rascunho" in text and "Filosofia" in text and "Fontes informadas" in text
    assert "Revisado pelo docente" in render_markdown(sample_plan(),"reviewed")

@pytest.fixture
def db(tmp_path):
    return Store(tmp_path/"test.sqlite")

def test_store_review_and_audit(db):
    pid=db.create(sample_plan())
    assert db.get(pid)["status"]=="draft"
    new=["Nova atividade com evidências."]*3
    db.revise(pid,new)
    assert db.get(pid)["plan"]["stages"][0]["task"]==new[0]
    with pytest.raises(ValueError):
        db.review(pid,{"facts":True},"Não aprovado.")
    checks=dict.fromkeys(CHECKS,True)
    db.review(pid,checks,"Revisão pedagógica fictícia concluída.")
    assert db.get(pid)["status"]=="reviewed"
    assert "Registro da revisão" in db.export(pid)
    assert [x["event"] for x in db.audit(pid)]==["created","edited","human_review"]
    with pytest.raises(ValueError):
        db.review(pid,checks,"Tentativa repetida de revisão.")
    with pytest.raises(ValueError):
        db.revise(pid,new)
    assert db.list()[0]["adaptations"]==4

def test_reject_truthy_non_boolean(db):
    pid=db.create(sample_plan())
    with pytest.raises(ValueError):
        db.review(pid,dict.fromkeys(CHECKS,1),"Registro demonstrativo.")
    assert db.get(pid)["status"]=="draft"

def test_no_pii_in_review(db):
    pid=db.create(sample_plan())
    with pytest.raises(ValueError):
        db.review(pid,dict.fromkeys(CHECKS,True),"Contato: pessoa@example.org")
    assert db.get(pid)["status"]=="draft"

def test_missing_id(db):
    with pytest.raises(KeyError):
        db.get("inexistente")

def test_parameterized_store(db):
    pid=db.create(make_plan(replace(sample_brief(),topic="'; DROP TABLE plans;--")))
    assert db.get(pid)["plan"]["brief"]["topic"]=="'; DROP TABLE plans;--"

def test_csv_formula_escape(db):
    db.create(make_plan(replace(sample_brief(),topic="=2+2")))
    row=next(csv.DictReader(io.StringIO(csv_bytes(db.list()).decode("utf-8-sig"))))
    assert row["topic"]=="'=2+2"

VALID={"opening":"Comece com exemplo fictício.","practice":"Compare argumentos e evidências.","reflection":"Discuta escolhas e limites."}

@pytest.mark.parametrize("raw",["not json","[]",'{"opening":"teste"}',json.dumps({**VALID,"extra":"x"}),
                              json.dumps({**VALID,"opening":"x@y.org"}),json.dumps({**VALID,"opening":22})])
def test_parse_rejects(raw):
    with pytest.raises(ValueError):
        parse(raw)

def test_provider_error_no_fallback():
    class Fail:
        def suggest(self, brief):
            raise RuntimeError("falha intencional")
    with pytest.raises(RuntimeError):
        make_plan(sample_brief(),Fail())

def test_gguf_missing():
    with pytest.raises(FileNotFoundError):
        GGUFProvider("missing.gguf")

def test_gguf_interface(monkeypatch, tmp_path):
    import sys
    class MockLLM:
        def __init__(self,**kwargs):
            assert kwargs["n_gpu_layers"]==0
        def create_chat_completion(self,**kwargs):
            assert kwargs["response_format"]["schema"]["required"]==list(VALID)
            return {"choices":[{"message":{"content":json.dumps(VALID)}}]}
    monkeypatch.setitem(sys.modules,"llama_cpp",SimpleNamespace(Llama=MockLLM))
    file=tmp_path/"test.gguf"
    file.touch()
    result=make_plan(sample_brief(),GGUFProvider(file))
    assert result["engine"]=="gguf-local" and result["stages"][0]["task"]==VALID["opening"]

def test_ollama_contract(monkeypatch):
    import eduai.providers as providers
    class Reply:
        def __enter__(self):
            return self
        def __exit__(self,*_):
            pass
        def read(self,n):
            return json.dumps({"message":{"content":json.dumps(VALID)}}).encode()
    class Opener:
        def open(self,req,timeout):
            assert req.full_url=="http://127.0.0.1:11434/api/chat"
            data=json.loads(req.data)
            assert data["stream"] is False and data["format"]["required"]==list(VALID)
            assert timeout==120
            return Reply()
    monkeypatch.setattr(providers,"build_opener",lambda *_:Opener())
    p=make_plan(sample_brief(),OllamaProvider())
    assert p["engine"]=="ollama-local" and p["stages"][1]["task"]==VALID["practice"]

def test_ollama_bad_model():
    with pytest.raises(ValueError):
        OllamaProvider("invalid model!")

def test_real_evidence():
    data=json.loads((Path(__file__).parents[1]/"examples"/"llm-real.json").read_text(encoding="utf-8"))
    assert data["status"]=="draft"
    assert data["plan"]["engine"]=="gguf-local"
    assert len(data["model_sha256"])==64
    assert sum(s["minutes"] for s in data["plan"]["stages"])==60

def test_default_provider_equivalence():
    b=sample_brief()
    assert make_plan(b)==make_plan(b,TemplateProvider())

def test_cli_validation_contract(monkeypatch,tmp_path):
    from eduai import validate_llm
    import sys
    class MockProvider:
        name="gguf-local"
        model="sample.gguf"
        def __init__(self,path):
            self.path=path
        def suggest(self,brief):
            return parse(json.dumps(VALID))
    monkeypatch.setattr(validate_llm,"GGUFProvider",MockProvider)
    monkeypatch.setitem(sys.modules,"llama_cpp",SimpleNamespace(__version__="fixture"))
    path=tmp_path/"input.gguf"
    path.write_bytes(b"test fixture, not a model")
    output=tmp_path/"result.json"
    monkeypatch.setattr(sys,"argv",["validate_llm","--model",str(path),"--output",str(output)])
    validate_llm.main()
    result=json.loads(output.read_text())
    assert result["runtime_version"]=="fixture"
    assert result["status"]=="draft" and result["plan"]["engine"]=="gguf-local"

@pytest.mark.parametrize("raw",[None,"x"*10001])
def test_parse_invalid_type_size(raw):
    with pytest.raises(ValueError):
        parse(raw)

def test_invalid_source_type():
    with pytest.raises(ValueError):
        replace(sample_brief(),sources=("fake",))

def test_no_edit_wrong_count(db):
    pid=db.create(sample_plan())
    with pytest.raises(ValueError):
        db.revise(pid,["one"])
