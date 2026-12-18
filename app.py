"""Aplicação local EduAI Studio."""
from pathlib import Path
import os
import pandas as pd
import plotly.express as px
import streamlit as st
from eduai.analytics import csv_bytes
from eduai.demo import sample_brief, sample_plan
from eduai.domain import ADAPTATIONS, CHECKS, LEVELS, MODULES, Brief, Source
from eduai.planning import make_plan, render_markdown, TemplateProvider
from eduai.providers import GGUFProvider, OllamaProvider, message
from eduai.store import Store

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="EduAI Studio", page_icon="📘", layout="wide")
st.markdown("""<style>
.block-container{max-width:1200px;padding-top:2.1rem;padding-bottom:3rem}
[data-testid="stSidebar"]{border-right:1px solid #e2dcd2}
[data-testid="stMetric"]{background:#fff;border:1px solid #e6dfd6;border-radius:12px;padding:16px}
[data-testid="stMetricLabel"]{color:#516574}
[data-testid="stHeadingWithActionElements"] h1{font-weight:750;letter-spacing:-.04em}
div[data-testid="stVerticalBlockBorderWrapper"]{border-color:#e3ddd3;border-radius:12px}
</style>""", unsafe_allow_html=True)
store = Store(os.environ.get("EDUAI_DB_PATH", str(ROOT / "data" / "studio.sqlite")))

@st.cache_resource
def local_model(path):
    return GGUFProvider(path)

def title(heading, description):
    st.title(heading)
    st.caption(description)

def show_plan(plan):
    b = plan["brief"]
    st.subheader(b["topic"])
    st.caption(f"{b['level']} • {b['discipline']} + {b['partner']} • {b['minutes']} min")
    st.write(b["objective"])
    st.markdown("#### Sequência didática")
    for stage in plan["stages"]:
        with st.container(border=True):
            left,right = st.columns([3,1])
            left.markdown(f"**{stage['name']}**")
            right.caption(f"{stage['minutes']} min")
            st.write(stage["task"])
    with st.expander("Avaliação formativa", expanded=True):
        for item in plan["assessment"]:
            st.write(f"**{item['criterion']}** — {item['evidence']}")
    with st.expander("Adaptações, educação midiática e reflexão"):
        for item in plan["adaptation_actions"]:
            st.write("• "+item)
        st.write(plan["media_lab"]["scenario"])
        for item in plan["media_lab"]["steps"]:
            st.write("• "+item)
        st.write(plan["future_question"])
    with st.expander("Fontes e rastreabilidade"):
        st.caption(f"Motor: {plan['engine']} / {plan['model']} · {plan['version']}")
        for source in b["sources"]:
            st.write(f"{source['title']} — {source['usage']}")
            st.write(source["url"])
        if not b["sources"]:
            st.caption("Nenhuma fonte informada. Verifique eventuais afirmações factuais.")
        st.warning("As fontes registradas pelo docente não são verificadas automaticamente.")

def dashboard():
    title("Visão geral", "Acompanhe os planos registrados no armazenamento local.")
    rows = store.list()
    reviewed = sum(r["status"] == "reviewed" for r in rows)
    a,b,c,d = st.columns(4)
    a.metric("Planos", len(rows))
    b.metric("Rascunhos", len(rows)-reviewed)
    c.metric("Revisados", reviewed)
    d.metric("Minutos planejados", sum(r["minutes"] for r in rows))
    if not rows:
        st.info("Registro vazio. Crie um plano ou carregue o exemplo fictício.")
        if st.button("Carregar exemplo didático", type="primary"):
            pid = store.create(sample_plan())
            st.session_state["last_plan"] = pid
            st.rerun()
        st.markdown("### Estudo de caso disponível")
        with st.container(border=True):
            st.subheader("IA generativa, dados e pensamento crítico")
            st.write("Filosofia + Ciência de Dados · Ensino Médio Integrado · 60 minutos")
            st.write("Os alunos comparam argumentos, evidências e opiniões em um texto gerado por IA.")
        return
    df = pd.DataFrame(rows)
    status = df.assign(situacao=df.status.map({"draft":"Rascunho","reviewed":"Revisado"})).groupby("situacao").size().reset_index(name="Quantidade")
    level = df.groupby("level",as_index=False).agg(Minutos=("minutes","sum"))
    left,right = st.columns(2)
    with left:
        st.markdown("#### Revisão pedagógica")
        fig = px.bar(status,x="situacao",y="Quantidade",text_auto=True,color="situacao",
                     color_discrete_map={"Rascunho":"#B66B3E","Revisado":"#247D74"},labels={"situacao":"Situação"})
        fig.update_layout(showlegend=False,margin=dict(t=10,l=10,r=10,b=15),height=285)
        st.plotly_chart(fig, width="stretch")
    with right:
        st.markdown("#### Tempo por etapa educacional")
        fig = px.bar(level,x="Minutos",y="level",orientation="h",text_auto=True,
                     labels={"level":"Etapa"},color_discrete_sequence=["#234D59"])
        fig.update_layout(margin=dict(t=10,l=10,r=10,b=15),height=285)
        st.plotly_chart(fig,width="stretch")
    st.markdown("#### Planos recentes")
    show = df[["topic","status","engine","minutes","adaptations"]].rename(columns={"topic":"Tema","status":"Situação","engine":"Motor","minutes":"Minutos","adaptations":"Adaptações"})
    show["Situação"]=show["Situação"].map({"draft":"Rascunho","reviewed":"Revisado"})
    st.dataframe(show,hide_index=True,width="stretch")
    st.download_button("Exportar indicadores CSV", csv_bytes(rows),
                       file_name="indicadores.csv",mime="text/csv")

