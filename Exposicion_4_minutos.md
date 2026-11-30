# Guion para exposición y demo · 4 minutos

## 0:00–0:40 · El problema
«Elegimos infraestructura carretera. Imaginen que en una caseta hay que preparar la atención del siguiente mes. Antes de definir turnos o avisos a usuarios, conviene conocer el volumen que podría recibir el tramo. Nuestra aplicación estima si ese volumen estará entre los más altos de la red. La persona responsable puede contrastar esa señal con la capacidad local y con el calendario de obras.»

## 0:40–1:30 · Los datos y la pregunta
«Usamos el CSV oficial de CAPUFE sobre la red concesionada a FONADIN. Contiene 19,126 observaciones mensuales entre enero de 2016 y febrero de 2026. La unidad que seguimos es una caseta y el tramo que cobra. El modelo considera cuántos autos, motos, autobuses de dos ejes y camiones de dos ejes pasaron el mes anterior. También considera el historial de cruces y la época del año. Para asignar la respuesta correcta en los registros históricos, tomamos el total observado del mes que se quería pronosticar. A partir de 293,270 cruces lo clasificamos como alto. Ese límite salió únicamente de los meses de entrenamiento.»

## 1:30–2:20 · Cómo evaluamos
«Reservamos para la prueba los meses de mayo de 2024 a febrero de 2026. Así cada pronóstico usa información que ya existía en ese momento. El modelo busca 31 observaciones históricas parecidas y da más peso a las más cercanas. Acertó en 3,109 de 3,188 casos. De los 743 casos de demanda alta, detectó 699. Para darle contexto, probamos repetir lo ocurrido el mes anterior: esa regla alcanzó 97.71%, frente al 97.52% del modelo. La aplicación sirve para consultar probabilidades e investigar cambios de escenario. Aún no tenemos evidencia de que mejore la exactitud de esa regla.»

## 2:20–3:25 · Demostración en vivo
1. Abre la aplicación y selecciona **103 PALO BLANCO**, tramo **103 CHILPANCHINGO - TIERRA COLORADA**.
2. Señala el último dato: **301,342 cruces en febrero de 2026**. Muestra el pronóstico para marzo: **demanda alta, aproximadamente 65%** con los valores originales.
3. Recorre con el cursor la gráfica de los últimos meses. Explica que la probabilidad expresa cuánto apoyan la clase alta los casos históricos parecidos.
4. Pulsa **Generar recomendaciones con Groq**. Lee una recomendación real que aparezca e identifica quién la ejecutaría y cómo se mediría. Si Groq está fuera de servicio, muestra el aviso y continúa con el diagnóstico disponible.

## 3:25–4:00 · Impacto y conclusión
«Una propuesta viable sería revisar la cobertura de atención antes de un mes con demanda alta y comprobar después los tiempos de espera con mediciones locales. Esto puede beneficiar tanto a pasajeros como a transportistas. El volumen mensual por sí solo no nos dice qué día se formará una fila. Para mejorar el proyecto incorporaríamos registros por hora y capacidad por carril, y volveríamos a comparar las predicciones con la referencia sencilla. Así podríamos evaluar si una decisión basada en el tablero mejora realmente la atención».
