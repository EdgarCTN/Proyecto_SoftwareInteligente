# Manual de usuario — EcoResiduos IA

> Este manual describe la primera versión (`app/`). Para la versión actual, ver [docker.md](docker.md) y el README.

EcoResiduos IA es una aplicación **académica** de apoyo a la decisión sobre gestión de residuos urbanos, con cinco módulos de inteligencia artificial. Sus resultados son **orientativos**: pueden tener errores y sesgos y no sustituyen la evaluación de un especialista.

> **Capturas:** las imágenes de este manual están en `docs/capturas/` (formato `.jpg`). Muestran la app tal como se ve en el navegador, con los valores de ejemplo indicados en cada sección.

**Antes de usarla**
- No subas fotos con personas, rostros ni documentos, ni textos con datos personales.
- Los modelos aprenden de datos públicos con vacíos y sesgos. La predicción y el clustering son por **país**; las series temporales son de **una sola ciudad (Nueva York)**; las fotos provienen de conjuntos públicos.
- Cada módulo tiene una pestaña «Modelo y métricas» (o similar) con los errores reales medidos y sus limitaciones. Léela antes de confiar en un resultado.

## 0. Pantalla general

Se abre con `streamlit run app/main.py` (ver el manual de instalación) en `http://localhost:8501`. La pantalla tiene:

- **Un encabezado verde** con el nombre del proyecto y tres etiquetas («5 módulos de IA», «Modelos ya entrenados», «Datos públicos»).
- **Seis pestañas** debajo del encabezado: **Inicio** y los cinco módulos (Predicción, Series temporales, Imágenes, Clustering, Resumen).
- **La pestaña Inicio**, que muestra una tarjeta por módulo con una descripción corta y una insignia de estado: **Disponible** significa que los archivos del módulo están presentes (no prueba que funcione); **Incompleto** indica que falta algún archivo, y un aviso amarillo lista cuáles.
- **Si un módulo falla**, su pestaña muestra el error en rojo con un «Detalle técnico del error» desplegable; el resto de la app sigue funcionando.

Dentro de cada módulo, las subpestañas («Simulador», «Modelo y métricas», etc.) se eligen con el menú que aparece bajo el título del módulo. Al final de cada módulo hay un desplegable «Aviso de uso responsable y fuentes».

![Pestaña Inicio](capturas/01_inicio.jpg)

## 1. 📈 Predicción

**Propósito:** estimar cuántos kg de residuos genera por día una persona en un país, a partir de su PIB, población y región.

Arriba de las subpestañas hay un aviso amarillo con el error típico del modelo (≈ 0.44 kg/hab/día; MAPE ≈ 37 %): es una herramienta orientativa y estima un promedio nacional, no una ciudad.

**Simulador — pasos**
1. Abre la subpestaña **Simulador**.
2. En el recuadro **Datos del país**, completa **PIB** (en las unidades del dataset), **Población (habitantes)** (mínimo 1 000) y **Región (código del Banco Mundial)**. Al abrir, los campos traen valores típicos del dataset.
3. Opcional: elige un **Grupo de ingreso para comparar**.
4. Lee el recuadro **Estimación**:
   - **Per cápita (kg/hab/día):** el valor estimado.
   - **Banda orientativa (kg/hab/día):** la estimación más o menos el error típico. No es un intervalo de confianza formal.
   - **Total nacional equivalente (t/año):** la estimación multiplicada por la población que escribiste.
5. Más abajo, un gráfico de barras compara la estimación con el promedio de la región (y del grupo de ingreso, si lo elegiste), y el gráfico **¿Qué pasa si cambia el PIB?** muestra cómo varía la estimación al cambiar el PIB con la población y la región fijas.

**Cómo interpretarlo**
- El **error típico** es el error (RMSE) medido en países de prueba; no es un intervalo de confianza formal.
- Si el PIB o la población salen del rango de entrenamiento, la app avisa: es una extrapolación y la estimación es poco fiable.
- Si la región tiene muy pocos países en el dataset (menos de 5), su promedio es poco representativo y la app lo avisa.
- La relación con el PIB es una **asociación entre países, no una causa**: subir el PIB de un país no garantiza que aumente su generación.
- El modelo mejora de forma modesta a un promedio simple por grupo de ingreso, y esa mejora no es igual en todos los grupos; los detalles están en **Modelo y métricas**.
- Estima un promedio nacional, no una ciudad.

