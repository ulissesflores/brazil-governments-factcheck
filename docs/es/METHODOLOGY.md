# Metodología

> [!NOTE]
> Idioma canónico: inglés. El mismo documento existe en portugués (Brasil), español,
> italiano y hebreo. Todos los números de la prosa se rellenan desde `output/results.json`
> mediante `scripts/make_docs.py`, de modo que las cinco versiones no pueden discrepar. La versión en hebreo
> es una traducción automática, sin revisión humana de la presentación de derecha a izquierda.

## 1. La pregunta

Un infográfico viral ("Governos do Brasil: economia, sociedade e marcos importantes", publicado
en X el 2026-10-18 con el pie "Perguntei ao ChatGPT…" y reenviado por WhatsApp) imprime
57 números sobre ocho gobiernos brasileños. Este repositorio plantea una sola pregunta, acotada y
comprobable: **¿puede reproducirse cada número impreso a partir de datos públicos, bajo una regla fijada en código?**
No clasifica gobiernos y no afirma ni sugiere a quién se hizo el infográfico para
favorecer: la intención no puede medirse a partir de datos.

## 2. Datos y la cadena de hash de adquisición

Cada archivo descargado para este estudio se registra en un `manifest.jsonl` (uno por carpeta bajo
`data/raw/`), de solo adición (append-only), con un objeto JSON por línea que contiene `seq`, `url`, `timestamp_utc`,
`http_status`, `bytes`, `sha256` del archivo guardado y `prev_hash`.

```text
prev_hash(line 1) = sha256("")                       # the empty string
prev_hash(line i) = sha256(exact bytes of line i-1)  # LF included
```

Cambiar un solo byte de una línea antigua cambia su hash y rompe todos los `prev_hash` posteriores. La misma
idea, aplicada a todo el repositorio, produce el sello (`output/provenance.json`):

```text
h_0 = sha256("")
h_i = sha256(h_{i-1} + path_i + sha256(file_i))      # files in lexicographic order of path
chain_hash = h_n
```

La idea de enlazar registros mediante hashes criptográficos para que la historia no pueda reescribirse sin
ser detectada procede de Haber y Stornetta (1991, DOI 10.1007/bf00196791). Los archivos que son estadísticas
públicas de gobierno y lo bastante pequeños se redistribuyen; los documentos grandes de terceros (PDF,
ZIP, páginas de noticias) se conservan solo como hash más URL, y `python -m govfc.chain restore <folder>`
los descarga de nuevo y compara los bytes. Una URL activa puede servir legítimamente una versión más reciente:
una discrepancia significa "la fuente cambió o la copia fue alterada", nunca "prueba de manipulación".

Aquí la reproducibilidad se define a partir de la **instantánea sellada** (sealed snapshot), no de volver a descargar: algunos
puntos de acceso (por ejemplo, la serie `IGP12_IGPDI12` de Ipeadata) devuelven todo el historial hasta el
mes en curso, de modo que una descarga hecha el mes siguiente tiene bytes distintos.

## 3. Transcripción del infográfico

La imagen se guarda con su hash (`data/infographic/`). Cada número impreso se transcribió
a `data/infographic/infografico-transcrito.csv` con la ventana o el año impresos a su lado
(por ejemplo, "1995-2002" o "1990 (referencia)"). Una celda con dos valores ("8,4 -> 6,5")
se convierte en dos filas. Un asterisco final significa "estimaciones o datos parciales" según el propio
pie del infográfico.

## 4. Ventanas: lo que imprime el infográfico frente a los mandatos reales

Cada indicador se evalúa **sobre la ventana impresa en el infográfico**. Los mandatos
(fechas de toma de posesión y de salida, `data/curated/mandatos.csv`, con fuentes) sirven para mostrar lo que el
infográfico deja fuera y para construir ventanas que coincidan con los mandatos reales. El infográfico cubre 8 de los
13 jefes de gobierno entre 1964 y 2026 y omite el 34,3% de los meses
(257,6 de 750,1): Castelo Branco, Geisel, Figueiredo, Sarney y Collor.
Los meses son `days / 30.4375`.

## 5. Indicadores: especificación primaria y fórmulas

