from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen
import io
import json
import pandas as pd

RAIZ = Path(__file__).resolve().parent
CSV = RAIZ / "aforo_fonadin.csv"
ID = "3a3eef28-28b8-4fb5-95ca-85166719f134"
CATALOGO = "https://www.datos.gob.mx/dataset/aforo_mensual_registrado_red_fonadin"
VEHICULOS = ["autos", "motos", "autobus_2_ejes", "camiones_2_ejes"]
CAMPOS = ["anio", "mes", "casetas", "tramo_que_cobra", "total", *VEHICULOS]
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()


def descargar(url):
    with urlopen(Request(url, headers={"User-Agent": "Proyecto-universitario-aforos/1.0"}), timeout=30) as respuesta:
        return respuesta.read()


def interpretar(contenido):
    for codificacion in ["utf-8-sig", "cp1252"]:
        try:
            tabla = pd.read_csv(io.BytesIO(contenido), encoding=codificacion, sep=None,
                                engine="python", dtype=str)
        except (UnicodeDecodeError, pd.errors.ParserError):
            continue
        tabla.columns = tabla.columns.str.strip().str.lower()
        if set(CAMPOS).issubset(tabla.columns):
            return tabla
    raise ValueError("El CSV debe contener " + ", ".join(CAMPOS))


def leer():
    if CSV.exists():
        return interpretar(CSV.read_bytes())
    portal = "https://www.datos.gob.mx"
    rutas = []
    try:
        recurso = json.loads(descargar(f"{portal}/api/3/action/resource_show?id={ID}"))
        rutas.append(recurso["result"]["url"])
    except (URLError, TimeoutError, ValueError, KeyError):
        pass
    rutas.append(f"{portal}/datastore/dump/{ID}?format=csv")
    for url in rutas:
        try:
            contenido = descargar(url)
            tabla = interpretar(contenido)
            CSV.write_bytes(contenido)
            return tabla
        except (URLError, TimeoutError, ValueError):
            continue
    raise RuntimeError("Descarga el CSV de la ficha oficial y guárdalo como aforo_fonadin.csv.")


def preparar(tabla):
    datos = tabla[CAMPOS].copy()
    texto_mes = datos.mes.str.strip().str.lower()
    meses = {m[:3]: i for i, m in enumerate(MESES, 1)}
    mes = pd.to_numeric(texto_mes, errors="coerce").fillna(texto_mes.str[:3].map(meses))
    anio = pd.to_numeric(datos.anio, errors="coerce")
    datos["fecha"] = pd.to_datetime(dict(year=anio, month=mes, day=1), errors="coerce")
    for c in ["casetas", "tramo_que_cobra"]:
        datos[c] = datos[c].str.strip().str.replace(r"\s+", " ", regex=True).str.upper()
    for c in ["total", *VEHICULOS]:
        datos[c] = pd.to_numeric(datos[c].str.replace(",", "", regex=False), errors="coerce")
        datos.loc[datos[c] < 0, c] = float("nan")
    columnas = ["casetas", "tramo_que_cobra", "fecha"]
    datos = datos.dropna(subset=columnas + ["total"])
    datos = datos.loc[(datos.total >= 0) & datos.casetas.ne("") & datos.tramo_que_cobra.ne("")]
    datos = datos[columnas + ["total", *VEHICULOS]].drop_duplicates()
    # Si dos registros discrepan para la misma unidad y mes, excluir ambos.
    return datos.loc[~datos.duplicated(columnas, keep=False)].sort_values(columnas)


REZAGOS = ["ultimo_mes", "hace_dos_meses", "hace_tres_meses", "mismo_mes_anterior"]
VARIABLES = [*REZAGOS, *(c + "_previo" for c in VEHICULOS), "mes_objetivo"]


def ejemplos(datos, pronostico=False):
    claves = ["casetas", "tramo_que_cobra", "fecha"]
    base = datos[claves + ["total"]].copy()
    if pronostico:
        base = base.groupby(claves[:2], as_index=False).tail(1).drop(columns="total")
        base = base.loc[base.fecha == datos.fecha.max()].copy()
        base["fecha"] = base.fecha + pd.DateOffset(months=1)
    for n, nombre in zip([1, 2, 3, 12], REZAGOS):
        origen = ["total", *VEHICULOS] if n == 1 else ["total"]
        pasado = datos[claves + origen].rename(columns={"total": nombre, **{c: c + "_previo" for c in VEHICULOS}}).copy()
        pasado["fecha"] = pasado.fecha + pd.DateOffset(months=n)
        base = base.merge(pasado, on=claves, how="inner", validate="one_to_one")
    base["mes_objetivo"] = base.fecha.dt.month
    return base.dropna(subset=VARIABLES)