def planner():
    title("Novo plano de aula", "Combine duas disciplinas, um objetivo e estratégias de inclusão.")
    example = sample_brief()
    with st.form("planning"):
        st.markdown("#### Contexto")
        topic = st.text_input("Tema", value=example.topic, max_chars=120)
        x,y = st.columns(2)
        discipline = x.text_input("Disciplina principal",value=example.discipline,max_chars=70)
        partner = y.text_input("Disciplina integrada",value=example.partner,max_chars=70)
        level = x.selectbox("Etapa educacional",LEVELS)
        minutes = y.number_input("Duração (min)",min_value=30,max_value=180,value=60,step=5)
        goal = st.text_area("Objetivo de aprendizagem",value=example.objective,max_chars=500)
        adapt = st.multiselect("Adaptações",ADAPTATIONS,default=list(ADAPTATIONS))
        with st.expander("Fonte opcional"):
            source_title = st.text_input("Título da fonte",max_chars=160)
            source_url = st.text_input("URL HTTPS pública")
            usage = st.selectbox("Tipo de uso",["Consulta e citação","Material próprio","Licença aberta informada"])
        st.markdown("#### Motor de geração")
        engine = st.radio("Modo", ["Template offline", "LLM local GGUF", "Ollama local"],horizontal=True)
        st.caption("Template: regras determinísticas, sem inferência. GGUF/Ollama: modelos locais opcionais. Não insira nomes, contatos ou dados de estudantes.")
        submitted = st.form_submit_button("Gerar rascunho",type="primary")
    if submitted:
        try:
            sources = (Source(source_title,source_url,usage),) if source_title or source_url else ()
            brief = Brief(topic,discipline,partner,level,goal,int(minutes),tuple(adapt),sources)
            provider = TemplateProvider()
            if engine == "LLM local GGUF":
                path = os.environ.get("EDUAI_MODEL_PATH",str(ROOT/"models"/"qwen2.5-1.5b-instruct-q4_k_m.gguf"))
                provider = local_model(path)
            elif engine == "Ollama local":
                provider = OllamaProvider(os.environ.get("EDUAI_OLLAMA_MODEL","qwen2.5:1.5b"))
            with st.spinner("Elaborando o rascunho…"):
                plan = make_plan(brief,provider)
                pid = store.create(plan)
            st.session_state["last_plan"] = pid
            st.success("Rascunho gravado. Acesse Biblioteca e revisão para editar e revisar.")
        except (ValueError, KeyError, OSError, ImportError, RuntimeError) as exc:
            st.error(f"Não foi possível gerar: {exc}. Nenhum plano foi criado.")
    pid = st.session_state.get("last_plan")
    if pid:
        try:
            row = store.get(pid)
            show_plan(row["plan"])
            st.download_button("Baixar plano Markdown",store.export(pid),file_name=f"plano-{pid}.md",mime="text/markdown")
        except KeyError:
            st.session_state.pop("last_plan",None)