Para cada indicador se declara **una especificación primaria** (en `code/govfc/build_results.py`,
`ESPECIFICACAO`). Las alternativas que también se probaron se guardan al lado como *sensibilidad*
y nunca cambian el veredicto. Se informan con su recuento (`n_alternativas`), porque
probar muchas alternativas y quedarse con la más cercana infla la concordancia por azar
(comparaciones múltiples); la que cuenta es la especificación primaria.

| Indicador | Especificación primaria | Serie (responsable, código) |
|---|---|---|
| Crecimiento del PIB | media aritmética del crecimiento real anual sobre la ventana impresa | cuentas nacionales del IBGE (Instituto Brasileño de Geografía y Estadística) vía Ipeadata `SCN10_PIBG10` |
| Inflación | IPCA mensual compuesto por año calendario; media aritmética sobre la ventana | BCB (Banco Central de Brasil) SGS 433 (IPCA); sensibilidad: SGS 188 (INPC), 189 (IGP-M), 190 (IGP-DI), Ipeadata `IGP12_IGPDI12` |
| Desempleo | la serie cuya cobertura incluye toda la ventana, nunca empalmada: PME antigua (hasta 2002), PME nueva (2003-2015), PNAD Continua (desde 2012) | IBGE vía Ipeadata `PME12_TDA12`, `PAN12_TD12`; SIDRA 4562 |
| Salario mínimo | valor real, diciembre del último año de la ventana sobre diciembre del año anterior | Ipea `GAC12_SALMINRE12` |
| Pobreza | una sola serie, US$ 6,85/día (paridad de poder adquisitivo, PPA, de 2017), en el año impreso | Plataforma de Pobreza y Desigualdad (PIP) del Banco Mundial |
| Gini | una sola serie, ingreso per cápita del hogar, en el año impreso | PIP del Banco Mundial |
| Esperanza de vida | una sola edición (vintage), en el año impreso | WDI del Banco Mundial `SP.DYN.LE00.IN` (World Population Prospects de la ONU) |

**Promedios.** El infográfico dice "média anual" (promedio anual). La lectura literal es la
media aritmética de las tasas anuales, que es la especificación primaria. La media geométrica es
el mejor resumen de tasas que se componen (Fleming y Wallace 1986, DOI 10.1145/5666.5673) y se
informa como sensibilidad; las dos difieren en menos de 0,3 puntos porcentuales en todas las ventanas del
infográfico salvo en la hiperinflación (Itamar 1992-94: aritmética 1504%, geométrica 1373%).

**Por qué una fuente homogénea para los indicadores sociales.** El infográfico compara entre
gobiernos, así que la comparación solo tiene sentido dentro de un mismo método. Una primera versión del
motor tomaba el IBGE donde tenía el año y el Banco Mundial donde no; eso mezcla métodos
dentro de una misma fila y fue reemplazado (véase `CHANGELOG.md`).

## 6. La regla de veredicto

Una sola regla, en `code/govfc/verdict.py`, aplicada de forma idéntica a todas las filas. Ningún registro fecha
la regla antes de los resultados: el informe exploratorio
de la economía real ya usa las mismas dos tolerancias, y el de los indicadores sociales usa otra. Sea *impreso* el número tal como está impreso y *reproducido* el número obtenido
bajo la especificación primaria.

| Veredicto | Condición |
|---|---|
| reproduce | *reproducido* se redondea (mitad hacia arriba) a *impreso* con el número de decimales impreso |
| aproxima | en otro caso, pero a menos de 0,3 puntos porcentuales (filas en porcentaje) o a menos del 5% relativo (cualquier fila) |
| no reproduce | más lejos que eso |
| no verificado | ninguna serie oficial cubre la ventana o el año impresos |

**Limitación declarada.** Las especificaciones primarias se fijaron después de una pasada exploratoria por los
datos (el `RESULTADO.md` de cada área). Por tanto, los veredictos describen cómo se relacionan los números impresos
con los datos públicos; no son una prueba de hipótesis preinscrita. Lo que *sí* se preinscribió,
antes de descargar dato alguno, es la lista de dimensiones omitidas y la forma de informarlas
(`data/raw/preregistro/PREREGISTRATION.md`).

## 7. La dimensión monetaria

