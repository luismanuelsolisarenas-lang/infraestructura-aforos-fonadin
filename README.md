# Demanda mensual en casetas de la red FONADIN
Proyecto final de Infraestructura. Estima, para cada caseta y tramo con historia suficiente, si el aforo del mes siguiente alcanzará el umbral de alto volumen de la red. Apoya la discusión sobre atención a usuarios y planificación mensual.

## Datos y atribución
CAPUFE, *Aforo mensual registrado en red FONADIN*, datos.gob.mx, licencia CC BY 4.0. El archivo aforo_fonadin.csv conserva los bytes del CSV oficial de la edición enero de 2016 a febrero de 2026. Las tablas historial.csv y siguiente.csv son transformaciones del equipo. [Ficha oficial](https://www.datos.gob.mx/dataset/aforo_mensual_registrado_red_fonadin) · [Licencia](https://creativecommons.org/licenses/by/4.0/)

## Ejecutar
Usa Python 3.12 desde una carpeta fuera de OneDrive.
```sh
python -m pip install -r requirements.txt
python entrenar.py
python -m streamlit run app.py
```
Configura GROQ_API_KEY en Secrets de Streamlit o en .streamlit/secrets.toml. Git ignora ese archivo. Con clave ausente o inválida la app sigue mostrando gráficas y pronósticos. Al pulsar el botón se envían a Groq la caseta, el tramo y el escenario agregado. Se selecciona un modelo de chat entre los disponibles.

## Evaluación
Unidad: una combinación caseta–tramo–mes. Se normalizan nombres y fechas y se excluyen duplicados conflictivos, valores inválidos y ejemplos que carezcan de los meses exactos necesarios. De 19,126 filas se obtuvieron 16,301 ejemplos con historia suficiente. Los últimos 22 meses (mayo de 2024 a febrero de 2026) forman un bloque reservado de 3,188 casos. Los 13,113 anteriores sirven para el ajuste. Las entradas de cada predicción se toman exclusivamente de datos disponibles al cerrar el mes previo. Se evalúa a un mes de distancia, incluso dentro del periodo de prueba.

La clase alta significa que el total mensual alcanza 293,270 cruces, percentil 75 de entrenamiento. Los cuatro conteos por tipo de vehículo son autos, motos, autobuses de dos ejes y camiones de dos ejes del mes anterior. Se agregan cuatro totales históricos (hace uno, dos, tres y doce meses) y la estacionalidad del mes objetivo. Se comparan 31 vecinos por distancia sobre volúmenes logarítmicos; el voto ponderado da la probabilidad mostrada. Esta probabilidad no está calibrada de forma independiente.

En la ejecución local con NumPy, 3,109 de 3,188 predicciones fueron correctas (97.52%). Exactitud balanceada: 96.32%. Entre 743 casos altos identificó 699; hubo 44 omisiones y 35 falsas alertas. La regla de repetir el último mes alcanzó 97.71% y la clase mayoritaria, 76.69%. Un umbral común destaca los tramos de mayor volumen absoluto; un tramo pequeño puede sufrir filas con menos cruces. La base tampoco mide espera, capacidad, personal disponible ni tráfico por hora.

## Entrega y reproducción en la nube
Incluye modelo.pkl y resultados.json de la ejecución local, así como un guion de cuatro minutos. Al ejecutar entrenar.py con las dependencias instaladas se ajusta la implementación de scikit-learn y se sustituyen el modelo y sus métricas. La app también hace ese ajuste si encuentra la versión portátil de NumPy. GitHub Actions comprueba el resultado con accuracy_score y permite descargar los artefactos. En Streamlit Community Cloud selecciona este repositorio, main, app.py y Python 3.12. La revisión de la fuente, del modelo local y de las métricas precede a la publicación.

## Prueba de exposición
Selecciona 103 PALO BLANCO y 103 CHILPANCHINGO - TIERRA COLORADA. Con los valores observados hasta febrero de 2026, el pronóstico local para marzo de 2026 es demanda alta (65.3%). Abre la evaluación y pulsa el botón de Groq. Un valor modificado en la barra lateral representa un escenario hipotético.