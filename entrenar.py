import json
import pickle
import numpy as np
from vecinos import Vecinos, transformar
from datos import RAIZ, VARIABLES, ejemplos, leer, preparar

def entrenar():
    original = leer()
    datos = preparar(original)
    filas = ejemplos(datos)
    fechas = sorted(filas.fecha.unique())
    if len(fechas) < 24:
        raise ValueError("Se necesitan al menos 24 meses con historial completo.")
    corte = fechas[int(len(fechas) * .8)]
    train, test = filas[filas.fecha < corte], filas[filas.fecha >= corte]
    umbral = float(train.total.quantile(.75))
    y = train.total.ge(umbral)
    real = test.total.ge(umbral)
    if min(y.nunique(), real.nunique()) < 2:
        raise ValueError("Se requieren ambas clases en entrenamiento y evaluación.")
    try:
        from sklearn.neighbors import KNeighborsClassifier
        from sklearn.preprocessing import FunctionTransformer
        from sklearn.pipeline import make_pipeline
        modelo = make_pipeline(FunctionTransformer(transformar),
                               KNeighborsClassifier(n_neighbors=31, weights="distance", n_jobs=-1))
        motor = "scikit-learn"
    except ModuleNotFoundError as error:
        if error.name != "sklearn":
            raise
        modelo = Vecinos()
        motor = "NumPy"
    modelo.fit(train[VARIABLES], y)
    pred = modelo.predict(test[VARIABLES])
    matriz = [[int(((real == a) & (pred == b)).sum()) for b in [False, True]] for a in [False, True]]
    resultados = {
        "motor": motor,
        "filas_fuente": len(original), "filas_limpias": len(datos),
        "entrenamiento": len(train), "prueba": len(test), "desde_prueba": str(corte)[:10],
        "hasta_prueba": test.fecha.max().strftime("%Y-%m"), "umbral": umbral,
        "accuracy": float(np.mean(real == pred)), "balanceada": float(np.mean([matriz[i][i]/sum(matriz[i]) for i in [0,1]])),
        "persistencia": float(np.mean(real == test.ultimo_mes.ge(umbral))),
        "mayoritaria": float(np.mean(real == y.mode()[0])),
        "matriz": matriz,
    }
    print(json.dumps(resultados, ensure_ascii=False, indent=2))
    for nombre, tabla in [("historial", datos), ("siguiente", ejemplos(datos, True))]:
        tabla.to_csv(RAIZ / (nombre + ".csv"), index=False)
    with (RAIZ / "modelo.pkl").open("wb") as salida:
        pickle.dump(modelo, salida)
    (RAIZ / "resultados.json").write_text(json.dumps(resultados, indent=2), encoding="utf-8")
    return resultados

if __name__ == "__main__":
    entrenar()