El infográfico no tiene ninguna fila monetaria. Este repositorio añade una porque la inflación medida por un
índice de precios al consumidor no es la única vía por la que la política monetaria de un gobierno llega a los hogares.

* La **base monetaria (M0)** y **M1** pueden empalmarse a lo largo de períodos largos; **M2, M3, M4** existen como series
  oficiales solo desde julio de 1988 y en **tres definiciones** (antes de 2001; la metodología
  de 2001, reconstruida por el Banco Central desde 1988 y discontinuada en junio de 2018; y la
  definición "Novo" desde diciembre de 2001). Se comparan como **razón respecto al PIB dentro de cada
  régimen**, nunca como niveles entre regímenes.
* **Cambios de moneda.** Brasil quitó ceros cinco veces entre 1967 y 1994 (el Real equivale a
  CR$ 2.750 = R$ 1,00); los niveles en el SGS están en la moneda de la época y se convierten antes de
  calcular cualquier razón.
* **Señoreaje e impuesto inflacionario.** El impuesto inflacionario es la transferencia de los tenedores de dinero
  al emisor mediante la pérdida de poder adquisitivo de la base monetaria. Usamos la fórmula mensual de
  Cysne y Coimbra-Lisboa (2004, DOI 10.1590/0101-35172004-1602, ec. 2) e informamos la transferencia
  total del impuesto inflacionario (TIT, basada en M1), porque la definición de la base monetaria cambió
  en 1980. Conceptos: Bailey (1956, DOI 10.1086/257766) y Fischer (1982, DOI 10.1086/261057).
  Nuestra implementación reproduce la Tabla 1 de los propios autores para 1947-2003 con un error absoluto medio
  de 0,18 puntos porcentuales del PIB (correlación 0,9986); el atajo anual
  `pi/(1+pi) x M0/GDP` falla en la hiperinflación (1980-1994, correlación de alrededor de -0,06) y la variación
  de la base monetaria sobre el PIB no es el impuesto inflacionario (en 1994 es el 4,9% del PIB frente al 1,0%,
  porque el Plan Real volvió a monetizar la economía).

## 8. Quiebres de método y la comparación dentro de un único método

Una serie puede mejorar solo porque cambió la forma de calcularla. Para cada serie usada aquí, el
repositorio registra (`data/curated/quebras.csv`) cada quiebre: fecha, método antiguo y nuevo, **el motivo
que da la propia fuente**, el sentido del efecto, el efecto medido donde los dos
métodos se solapan (o "sin solapamiento"), y si la fuente presenta el cambio como una mejora.
Junto a toda comparación que cruza un quiebre se muestra una comparación **dentro de un único método**
(`comparativo-metodo-constante`). Los quiebres oficiales, que afectan a cualquier comparación y no son culpa de
nadie, se mantienen aparte de las elecciones hechas por el propio infográfico, que mezclan métodos en una misma fila.

## 9. Dimensiones que el infográfico omite

La lista de dimensiones omitidas, la regla de inclusión y la regla de presentación se escribieron antes de descargar
cualquiera de esos datos (`data/raw/preregistro/PREREGISTRATION.md`), ancladas en la
Constitución de Brasil (art. 6, 215-216, 225) y en el propio texto del infográfico. Cada
indicador recogido se informa para todos los gobiernos, en ambos sentidos.

## 10. Limitaciones

1. Los veredictos dependen de la especificación primaria; las listas de sensibilidad muestran cuánto.
2. Algunas series tienen lagunas por construcción (no hay serie oficial de desempleo para 1968-73; el IPCA
   empieza en 1980; no hay PNAD para 1994).
3. Los sitios de terceros que cambiaron durante la recolección se registran por hash, no se archivan.
4. La cadena de hash prueba que un archivo no ha cambiado desde que se registró aquí; no
   prueba que la fuente tuviera razón.
5. La intención no se mide. Nada de lo que aquí se dice indica a quién pretendía favorecer el infográfico.

## 11. Fase 2: el índice compuesto

La fase 1 (secciones 1 a 10) no puntúa nada: reproduce números impresos y muestra series brutas con
sus quiebres de método. La fase 2 añade **un índice compuesto de condiciones de vida**, cuyas reglas
se escribieron y sellaron en la cadena de hash (`data/raw/preregistro/PREREGISTRATION-FASE-2.md`) antes
de calcular cualquier agregado. El índice mide las condiciones del país durante cada mandato, no el
mérito de un gobierno; la palabra "gobierno" no está en su nombre, y la causalidad queda para el lector.