![Predicción: simulador](capturas/02_prediccion_simulador.jpg)

**Países del dataset:** elige un **País o territorio** para ver tres valores: el **Real, derivado**, el **Ajuste del modelo** y la **Diferencia** (todos en kg/hab/día), y debajo el promedio de su región y de su grupo de ingreso. Es un ajuste **dentro de la muestra** (el modelo final se reentrenó con todos los países): **no es una validación**. Si el país está entre los 5 con mayor generación per cápita (territorios pequeños de ingreso alto), la app lo advierte.

![Predicción: países del dataset](capturas/03_prediccion_paises.jpg)

## 2. 🕒 Series temporales

**Propósito:** pronosticar las toneladas mensuales de residuos de la ciudad de Nueva York para planificar recursos. Es una ayuda orientativa basada en datos históricos de una sola ciudad (DSNY), no una predicción garantizada.

**Pasos** (subpestaña **Pronóstico**)
1. En el panel de la izquierda, elige la **Serie**: **S1 · Basura (refuse)**, **S2 · Papel** o **S3 · Metal, vidrio y plástico (MGP)**.
2. Mueve **Meses a pronosticar** (de 1 hasta el máximo del modelo; al abrir, queda en el máximo).
3. Elige el **Histórico a mostrar** (últimos 3, 5 o 10 años, o todo; por defecto, últimos 5 años).
4. Mira el gráfico: la línea continua es el **Histórico**, la línea punteada es el **Pronóstico** y la franja clara es el **Intervalo**. Debajo aparecen los indicadores: **Modelo elegido** y **RMSE, MAE y MAPE en prueba**.
5. Opcional: abre «Ver tabla del pronóstico y descargarla» y pulsa **Descargar CSV**.

**Cómo interpretarlo**
- Las unidades son **toneladas por mes**.
- El intervalo del 95 % existe solo si el modelo elegido es ETS o SARIMAX; con modelos simples no hay intervalo y la app lo avisa.
- Si el ajuste del modelo no convergió, la app avisa que trates el pronóstico y su intervalo con más cautela.
- Las mejoras sobre un pronóstico ingenuo estacional son pequeñas; abre «¿Qué tan fiable es este pronóstico?» y la subpestaña **Modelos y datos**.
- Supuestos: no hay otra pandemia y el programa de residuos orgánicos sigue como en el último dato. Una sola ciudad: no generalizar.

![Series: pronóstico](capturas/04_series_pronostico.jpg)

## 3. 🖼️ Imágenes

**Propósito:** reconocer el tipo de residuo en una foto y sugerir el contenedor. Es una ayuda orientativa, no una decisión final.

**Pasos** (subpestaña **Clasificar una foto**)
1. En el panel de la izquierda, elige el **Esquema de colores de contenedores**: el esquema del proyecto (pedagógico, no es un estándar) o uno de los dos esquemas de la norma peruana NTP 900.058:2019 (ámbito municipal o no municipal).
2. Pulsa **Sube una foto (jpg o png)** (máximo 10 MB). Una sola foto de **un** residuo, con buena luz y sin personas. La imagen se procesa en esta sesión y no se guarda.
3. A la derecha aparecen la foto subida, el tipo de residuo, la **Confianza del modelo** y barras con las probabilidades de las clases más probables.
4. Más abajo, la barra oscura muestra el **Contenedor sugerido** (en la captura: «Negro · No aprovechable»).

**Tipos que reconoce:** batería o pila, residuo orgánico, cartón, ropa, vidrio, metal, papel, plástico, zapatos y basura general.

**Cómo interpretarlo**
- Si la confianza es baja, la app **no sugiere contenedor** y pide otra foto.
- Si detecta una posible pila o batería, avisa que es un residuo peligroso: no va a la basura común.
- La app indica si cada sugerencia sale de la norma o de un criterio del proyecto. Los colores de la norma peruana están **pendientes de contrastar con el texto oficial**.
- El modelo **no tiene una clase «ninguno»**: ante algo que no es un residuo puede responder con mucha confianza. Una foto con un montón de residuos mezclados, como la de la captura, se clasifica como «Basura general».
- Abre «¿Qué tan fiable es este resultado?» y la subpestaña **Modelo y métricas** para ver el desempeño medido y la matriz de confusión; el desempeño baja en la prueba externa.

