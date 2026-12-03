import json
import pickle
import pandas as pd
import streamlit as st
from flujo import mostrar_flujo
from groq import Groq, APIError
from datos import RAIZ, CATALOGO, REZAGOS, VEHICULOS, VARIABLES

st.set_page_config(page_title="Demanda en casetas", layout="wide")

@st.cache_resource
def cargar():
    metricas = RAIZ / "resultados.json"
    if not metricas.exists() or json.loads(metricas.read_text()).get("motor") != "scikit-learn":
        from entrenar import entrenar
        entrenar()
    return (pickle.loads((RAIZ / "modelo.pkl").read_bytes()), json.loads(metricas.read_text()),
            pd.read_csv(RAIZ / "historial.csv"), pd.read_csv(RAIZ / "siguiente.csv"))

def recomendar(clave, contexto):
    cliente = Groq(api_key=clave, timeout=18, max_retries=1)
    ids = sorted(m.id for m in cliente.models.list().data if
                 any(x in m.id.lower() for x in ("llama", "gpt-oss", "qwen")) and
                 not any(x in m.id.lower() for x in ("guard", "safety", "embed")))
    for nombre in ids:
        try:
            r = cliente.chat.completions.create(model=nombre, temperature=0.25, messages=[
                {"role":"system","content":"Eres analista de movilidad. Escribe en español tres acciones viables para atender a viajeros y transportistas. Para cada acción menciona responsable, beneficio e indicador medible. Distingue volumen mensual de congestión puntual. No inventes tiempos de espera, presupuesto ni datos locales."},
                {"role":"user","content":json.dumps(contexto, ensure_ascii=False)}])
            if r.choices[0].message.content:
                return r.choices[0].message.content
        except APIError as error:
            if getattr(error, "status_code", None) not in (400, 404):
                raise
    raise ValueError("Sin modelo de chat compatible.")

st.title("Demanda mensual en casetas")
st.write("Estima si un tramo alcanzará un volumen alto de cruces el próximo mes registrado en el pronóstico.")
try:
    modelo, r, historial, futuros = cargar()
except (RuntimeError, ValueError, OSError) as error:
    st.error(str(error))
    st.link_button("Consultar el CSV oficial", CATALOGO)
    st.stop()
mostrar_flujo(historial)
st.divider()
st.header("Pronóstico por tramo")
if futuros.empty:
    st.warning("Ningún tramo tiene los cuatro meses históricos requeridos.")
    st.stop()
caseta = st.sidebar.selectbox("Caseta", sorted(futuros.casetas.unique()))
opciones = futuros[futuros.casetas == caseta]
tramo = st.sidebar.selectbox("Tramo", sorted(opciones.tramo_que_cobra.unique()))
fila = opciones[opciones.tramo_que_cobra == tramo].iloc[0]
mes = str(fila.fecha)[:7]
st.subheader(f"{caseta} · {mes}")
st.caption(tramo)
hist = historial[(historial.casetas == caseta) & (historial.tramo_que_cobra == tramo)].set_index("fecha").sort_index()
st.sidebar.subheader("Escenario de aforo")
entradas = {}
for k, etiqueta in zip(REZAGOS, ["Mes anterior", "Dos meses antes", "Tres meses antes", "Mismo mes del año previo"]):
    entradas[k] = st.sidebar.number_input(etiqueta, min_value=0, value=int(fila[k]), key=f"{caseta}|{tramo}|{k}")
entradas["mes_objetivo"] = int(fila.mes_objetivo)
for c in VEHICULOS:
    entradas[c + "_previo"] = int(fila[c + "_previo"])
if entradas["ultimo_mes"] < sum(entradas[c + "_previo"] for c in VEHICULOS):
    st.info("El total del mes anterior debe cubrir al menos los cuatro tipos de vehículo observados.")
    st.stop()
p = float(modelo.predict_proba(pd.DataFrame([entradas])[VARIABLES])[0, list(modelo.classes_).index(True)])
alta = p > .5
a,b,c = st.columns(3)
a.metric("Demanda estimada", "Alta" if alta else "Habitual")
b.metric("Probabilidad de demanda alta", f"{p:.1%}")
c.metric("Umbral de demanda alta", f"{r['umbral']:,.0f} cruces")
st.caption("Umbral común para toda la red: percentil 75 de los ejemplos de entrenamiento. La probabilidad es una estimación del modelo.")
st.subheader("Cruces mensuales observados")
st.line_chart(hist[["total"]].tail(36).rename(columns={"total":"Cruces"}))
st.link_button("Fuente · CAPUFE / datos.gob.mx", CATALOGO)
with st.expander("Evaluación del modelo"):
    st.write(f"Prueba temporal: {r['desde_prueba']} a {r['hasta_prueba']}. Observaciones de prueba: {r['prueba']:,}.")
    st.write(f"Exactitud: {r['accuracy']:.1%} · Exactitud balanceada: {r['balanceada']:.1%} · Repetir el último mes: {r['persistencia']:.1%} · Clase mayoritaria: {r['mayoritaria']:.1%}")
    st.dataframe(pd.DataFrame(r["matriz"], index=["Real habitual","Real alta"], columns=["Pred. habitual","Pred. alta"]))
contexto = {"caseta":caseta, "tramo":tramo, "mes":mes, "probabilidad_alta":round(p,3), "umbral_cruces":r["umbral"], "entradas":entradas}
firma = json.dumps(contexto, sort_keys=True)
if st.button("Generar recomendaciones con Groq"):
    try:
        with st.spinner("Generando recomendaciones…"):
            consejo = recomendar(st.secrets["GROQ_API_KEY"], contexto)
        st.session_state["consejo"] = (firma, consejo)
    except (FileNotFoundError, KeyError):
        st.info("Configura GROQ_API_KEY en los secretos de esta aplicación.")
    except (ValueError, APIError):
        st.warning("Groq no respondió. Revisa la clave o la cuota y vuelve a intentarlo.")
if st.session_state.get("consejo", (None,))[0] == firma:
    st.markdown(st.session_state["consejo"][1])
