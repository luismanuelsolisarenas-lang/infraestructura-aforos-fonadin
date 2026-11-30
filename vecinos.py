import numpy as np


class Vecinos:
    """Clasificador de vecinos ponderados con distancia sobre aforos logarítmicos."""

    def __init__(self, k=31):
        self.k = k

    def transformar(self, x):
        datos = np.asarray(x, dtype=float)
        aforos = np.log1p(datos[:, :-1])
        # El mes es cíclico. Se pondera por debajo del volumen histórico.
        angulo = (datos[:, -1] - 1) * (2 * np.pi / 12)
        return np.column_stack([aforos, 0.2*np.sin(angulo), 0.2*np.cos(angulo)])

    def fit(self, x, y):
        self.x = self.transformar(x)
        self.y = np.asarray(y, dtype=bool)
        self.classes_ = np.array([False, True])
        return self

    def predict_proba(self, x):
        probabilidades = []
        for fila in self.transformar(x):
            distancias = np.linalg.norm(self.x - fila, axis=1)
            k = min(self.k, len(distancias))
            idx = np.argpartition(distancias, k-1)[:k]
            d = distancias[idx]
            pesos = (d == 0) if np.any(d == 0) else 1 / d
            probabilidades.append(np.average(self.y[idx], weights=pesos))
        p = np.asarray(probabilidades)
        return np.column_stack((1-p, p))

    def predict(self, x):
        return self.predict_proba(x)[:, 1] > .5


def transformar(x):
    return Vecinos().transformar(x)