* **Tres puertas.** Un ítem entra solo si (1) su dirección de lectura ("más es mejor" o "menos es
  mejor") está establecida en un artículo revisado por pares con DOI comprobado en Crossref y cuartil 1
  en el SJR; (2) no es un compuesto de terceros que ya trae pesos; (3) su concepto no está ya contado
  ("un concepto, una vez"). La literatura gris no sostiene ninguna regla.
* **Dos capas publicadas.** El núcleo consensual (N, 12 áreas) y el bloque de premisas económicas (P),
  cuyas direcciones son premisas declaradas del autor (más industria manufacturera, menos consumo del
  gobierno, más apertura comercial, menos propiedad estatal de la economía), con la literatura a favor y
  en contra citada lado a lado. El índice se publica como N y N+P; hoy 39 ítems en 13 áreas.
* **Metas congeladas.** Primero la polaridad (un ítem "menos es mejor" entra multiplicado por -1), luego una
  escala de 0 a 100 por ítem: 0 = peor y 100 = mejor valor observado en Brasil en el período base 1995-2024,
  sin recorte (un valor fuera del período base puede superar 100 o quedar por debajo de 0 y se muestra así).
* **Pesos.** El juicio declarado es importancia igual de cada área y, dentro del área, de cada ítem. El
  prerregistro ajusta luego los pesos de las áreas hasta que la importancia efectiva de cada área (la
  razón de correlación entre área e índice, Paruolo, Saisana y Saltelli 2013) sea igual, dentro de
  límites; en esta edición el ajuste no convergió dentro de los límites, así que el índice usa los pesos
  nominales iguales y lo declara, exactamente como manda el prerregistro. Escenarios publicados con el
  índice: pesos iguales, agregación geométrica y no compensatoria (Mazziotta y Pareto 2016), metas por
  percentil, último valor arrastrado y 10.000 sorteos Dirichlet de pesos de área, que dan la banda
  del 5 % al 95 % del cierre de cada mandato y la fracción de sorteos en que cada mandato conserva su posición.
* **Quiebres y lagunas.** Un quiebre de método solo se encadena mediante una superposición medida
  (diferencia media para tasas y proporciones, razón media para niveles, con el efecto impreso en el
  ítem); sin superposición se conserva la base más larga y el ítem simplemente se detiene. Sin imputación:
  un ítem ausente sale de la media del área ese año, y el índice no se calcula para un año con menos del
  70 % de los ítems del núcleo.
* **Frecuencia.** Índice anual desde 1995 y mensual desde enero de 1996 (enmienda 06), con vela por año
  (apertura = diciembre anterior, cierre = diciembre) y vela por mandato (apertura = año anterior a la
  toma de posesión, cierre = último año del mandato; FHC abre en 1995 porque no existe 1994).
* **Cierre del índice del núcleo (N) por mandato, tal como se publica:** FHC 33,6, Lula 1-2 75,4,
  Dilma 57,5, Temer 58,8, Bolsonaro 63,9, Lula 3 83,0. El centro de la tabla no
  se separa bajo los sorteos de pesos; la primera y la última posición sí. Esto es descripción de
  condiciones, con tendencias seculares (esperanza de vida, escolaridad) que empujan hacia arriba todo mandato posterior.

Decisiones de implementación registradas después del sello, que no son enmiendas: el ítem `v2clstown`
de V-Dem entra con la escala tal como la define el codebook (un valor mayor significa menos propiedad
estatal), de modo que la premisa sellada se preserva; las premisas económicas forman un área propia en
N+P; las razones sobre el PIB usan el denominador a precios de mercado.

## 12. Enmiendas fechadas al prerregistro

El prerregistro original nunca se reescribe. Cada cambio es una enmienda fechada, sellada en la misma
cadena de hash; algunas se escribieron después de mirar datos o resultados y lo declaran, entre ellas 08, 13 y 14 (15 hasta ahora, en
`data/raw/preregistro/`): 01, los grupos de comparación ("el mundo": mundo, América Latina y el Caribe,
renta media-alta y siete países latinoamericanos, una fuente por indicador), la dinámica descriptiva
dentro de cada mandato y los semáforos de confianza del dato; 02, la vista en velas, la ventana pre-Real
y la regla por año; 03, moneda, fiscal, tributos, burocracia, Estado, la "alcancía" (R$ 100 mil de
diciembre de 1994 seguidos en el tiempo), precios de productos en horas de trabajo y la vista de terminal;
04, velas anuales en tasa, nunca en un nivel que solo sube; 05, una página con dos niveles, la celda
"inicio -> fin" y las correcciones de datos de la revisión de 2026-10-20; 06, el índice mensual; 07, 08,
09 y 10, la capa de literatura (sección 14); 11, los cinco ítems del índice que se detienen en 2014-2015 quedan
como están, nunca prolongados; 12, cuatro episodios institucionales en la capa de literatura (independencia del
banco central, reglas fiscales como clase, libertad de prensa, independencia judicial), ronda 11; 13, la libertad
de expresión y de prensa del V-Dem entra en el terminal como contexto y no puntúa, porque fue elegida después de
la publicación del índice (declarado post hoc). Parámetros elegidos después de la enmienda 05 y declarados
aquí: un valor de inicio o de fin puede apartarse del límite del mandato como máximo 13 meses en series
subanuales y 35 meses en series anuales (la PNAD omitió 1994, 2000 y 2010, y el Saeb es bienal); el
mandato en curso termina en el último valor publicado, con su fecha impresa; cuando dos bases cubren un
mandato, la de menor retraso total es la principal; si no, la celda dice "sin base única" y muestra el
valor en cada base.

## 13. Lectura por mandato y el terminal

La pregunta "¿el gobierno fue bueno o malo?" se responde solo por descripción, en tres capas separadas
que la página muestra lado a lado y nunca suma: (1) el índice y los ítems que más se movieron dentro de
la ventana de la vela del mandato, en puntos de 0 a 100 dentro de las metas; (2) Brasil menos América
Latina y el Caribe en la misma serie de la misma fuente, en el año anterior a la toma de posesión y en el
último año del mandato; (3) la cuadrícula de todos los indicadores, "inicio -> fin" en una base homogénea
por celda. Un agregado exploratorio "contra la tendencia" se calculó y se descartó, porque no estaba
prerregistrado y la tendencia incluía los años del propio mandato. El terminal lleva 103
indicadores en 19 dominios; una serie con dos bases se dibuja como dos líneas y nunca se lee a
través del quiebre.

## 14. La capa de literatura

La única capa que habla de causas lo hace en palabras de los autores de estudios revisados por pares,
bajo un protocolo de búsqueda sellado antes de buscar (enmienda 07, modificada por 08, 09, 10 y 12). Para
cada episodio declarado (Plan Real, metas de inflación, Bolsa Família, crisis de 2008, recesión de
2014-16, reformas laboral y de pensiones, fiscalización de la deforestación, deuda externa y reservas,
entre otros; 27 episodios), dos consultas cortas (inglés y portugués) van a OpenAlex, y toda
obra devuelta se lista con su estado y el motivo de exclusión. Una obra se incluye solo si (a) tiene DOI;
(b) su revista es cuartil 1 en la edición 2024 del SJR; (c) Brasil aparece en el título o en el resumen;
(d) un diseño de identificación de una lista cerrada se nombra en el resumen (diferencias en diferencias,
discontinuidad, variables instrumentales, control sintético, aleatorizado, experimento natural, estudio
de eventos, puntaje de propensión, modelo estructural o de equilibrio general, entre otros, casados en
límite de palabra); (e) Crossref la registra como artículo de revista. Se citan hasta dos frases de
resultado del resumen. No hay nota, suma ni veredicto; el conteo por mandato refleja los años
transcurridos y los episodios declarados, nunca la calidad del gobierno ni el sentido de los resultados.

Cinco rondas están publicadas con sus números, y la elección de consultas entre rondas miró solo cuántos
trabajos devolvió cada llamada, nunca qué artículos aparecieron: la ronda 07 (búsqueda en texto completo
ordenada por citas, tope 40) devolvió 1.329 trabajos e incluyó 7; la ronda 08 (título y
resumen, por relevancia, tope 100) devolvió 532 e incluyó 14; la ronda 09 (consultas
cortas, tope 200) devolvió 5.457 e incluyó 36; la ronda 10 (el bruto de la ronda 09 más tres
episodios sobre deuda externa, reservas y deuda pública) devolvió 6.497 e incluyó 38; la
ronda 11 (enmienda 12: el mismo bruto más cuatro episodios institucionales, con la hipótesis del editor de que la
autonomía del banco central y los límites de gasto "impiden empeorar" registrada en la enmienda y nunca afirmada
por la página) devolvió 7.487 e incluyó 43; para independencia judicial no pasó ningún estudio.
La página muestra la última ronda. Limitaciones declaradas: muchas revistas brasileñas están fuera del SJR o
publican sin DOI; un diseño casado por palabra admite obras que solo lo mencionan (un perfil de cohorte,
un obituario, un llamado a la acción), que quedan listadas porque quitarlas a mano sería un juicio; varios
episodios tienen ausencia declarada, incluido el de la deuda externa.

## 15. Deuda externa y el costo de cargar la deuda pública

La dimensión "posición externa" del prerregistro original nombra la deuda externa, de modo que esta es
una capa descriptiva de la fase 1 (colección `data/raw/externo-fase3/`), con todo código de serie tomado
de la Nota Explicativa del propio Banco Central del 24 de febrero de 2026, que los nombra uno por uno. El
Banco Central publica dos conceptos de deuda externa bruta, mostrados como dos líneas rotuladas que nunca
se suman ni se empalman: el concepto restringido (préstamos, títulos emitidos en el exterior y crédito
comercial, SGS 3684, trimestral desde 1972), que es el de los titulares, y el concepto BPM6 (el
restringido más las operaciones intercompañía y los títulos del mercado doméstico en poder de no
residentes, SGS 25563, desde 2002), que el Banco Central llama "la deuda externa brasileña". En 2026-06
estaban en US$ 407,1 mil millones y US$ 869,5 mil millones. Tres razones que el Banco
Central discontinuó en febrero de 2026 se muestran tal como se publicaron y nunca se prolongan: deuda
externa bruta sobre el PIB (SGS 11407), **deuda externa neta sobre el PIB (SGS 11409)** y la parte del
sector público (SGS 11408); la posición de inversión internacional neta sobre el PIB (SGS 12506) completa el conjunto.

El concepto neto importa para un titular de octubre de 2026 que decía que Brasil "volvió a ser deudor".
La definición del propio Banco Central resta de la deuda bruta restringida no solo las reservas, sino
también los créditos brasileños en el exterior y los activos de los bancos comerciales en el exterior
(US$ 36,6 mil millones en 2025-12, según la Tabla 31 de la Nota de enero de 2026). El nivel
de esa deuda externa neta sigue publicado (SGS 3685, trimestral desde 1987) y se muestra tal como está:
US$ 5,1 mil millones en 2026-06, el primer valor positivo desde 2007-09. Lo que
los titulares llamaron "reservas de US$ 402 mil millones" es el conjunto de activos que el Banco Central
resta, no las reservas en concepto de caja. La serie coincide con la Tabla 31 en todos los trimestres en
que ambas existen; diciembre de 2025, que la Nota traía como estimación de US$ -17,2 mil millones,
aparece revisado a US$ -8,7 mil millones. La razón sobre el PIB (SGS 11409) fue descontinuada y
no se prolonga; la última oficial era -0,9 % del PIB en 2025-09. La página dibuja deuda
bruta y reservas juntas y declara que su diferencia no es la deuda externa neta. **Fe de erratas
(2026-10-24).** La primera versión de esta sección afirmaba que no había valor oficial de 2026 en ningún
concepto y que el titular calculaba "bruta menos reservas"; ambas afirmaciones estaban equivocadas, y la
corrección está registrada en el CHANGELOG. El costo de cargar la deuda pública entra por los intereses nominales y el
resultado nominal del sector público consolidado en 12 meses como proporción del PIB (BCB, NFSP), junto a
la deuda pública bruta y neta ya mostradas. La comparación mundial usa un tercer concepto, el stock de
deuda externa sobre el ingreso nacional bruto del Banco Mundial, solo para Brasil y el grupo de renta
media-alta, porque esa fuente no tiene agregado para el mundo ni para América Latina y no cubre ningún
país de renta alta.

## 16. Limitaciones de las fases 2 y 3

1. Los componentes del índice se habían visto antes de sellar las reglas de la fase 2 (la cuadrícula por
   mandato ya estaba publicada); lo que el sello protege es la lista, las direcciones, las metas, los
   pesos y la agregación, fijados antes de calcular el agregado y aplicados por igual a todo mandato.
2. Cinco ítems del índice se detienen en 2014-2015 porque la PNAD Contínua no se superpone con la PNAD y
   el prerregistro prohíbe encadenar sin superposición; los mandatos posteriores se leen con menos ítems,
   y la cobertura lo dice.
3. El filtro de literatura es severo y mecánico; mide lo que revistas Q1 con diseño nombrado publicaron
   sobre Brasil, no lo que se sabe.
4. El ajuste de pesos por importancia efectiva no convergió; los pesos nominales iguales son el valor por
   defecto declarado, y la importancia realmente ejercida por cada área se publica, no se corrige.

## 17. Referencias

* Atkinson, A. B. (1970). On the measurement of inequality. *Journal of Economic Theory* 2(3),
  244-263. DOI 10.1016/0022-0531(70)90039-6
* Bailey, M. J. (1956). The welfare cost of inflationary finance. *Journal of Political Economy*
  64(2), 93-110. DOI 10.1086/257766
* Cysne, R. P.; Coimbra-Lisboa, P. C. (2004). Imposto inflacionário e transferências
  inflacionárias no Brasil: 1947-2003. *Revista de Economia Política* 24(4), 632-637.
  DOI 10.1590/0101-35172004-1602
* Fischer, S. (1982). Seigniorage and the case for a national money. *Journal of Political
  Economy* 90(2), 295-313. DOI 10.1086/261057
* Fleming, P. J.; Wallace, J. J. (1986). How not to lie with statistics: the correct way to
  summarize benchmark results. *Communications of the ACM* 29(3), 218-221.
  DOI 10.1145/5666.5673
* Haber, S.; Stornetta, W. S. (1991). How to time-stamp a digital document. *Journal of
  Cryptology* 3, 99-111. DOI 10.1007/bf00196791
* Barrionuevo, A. (2015). A formação distorcida de preços administrados na experiência
  brasileira recente. *Revista de Economia Política* 35(3), 475-491.
  DOI 10.1590/0101-31572015v35n03a06
* Peng, R. D. (2011). Reproducible research in computational science. *Science* 334(6060),
  1226-1227. DOI 10.1126/science.1213847
* Wilkinson, M. D. et al. (2016). The FAIR Guiding Principles for scientific data management and
  stewardship. *Scientific Data* 3, 160018. DOI 10.1038/sdata.2016.18

Referencias de método y de dirección de la fase 2 (29 artículos, todos cuartil 1 en el SJR,
cada registro de Crossref guardado con su hash en `data/raw/referencias-fase2/`):

* Arcand, J. L.; Berkes, E.; Panizza, U. (2015). Too much finance? *Journal of Economic Growth*. DOI 10.1007/s10887-015-9115-2
* Assunção, J.; Gandour, C.; Rocha, R. (2023). DETER-ing deforestation in the Amazon. *American Economic Journal: Applied Economics*. DOI 10.1257/app.20200196
* Becker, W.; Saisana, M.; Paruolo, P.; Vandecasteele, I. (2017). Weights and importance in composite indicators. *Ecological Indicators*. DOI 10.1016/j.ecolind.2017.03.056
* Bergh, A.; Henrekson, M. (2011). Government size and growth: a survey. *Journal of Economic Surveys*. DOI 10.1111/j.1467-6419.2011.00697.x
* Blanchflower, D. G.; Bell, D. N. F.; Montagnoli, A.; Moro, M. (2014). The happiness trade-off between unemployment and inflation. *Journal of Money, Credit and Banking*. DOI 10.1111/jmcb.12154
* Böhringer, C.; Jochem, P. E. P. (2007). Measuring the immeasurable: a survey of sustainability indices. *Ecological Economics*. DOI 10.1016/j.ecolecon.2007.03.008
* Coppedge, M. et al. (2011). Conceptualizing and measuring democracy: a new approach. *Perspectives on Politics*. DOI 10.1017/s1537592711000880
* Decancq, K.; Lugo, M. A. (2013). Weights in multidimensional indices of wellbeing: an overview. *Econometric Reviews*. DOI 10.1080/07474938.2012.690641
* Di Tella, R.; MacCulloch, R. J.; Oswald, A. J. (2001). Preferences over inflation and unemployment. *American Economic Review*. DOI 10.1257/aer.91.1.335
* Fleurbaey, M. (2009). Beyond GDP: the quest for a measure of social welfare. *Journal of Economic Literature*. DOI 10.1257/jel.47.4.1029
* Frankel, J. A.; Romer, D. (1999). Does trade cause growth? *American Economic Review*. DOI 10.1257/aer.89.3.379
* Greco, S.; Ishizaka, A.; Tasiou, M.; Torrisi, G. (2019). On the methodological framework of composite indices. *Social Indicators Research*. DOI 10.1007/s11205-017-1832-9
* Hansen, M. C. et al. (2013). High-resolution global maps of 21st-century forest cover change. *Science*. DOI 10.1126/science.1244693
* Hidalgo, C. A.; Hausmann, R. (2009). The building blocks of economic complexity. *Proceedings of the National Academy of Sciences*. DOI 10.1073/pnas.0900943106
* Klugman, J.; Rodríguez, F.; Choi, H.-J. (2011). The HDI 2010: new controversies, old critiques. *Journal of Economic Inequality*. DOI 10.1007/s10888-011-9178-z
* Lovejoy, T. E.; Nobre, C. (2018). Amazon tipping point. *Science Advances*. DOI 10.1126/sciadv.aat2340
* Marquardt, K. L.; Pemstein, D. (2018). IRT models for expert-coded panel data. *Political Analysis*. DOI 10.1017/pan.2018.28
* Mazziotta, M.; Pareto, A. (2016). On a generalized non-compensatory composite index. *Social Indicators Research*. DOI 10.1007/s11205-015-0998-2
* McMann, K. et al. (2020). Why low levels of democracy promote corruption and high levels diminish it. *Political Research Quarterly*. DOI 10.1177/1065912919862054
* McMann, K. et al. (2022). Assessing data quality: an approach and an application. *Political Analysis*. DOI 10.1017/pan.2021.27
* Mian, A.; Sufi, A.; Verner, E. (2017). Household debt and business cycles worldwide. *Quarterly Journal of Economics*. DOI 10.1093/qje/qjx017
* Nepstad, D. et al. (2014). Slowing Amazon deforestation through public policy. *Science*. DOI 10.1126/science.1248525
* Paruolo, P.; Saisana, M.; Saltelli, A. (2013). Ratings and rankings: voodoo or science? *Journal of the Royal Statistical Society, Series A*. DOI 10.1111/j.1467-985x.2012.01059.x
* Ravallion, M. (2012). Mashup indices of development. *World Bank Research Observer*. DOI 10.1093/wbro/lkr009
* Ravallion, M. (2012). Troubling tradeoffs in the Human Development Index. *Journal of Development Economics*. DOI 10.1016/j.jdeveco.2012.01.003
* Rodríguez, F.; Rodrik, D. (2000). Trade policy and economic growth: a skeptic's guide. *NBER Macroeconomics Annual*. DOI 10.1086/654419
* Rodrik, D. (2016). Premature deindustrialization. *Journal of Economic Growth*. DOI 10.1007/s10887-015-9122-3
* Saisana, M.; Saltelli, A.; Tarantola, S. (2005). Uncertainty and sensitivity analysis techniques as tools for the quality assessment of composite indicators. *Journal of the Royal Statistical Society, Series A*. DOI 10.1111/j.1467-985x.2005.00350.x
* Wacziarg, R.; Welch, K. H. (2008). Trade liberalization and growth: new evidence. *World Bank Economic Review*. DOI 10.1093/wber/lhn007

Las referencias de dirección de cada ítem del índice y las de método del terminal (135 entradas,
cada una con su DOI) están en `docs/references-q1.bib`. Cada DOI se comprobó contra el registro de
Crossref, guardado con su hash en `data/raw/referencias/` y `data/raw/referencias-fase2/`.