![Imágenes: clasificar](capturas/05_imagenes_clasificar.jpg)

## 4. 🧩 Clustering

**Propósito:** ver a qué grupo de países se parece un país (o un perfil que tú introduces) según su generación y composición de residuos. Es un análisis exploratorio: describe parecidos, no causas.

Arriba de las subpestañas hay un aviso con el **Silhouette** del modelo (0.219): según una convención habitual (≤ 0.25), los grupos no están bien separados.

**Pasos** (subpestaña **Explorar**)
1. En **¿Qué quieres explorar?** elige **País del dataset** o **Perfil nuevo**.
2. *País del dataset:* elige el **País o territorio**. La app muestra su **Grupo** (Clúster), cuántos **Países en el grupo** hay, su grupo de ingreso y región, el nombre y la descripción del grupo, y una tabla que compara los valores del país con la **mediana del grupo** y la **mediana global**. Más abajo se listan los países más parecidos.
3. *Perfil nuevo:* completa **Generación (kg/hab/día)** y los porcentajes de **Orgánico, Papel y cartón, Plástico, Vidrio, Metal y Otros**. La suma de la composición no puede pasar de 100 %. La app muestra el **Grupo asignado**: el grupo cuyo centro esté más cerca.
4. La subpestaña **Mapa y grupos** muestra los países en 2D (PCA) coloreados por grupo, con una estrella en el país o perfil seleccionado, y el perfil de cada grupo.

**Cómo interpretarlo**
- La estructura de grupos es **débil y poco estable** (cambia con el preprocesamiento y con las variables usadas): son una **tipología orientativa**, no categorías naturales.
- El mapa resume 7 dimensiones en 2: dos países cercanos en el mapa pueden diferir en dimensiones que no se ven, y los grupos se solapan.
- Si el perfil está casi a igual distancia de dos grupos, la app avisa que la asignación es poco firme.
- Las políticas sugeridas para cada grupo son sugerencias, no conclusiones de los datos.

![Clustering: explorar](capturas/06_clustering_explorar.jpg)
![Clustering: mapa y grupos](capturas/07_clustering_mapa.jpg)

## 5. 📝 Resumen

**Propósito:** resumir un texto largo en español. El resumen es una ayuda para leer más rápido; no reemplaza leer el documento.

**Pasos** (subpestaña **Resumir un texto**)
1. Pega el texto en **Texto a resumir**, o sube un `.txt` de hasta 1 MB, o pulsa **Usar un texto de ejemplo**. Mínimo 20 palabras. Si subes un archivo, se usa el archivo; quítalo para usar el texto pegado.
2. Elige el **Método**: *Extractivo (TextRank)*, que copia las oraciones más importantes, o *Abstractivo (mT5 XL-Sum)*, que reescribe con un modelo (solo aparece si instalaste `requirements-abstractivo.txt`).
3. Con el extractivo, ajusta **Oraciones del resumen** (1 a 8; por defecto 3).
4. Pulsa **Resumir** y lee el **Resumen**, las cifras **Palabras del original**, **Palabras del resumen** y **Tiempo de resumen**, y los avisos.

**Cómo interpretarlo**
- El abstractivo **puede inventar o alterar datos** (nombres, cifras, quién hizo qué). Contrástalo siempre con el original; la app marca cifras y nombres del resumen que no están en el texto, como pista, no como garantía.
- La primera vez, el abstractivo descarga unos 2.3 GB; sin GPU se midieron unos 15 s para un texto de ≈ 260 palabras en el PC del equipo, más unos 30 s de calentamiento la primera vez (el tuyo puede ser distinto). El tiempo de carga del modelo se muestra aparte, debajo del resumen, y no está sumado al tiempo de resumen.
- Para textos largos se resume por bloques; ese procedimiento **no se evaluó** con ROUGE.
- La subpestaña **Evaluación y límites** muestra cómo se comparó cada método en noticias; la ventaja del abstractivo se concentra en el conjunto de noticias con el que fue entrenado.
- Con el mismo texto de ejemplo (264 palabras), el extractivo devolvió un resumen de 83 palabras casi al instante y el abstractivo uno de 18 palabras en unos 31 s: son resultados de ejemplo, no una comparación de calidad.

![Resumen: extractivo](capturas/08_resumen_extractivo.jpg)
![Resumen: abstractivo](capturas/09_resumen_abstractivo.jpg)
