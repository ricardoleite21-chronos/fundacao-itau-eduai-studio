from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from eduai.store import Store
from eduai.domain import CHECKS

APP=Path(__file__).parents[1]/"app.py"

@pytest.fixture
def app(tmp_path,monkeypatch):
    path=tmp_path/"ui.sqlite"
    monkeypatch.setenv("EDUAI_DB_PATH",str(path))
    return AppTest.from_file(str(APP),default_timeout=30).run(), path

def select(a,name):
    a.sidebar.radio[0].set_value(name).run()
    assert not a.exception

def test_workflow(app):
    a,path=app
    assert not a.exception and a.title[0].value=="Visão geral"
    select(a,"Novo plano de aula")
    a.button[0].click().run()
    assert not a.exception and a.success
    db=Store(path)
    pid=db.list()[0]["id"]
    assert db.get(pid)["status"]=="draft"
    select(a,"Biblioteca e revisão")
    assert len(a.checkbox)==len(CHECKS)
    for cb in a.checkbox:
        cb.check()
    # Select the note rather than stage text areas.
    next(t for t in a.text_area if t.label.startswith("Registro de revisão")).set_value("Confirmado em cenário fictício.")
    next(b for b in a.button if b.label=="Confirmar revisão humana").click().run()
    assert not a.exception
    assert db.get(pid)["status"]=="reviewed"
    select(a,"Visão geral")
    assert a.metric[0].value=="1"
    assert a.metric[2].value=="1"

def test_lab_and_governance(app):
    a,_=app
    select(a,"Laboratório pedagógico")
    assert len(a.tabs)==4
    select(a,"Formação e governança")
    assert a.title[0].value=="Formação e governança"

def test_invalid_field_not_saved(app):
    a,path=app
    select(a,"Novo plano de aula")
    a.text_input[0].set_value("pessoa@exemplo.test")
    a.button[0].click().run()
    assert a.error and not Store(path).list()

def test_example(app):
    a,path=app
    a.button[0].click().run()
    assert not a.exception and Store(path).list()