def library():
    title("Biblioteca e revisão", "Revise o conteúdo antes de utilizá-lo com os estudantes.")
    rows = store.list()
    if not rows:
        st.info("Nenhum plano salvo. Comece em Novo plano de aula.")
        return
    options = {r["id"]:f"{r['topic']} · {r['id']} · {'Rascunho' if r['status']=='draft' else 'Revisado'}" for r in rows}
    pids=list(options)
    preferred=st.session_state.get("last_plan")
    pid=st.selectbox("Plano",pids,index=pids.index(preferred) if preferred in pids else 0,format_func=options.get)
    row=store.get(pid)
    if row["status"]=="draft":
        st.warning("Rascunho — ainda não revisado por docente.")
        with st.expander("Editar sugestões"):
            with st.form(f"edit-{pid}"):
                tasks=[st.text_area(stage["name"],value=stage["task"],max_chars=650,key=f"{pid}-edit-{idx}") for idx,stage in enumerate(row["plan"]["stages"])]
                if st.form_submit_button("Salvar edição"):
                    try:
                        store.revise(pid,tasks)
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))
        with st.form(f"review-{pid}"):
            st.markdown("#### Checklist docente")
            checked={key:st.checkbox(label,key=f"{pid}-{key}") for key,label in CHECKS.items()}
            note=st.text_area("Registro de revisão (sem dados pessoais)",max_chars=500)
            if st.form_submit_button("Confirmar revisão humana",type="primary"):
                try:
                    store.review(pid,checked,note)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
    else:
        st.success("Revisado pelo docente (declaração registrada localmente).")
        st.write(row["review_note"])
    show_plan(row["plan"])
    with st.expander("Histórico de auditoria"):
        st.dataframe(pd.DataFrame(store.audit(pid)),hide_index=True,width="stretch")
    st.download_button("Exportar plano Markdown",store.export(pid),file_name=f"plano-{pid}.md",mime="text/markdown")

def lab():
    title("Laboratório pedagógico", "Explore um exemplo autoral baseado nos oito temas da formação.")
    tabs=st.tabs(["Prompt responsável","Educação midiática","Acessibilidade","Futuro da educação"])
    ex=sample_plan()
    with tabs[0]:
        st.markdown("### Briefing estruturado")
        st.code(message(sample_brief()),language="json")
        st.caption("O briefing não é uma fonte factual; deve orientar a criação de uma atividade.")
        st.download_button("Baixar exemplo de plano",render_markdown(ex),file_name="exemplo-ept.md",mime="text/markdown")
    with tabs[1]:
        st.markdown("### Verificação de informações")
        st.write(ex["media_lab"]["scenario"])
        for i,step in enumerate(ex["media_lab"]["steps"],1):
            st.write(f"{i}. {step}")
    with tabs[2]:
        st.markdown("### Inclusão na prática")
        for action in ex["adaptation_actions"]:
            st.write("• "+action)
        st.caption("Adaptações sugeridas não substituem avaliação individual de acessibilidade.")
    with tabs[3]:
        st.markdown("### Debate interdisciplinar")
        st.write(ex["future_question"])
        st.write("Discuta delegação de decisões, autonomia docente, equidade, verificação e desigualdade de acesso.")

def about():
    title("Formação e governança","EduAI Studio é um projeto independente, não um produto oficial da Fundação Itaú.")
    left,right=st.columns([3,2])
    with left:
        st.markdown("### Inteligência Artificial para Educadores")
        st.write("Escola Fundação Itaú · 12 horas · conclusão em 19/08/2025.")
        for i,module in enumerate(MODULES,1):
            st.write(f"{i:02d} — {module}")
        st.link_button("Consultar grade curricular", "https://conviva.convivaeducacao.org.br/cursos_ead/61")
    with right:
        st.image(str(ROOT/"docs"/"evidencias"/"certificado-fundacao-itau.webp"),caption="Certificado fornecido pelo titular.")
    st.markdown("### Limites e responsabilidades")
    st.write("Não registra alunos, não atribui notas, não valida fatos nem publica materiais. A revisão é uma declaração humana, não certificação de conformidade. Detectores de padrões podem falhar. Use apenas conteúdo fictício ou não identificável.")
    st.write("O certificado não possui prazo de validade, conforme o titular. A licença do código não abrange o certificado.")

with st.sidebar:
    st.markdown("## EduAI Studio")
    st.caption("Planejamento pedagógico & IA responsável")
    page=st.radio("Navegação",["Visão geral","Novo plano de aula","Biblioteca e revisão","Laboratório pedagógico","Formação e governança"],label_visibility="collapsed")
    st.divider()
    st.caption("Projeto independente · v1.0.0")
    st.caption("Filosofia • Educação • Ciência de Dados")
{"Visão geral":dashboard,"Novo plano de aula":planner,"Biblioteca e revisão":library,
 "Laboratório pedagógico":lab,"Formação e governança":about}[page]()
