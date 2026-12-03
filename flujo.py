import numpy as np
import pandas as pd
import streamlit as st

MESES = ("Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
         "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre")


@st.cache_data
def resumen_mensual(historial):
    datos = historial.assign(fecha=pd.to_datetime(historial["fecha"]))
    mensual = (datos.groupby(["casetas", "fecha"], as_index=False)["total"].sum()
               .sort_values(["casetas", "fecha"]))
    mensual["umbral"] = mensual.groupby("casetas")["total"].transform(
        lambda serie: serie.shift().expanding(min_periods=12).quantile(.75).pipe(np.ceil)
    )
    mensual["Demanda local"] = "Historial insuficiente"
    validos = mensual["umbral"].notna()
    mensual.loc[validos, "Demanda local"] = "Habitual"
    mensual.loc[mensual["total"].ge(mensual["umbral"]), "Demanda local"] = "Alta"
    return mensual


def mostrar_flujo(historial):
    st.subheader("Flujo registrado en las casetas")
    datos = resumen_mensual(historial)
    alcance, escala, periodo = st.columns(3)
    caseta = alcance.selectbox("Caseta del historial", ["Todas las casetas", *sorted(datos.casetas.unique())])
    if caseta != "Todas las casetas":
        datos = datos[datos.casetas.eq(caseta)]
    vista = escala.radio("Ver flujo", ["Por año", "Por mes"], horizontal=True)
    anio = periodo.selectbox("Año", sorted(datos.fecha.dt.year.unique(), reverse=True))
    filas = datos[datos.fecha.dt.year.eq(anio)]
    if vista == "Por mes":
        mes = periodo.selectbox("Mes", sorted(filas.fecha.dt.month.unique(), reverse=True),
                                format_func=lambda numero: MESES[numero - 1])
        filas = filas[filas.fecha.dt.month.eq(mes)]
    st.metric("Cruces registrados en el periodo", f"{filas.total.sum():,.0f}")
    if vista == "Por año":
        serie = filas.groupby("fecha").total.sum().rename("Cruces")
        st.caption(f"Total de los {len(serie)} meses con registros en el periodo seleccionado.")
        st.bar_chart(serie)
    detalle = filas.sort_values(["fecha", "total"], ascending=False).copy()
    detalle["Mes"] = detalle.fecha.dt.strftime("%Y-%m")
    detalle = detalle.rename(columns={"casetas": "Caseta", "total": "Cruces", "umbral": "Umbral local"})
    st.dataframe(detalle[["Mes", "Caseta", "Cruces", "Umbral local", "Demanda local"]],
                 hide_index=True, use_container_width=True)
    st.caption("Se suman los cruces de los tramos registrados de cada caseta. La demanda local es alta "
               "cuando el total mensual alcanza el percentil 75 de los meses anteriores de esa caseta. "
               "Se requieren al menos 12 meses previos con registros.")
