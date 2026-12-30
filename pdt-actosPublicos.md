# Prompt para verificcion 

Analice profundamente el proyecto, para verificar que se respeta el patron DRY y en busqueda de posibles optimizaciones al ptoyecto en general

# Prompt de cierre

Documente todo lo relevante y lo que pudiera llegar a ser util de esta sesion. Pushee a remoto y cierre acá, voy a limpiar contexto.


# Pausa, limpieza de contexto y continuacion

Busque un momento para hacer una pausa y cerrar sesión. Voy a limpiar el contexto, ha crecido mucho.
Digame como indicarle de forma corta que debe continuar desde donde quedó.


# 1. Auditoría puntual (la más común):

«Auditá el diseño de software del proyecto en modo lectura: SOLID/GRASP, acoplamiento entre módulos, manejo de errores, nombrado, complejidad y testabilidad. Hallazgos ordenados por impacto con evidencia path:línea y corrección propuesta, sin modificar código.»


# 2. Auditoría con plan de corrección (recomendada para tu proyecto):

«Auditá el diseño de software (principios SOLID/GRASP, arquitectura y acoplamiento, manejo de errores, testabilidad, consistencia). Entregá hallazgos ordenados por  impacto con evidencia y, para cada uno, indicá si conviene implementarlo, descartarlo con justificación o solo documentarlo — igual que las rondas DRY anteriores. Sin tocar código hasta que confirme etapas.»


# Aceptacion de implementacion por partes.

Implemente por etapas, con pausas entre ellas e indique lo realizado en esa etapa y lo que va a realizar en la siguiente.
Realice todo todo lo posible en subagentes para preservar el contexto principal.


Deme una fusion de plan de mejoras y tareas pendientes ordenadas segun el orden mas recomendado.
Arme un plan para ser ejecutado en etapas, al finalizar cada etapa indique lo realizado y que va a realizar en la siguiente etapa.










-----------------------------------------------------------------------------------------------------------------------

Está bien el cuadro y guardarlo en archivo.
Una ligera correccion. Las sesiones deben tener los datos en orden cronológico por dia de la semana, y a igual dia por horario.
Por ejemplo el grupo 9026+9029 la sesion debe ser
LUN 18:30-19:05 + LUN 19:40-20:15 + MAR 19:40-20:15 + MAR 21:40-22:15 


Necesito ajustar el tiempo no productivo.
Para el grupo 9026+9030
En las sesiones, el dia lunes tengo tiempo muerto de 19:05 a 21:hs que totalizan 115min pero solo refleja 30min.
Debo modificar el traslado, que queda incluido en tiempo muerto.
consulte cualquier duda antes de procesar.


Vamos por partes que hay muchas cosas nuevas por definir y/o añadir a las especificaciones.
curso 3455 El nombre de día no debe estar dentro de la celda del horario, es una redundancia innecesaria.
curso 3442 si no figuran minutos asumir horas redondas, con minuto en 00


Cuando se cambia de archivo origen, la restriccion de escuelas sigue presente, pero la restriccion de dias y horarios inicia de cero, sin restricciones. Es que solo si cambio de domicilio, las escuelas lejanas seguiran siendolo, en cambio los horarios son mucho mas dinámicos por diversas cuestiones.
1. Errores / inconsistencias de carga (los corrijo con lo pactado, salvo que digas lo contrario)
De acuerdo con la correccion propuesta.
2. Diferencias estructurales respecto de C3Z (no errores, pero cambian el análisis)
Si. el conjunto es mucho mas heterogeneo, como le había contado antes, aqui hay mas cantidad y tambien mas combinaciones.
3. Observaciones inconsistentes — necesito tu criterio
Las modalidades no influyen, es solo informativo, solo las observaciones de posible cierre, que hacen que sean comodines a utilizar solo si son estrictamente necesarios.
El traslado de 30 min siempre está vigente, salvo que en algun momento indique alguna particularidad.
realice cualquier pregunta que surja antes de procesar.

Excluya las siguientes escuelas.
0071MS0036
0071MS0040
0071MS0056
0071MS0058
0071MS0065
0071MS0072
0071MS0083
antes de continuar deme listado de escuela y direccion de las que todavia quedan vigentes

actualice las especificciones y la documentacion
documente las escuelas excluidas

Horarios ocupados, tomados con otras asignaturas. No importa cuales, lo importante es que son horarios ocupados. Debe contabilizar el traslado el traslado.
Lunes de 8.30 a 12.30
Martes de 9.30 a 15.00
Miercoles de 7.15 a 10.15
Miercoles de 17.30 a 21.30
Jueves de 17.30 a 21.30
Viernes de 7.40 a 10.40
Viernes de 16.00 a 18.00

Agregue a escuelas excluidas a nivel general.
0071MS0033
0071MS0054
0071MS0064
0071MS0080
0071MS0082
0071MS0084

Agregue a escuelas excluidas a nivel general.
0071MS0028
0071MS0073

Agregue a escuelas excluidas a nivel general.
MS0038
MS0043
MS0059
MS0062
MS0077

Agregue a escuelas excluidas a nivel general.
MS0008
MS0015


Consulta.
Creo que primero debería detallar el tiempo ocupado.
Por ejemplo los viernes de 16 a 18 es en la escuela MS0004 que hoy si hubiera un curso en la misma escuela que finalice 16hs quedaría excluido porque no se conoce como están ocupados esos horarios.
Le parece que le pase detalles? eso elimina en algunos pocos casos la suposicion de un traslado que hoy no es posible, solo se suponen traslados.

Estes es el detalle de mi tiempo ocupado, guardelo en archivo, suele cambiar pero poco en el tiempo.
Antes de procesar sonsulte dudas o inconsistencias para ajustarlo
vie 16:00-18:00 MS0004
lun 08:30-12:30 MS0005
mar 09:30-12:30 MS0005
vie 07:40-10:40 MS0005
mie 17:30-21:30 MT0003
jue 17:30-21:30 MT0003
mie 07:15-10:15 MS0009
mar 13:00-15:00 MT0003

0071DM0466

Agregue a escuelas excluidas a nivel general.
0071MS0027
0071MS0050


Lleve los cambios a main.
genere una nueva rama para trabajar.
esta ultima rama no la borre, queda de resguardo, luego depuraremos ramas, mejor tener copias de seguridad.


Ahora vamos a simplificar una tarea de limpieza de dato que realizaba previamente de forma manual.
el arcivo origen manual lo he renombrado a DD-Secundaria-2026-ant.xlsx, solo como referencia, si necesita consultarse.
el nuevo archivo origen está en bruto como me llega, ese formato será de ahora en adelante los archivos de entrada de datos.
analicelo para realizar la limpieza automaticamente.
antes de proceder realice todas las consultas que necesite para evitar ambiguedades o resolver dudas.


no llego a comprenderlo del todo.
En el momento de la eleccion solo podré tener un excel, tal vez solo un google sheet.
Con lo cual necesito poder tener toda la logica en un archivo excel. Uno por cada materia


Ayudeme a evaluar una alternativa para el acto de seleccion de cursos, que considero mas sencilla y necesito que me diga pros y contras.
En la propia planilla que hoy es de combinaciones.
agregue una primer columna, que luego contendrá la marca de curso tomado antes que yo.
luego coloque los mismos datos que hoy son cursos elegibles unicos, eso pasaría a ser como un cabecera de planilla y eso cursos unicos ya no se necesitan al final del archivo.
Luego van los mismos datos que hoy tiene la planilla de combinaciones.
-
la logica de la propia planilla debe ser.
si en la primera parte, donde estan los cursos unicos la primer columna deja de estar vacía porque le coloco una marca (cualquier caracter para hacerlo mas sencillo)
en la segunda parte, las de combianciones, todas aquellas combianciones que incluyan curso seleccionados, ya no se muestran, o como alternativa, al menos que se coloreen de otra forma.
-
así en una simple planilla excel, planificada de antemano, me ayuda a ir excluyendo opciones de forma rápida y fácil. ya que cada curso excluido solo achica las opciones posibles.
antes procesar consulte cualquier ambiguedad o dato faltante.


En la segunda parte de la planilla, donde están las combinaciones.
Si la columna agregada, la primera, se marca de forma lo mas visible posible, cuando esa fila contiene al menos un curso de los seleccionados en la primera parte?
de esa forma se podría realizar solo con funciones propias de una planilla de calculo como find o similares.
Y no se necesita recurrir a autofiltros ni macros, logica compliacada para una planilla complementaria, que solo sirve una vez. 
Al ser una planilla importante, considero que ser agil y sencilla es mas importante que ser detallada, solo marcar lo que se necesita excluir.


Las pruebas rapidas indican que la planilla funciona bien.
solo un pequeño ajuste.
que la columna para indicar que está tomado ese curso sea la primer columna. desplazando todo el conjunto de la primera parte, una columna hacia la derecha.


Ahora tiene 2 documentos origen, en el futuro habrá mas.
necesito que lo consolide en un solo archivo excel, ya limpio y normalizado, lo utilizaré como una verificacion manual en casos muy puntuales.
Los archivos origen son DD-Adultos-2026.xlsx y DD-Secundaria-2026.xlsx, donde pertenecen a las ramas Adultos y Secundaria respectivamente.
Ese es un campo que debe contener el archivo consolidado, porque puede haber asignaturas que tengan el mismo codigo, pero si pertenecen a otra rama se realizan en otro día por separado.
El orden de las columnas del archivo excel consolidado debe ser por id creciente, no debería haber numeros repetidos.
De ahora en adelante, al solicitar que se evalue para una determinada asignatura, si en el consolidado existe para mas de una rama se debe solicitar que se indique para cual de ellas, porque son excluyentes.


Agregue a escuelas excluidas a nivel general.
DM0455
DM0457

Escuelas que funcionan en el mismo edificio, no necesitan tiempo de traslado.
DM0465-DM0459-MS0005
MS0001-DM0456
DM0466-MS0016

Están muy cerca, con 10 minutos de traslado sobra tiempo
MS0075-MS0006
DM0456-MS0025
MS0013-MS0005
MT0004-MS0005
MT0004-MS0001
MS0046-MS0048
MS0045-MS0048

Verifique que las escuelas que funcionan en el mismo edificio tienen la misma relacion de cercania con otras formando combinación.

JORIZA, [14/12/2026 15:21]
https://joriza.github.io/llm-wiki/python-practico/resumen-programar-bien-pep8-linters-formatters-y-git-hooks.html


NTI — 6 elegibles, 27 escuelas, 15 tras exclusiones, 39 cursos - 47 combinaciones (de 1: 6, de 2: 14, de 3: 16, de 4: 9, de 5: 2)
Cursos elegibles (DD-NTI) escribir la marca (cualquier caracter) en la columna Tomado; abajo las combinaciones que la incluyen quedan rotuladas TOMADO


(DD-NTI) 6 elegibles, 27/15 escuelas, 39 cursos - 47 combinaciones (de 5: 2, de 4: 9, de 3: 16, de 2: 14)
Escribir la marca (cualquier caracter) en la columna Tomado; abajo las combinaciones que la incluyen quedan rotuladas TOMADO


Necesito hacer una simulacion con distitas variantes, pero solo para esta ejecucion, no son permanentes.
Genere el archivo de salida con un nombre distinto.
Recalcule NTI con el archivo de entrada llamado DD-Secundaria-2026_simu.xlsx
El archivo de salida tambien debe tener un nombre distinto.
Los cursos con dato en la columna cuil significa que ese curso ya no está disponible


Que bueno que puedas procesar los datos directamente de la publicacion web.
Los nombres de mantienen.
Si puedes leer el nombre del documento, que es: 5️⃣ Secundaria - Vacantes Destino Definitivo 2027
Tiene la palabra secundaria y el prefijo DD sale de las palabras Destino Definitivo.
Como tambien figura el año se podria agregar un prefijo de todo lo definido 27 que sale de los 2 ultimos digitos del año.
Recuerde en memoria permanente ambos formatos de entrada, porque puede pasar que no esté disponible el archivo online y se deba procesar con la copia local que disponga.


Consulta.
Yo pensé que descargaba los datos y luego precesaba de las copias locales.
si no es así, por que ha generado estos archivos locales?
Y despues de todo, para procesar mas de una asignatura, en una misma ejecucion, no sería mas eficiente?
Lo mas pronto que cambian los datos es cada 24hs, teniendo ese recaudo, si no ha pasado un tiempo prudencial desde la ultima verificacion en la web, utilizar los datos locales hace que el proceso sea mas rápido, sobretodo si se guardan los datos luego de la limpieza.


Una aclaración.
Aunque en general tiene ambos datos para considerar un curso ocupado.
Si la columna cuil o la columna docente designado tiene datos, con una de ellas es suficiente para considerarlo ocupado.
por favor luego de culminar estas tareas, verifique en las 3 ramas, si se produce que solo una de las 2 celdas tiene datos, lo normal es que sean 2, pero he encontrado erroes


Hay un cambio en mi disponibilidad horaria.
He tomado los cursos 9033 y 9035 de Adultos, con lo cual ahora pasan a conformar mi horario ocupado.
Actualiza de forma permanente mi nueva disponibilidad, aviso si cambia.
Lista mis nuevos horarios ocupados.


Consulta. hay otro tipo de datos que estén duplicados en el proyecto, que puedan provocar divergencias, como ha sucedido con los horarios ocupados?


Recuerdas que con mis horarios ocupados se había creado un archivo excel, por ejemplo para turnos médicos?
ese archivo está actualizado?
cual el el full path de ese archivo?


Genere cada 30 min y que cada cursor tenga el grupo de celdas con "Agrupar y centrar" y que esté alineado entre superior e inferior, con el texto en una sola celda en el centro de cada bloque.

Consulta. que es comprensión con walrus


Ahora que hay datos de origen para 3 ramas.
Dame el total por asignatura de mayor a menor, si están mas de una rama, dame el total con indicacion sintetica de cuantos en cada rama.
Si guardas un consolidado actualizado, me parace que de allí sale facilmente.


Calcule las distancias en linea recta, es un primer paso para poder proporcionar distancias, es un servicio gratuito y se obtienen datos una sola vez.
El mismo enlace para mi domicilio es:
https://www.google.com/maps/@-34.7034304,-58.7184234,15.58z?entry=ttu&g_ep=EgoyMDI2MTIxMy4wIKXMDSoASAFQAw%3D%3D
De las escuelas que no tengan coordenadas, se las puedo aportar, como es un trabajo manual, pidamelas a medida que se necesiten por ser cursos elegibles.
Comience verificando solo con las asignaturas C3Z, NTI e IAF
Por favor guarde ese datos en un solo lugar para respetar principio DRY.
Para tener una distancia numerica de mi domicilio, refleje el tiempo estimado de traslado en la primera parte de la columna del excel, donde hay dato de cada cursos elegible y evalue donde reflejar el tiempo de traslado en la planilla excel.


ms0001
https://www.google.com/maps/place/Maestro+Gonzalez+J.+7,+B1722+Merlo,+Provincia+de+Buenos+Aires/@-34.6736589,-58.7285094,17z/data=!3m1!4b1!4m6!3m5!1s0x95bcbff7b0e4ce8f:0xbeb46f04038e1034!8m2!3d-34.6736634!4d-58.7236385!16s%2Fg%2F11d_9rpfmm?entry=ttu&g_ep=EgoyMDI2MTIxMy4wIKXMDSoASAFQAw%3D%3D

ms0046
https://www.google.com/maps/place/Bariloche+Y+Torrent/@-34.6958854,-58.7318378,15z/data=!4m10!1m2!2m1!1storrent+y+bariloche!3m6!1s0x95bcc022beae3f97:0xe69d591c29f26355!8m2!3d-34.69723!4d-58.72702!15sChN0b3JyZW50IHkgYmFyaWxvY2hlkgEIYnVzX3N0b3DgAQA!16s%2Fg%2F11w59ts2kv?entry=ttu&g_ep=EgoyMDI2MTIxMy4wIKXMDSoASAFQAw%3D%3D

ms0048
https://www.google.com/maps/place/Cnel.+Pagola+795,+B1721KBK+Merlo,+Provincia+de+Buenos+Aires/@-34.6967028,-58.7194092,17z/data=!3m1!4b1!4m6!3m5!1s0x95bcc03f1b9c6de9:0xa8c89dd7b0114fa0!8m2!3d-34.6967072!4d-58.7168343!16s%2Fg%2F11h6d71d6k?entry=ttu&g_ep=EgoyMDI2MTIxMy4wIKXMDSoASAFQAw%3D%3D


Hay algo que no me cierra con las distancias, aunque sean tomadas en linea recta.
DM0461 está al menos al triple de distancia que de DM0458 que de MS0041


Titular: el lugar dentro del sistema es mío, si me reemplazan deben reubicarme, el pago de esas horas no lo pierdo, como mucho me cambiarán de lugar.
Provisional: En escuelas de rama tecnica puede durar varios años. En las otras ramas a fin de año pueden desplazarme, y perder ese lugar de trabajo.
Suplencia: Son lugares por tiempo fijo, aunque aveces es por largo período, incluso mas largo que los provisionales de escuelas no tecnicas. En este caso los cursos tomados en MS0005 y MS0009 son suplencias de larga duracion.

Le paso situaciones de los otros cursos. Los de MT0003 son provisionales y el curso de MS0004 tambien es provisional.


Bandas de distancia al domicilio: verde / ámbar / rojo (montos a definir al especificar).
Las bandas serían 3, 5 y 7 km
de no ser así modificarlas creo que es barato.


¿Confirmo y escribo todo el paquete en reglas.md como sección piloto (filosofía, 4 factores con jerarquía, órdenes 1 y 2, reemplazo de débiles, bandas 3/5/7, radio 1.550m, tablero de situaciones de revista)? Sin tocar el pipeline.

Las bandas, me han aclarado algunas situaciones, que no veía facilmente "a ojo", pero me encuentro con otra condicion que no es facil de colocar en numeros, la accesibilidad desde mi domicilio no es igual hacia todos lados a la redonda. Si pondero distancia y accesibilidad.
Por ejemplo DM0458 debería ser Ambar.
pero MS0071 y MS0082 deberían ser Rojo.
Pero MS0006 que está en una zona que normalmente colocaría en rojo, debe ser ambar, porque está lo suficientemente cerca, para compensar su mediana accesibilidad.


Para las escuelas excluidas manualmente se migran a bandas.
Y las que no tienen coordenadas, quedan excluidas, hasta que tengan coordenadas o hasta que las excluya manualmente otra vez.
Luego de esos cambios la exclusion manual pasa a tener un punto cero de exclusion.

Me gusta que no haya escuelas excluidas por defecto, depende de otras condiciones.

Me gusta que cada cada excluida pasa a ser clasificada por su banda base.
Consulta. Que diferencia tienen en el tratamiento las de 5 a 7 km de las de mas de 7km

F. El edificio hereda la situacion de revista mas fuerte del curso tomado en ese edificio, que es transitivos desde el o los cursos tomados. Sería opcion F2
Aunque el gradiente pueda indicar menor o igual a dos, el minimo aplicable es menor o igual a 2, para cualquier caso que sea menor. En sintesis, por al menos 2 hs sino no me interesa.
analice zonas grises o ambiguedades.


En el proyecto actual, el acto publico llamado "Destino Definitivo" es la segunda etapa del proceso para titularizar una cantidad de horas, actualmente asignadas a un curso, se realiza durante algunos días a fin de año, luego. Luego, antes del inicio del siguiente ciclo lectivo se realiza uno muy similar, que se llama "Titular Interino" que es la primera etapa para titularizar horas.
Este otro proyecto relacionado, se la denomina "APD".
Se realizan durante todo el año, suelen ser de una cantidad mucho menor de cursos, pero todos los días hay ofertas.
El origen de los datos,  proviene de otra fuente, que no es una hoja de google, es una api, contiene en escencia los mismos datos y algunos pocos datos adicionales.
Tambien las asignaturas a revisar son muchas mas, Yo le pasaré la lista. Las ofertas tiene fecha de finalizacion que es variable, puede ser al dia siguiente, o dentro de una semena, esta fecha la informan los datos de entrada para cada curso de la oferta.
El punto donde se produce lo que llamo "punto de contacto" es que el embudo y toda la logica de seleccion de elegibles, es la misma.
Necesito que me ayude a decidir si me conviene tener 2 proyectos con una parte en comun o 2 datos origen para 2 "actos publicos" de concurso de oferentes.
Para este otro proyecto me interesa guardar los datos cada vez que se realiza la ingesta de informacion, porque algun dato de fecha anterior puede cambiar algunos de sus atributos, y puede requerir un tratamiento distinto que en el proyecto acutal es innecesario.
En sintesis, similitudes y diferencias.
1- Origen de datos de distinto tipo de fuente con casi los mismos datos, al que le sobran datos no le importa, porque no los utiliza para su propio análisis.
2- Criterios para seleccionar los elegibles, es el mismo, aunque su presentacion al usuario, al menos ahora es distinta.
3- La salida del proceso actual queda en diversos archivos excel. En este nuevo proyecto, como es mas dinámico, es necesario guardar el historial.


ok. deme detalle de los siguientes datos si los disponde desde la api: ige, codigo de asignatura, codigo de escuela, horario, fecha de fin, estado


Vamos a hacer una prueba que simule una respuesta de la api, para ver si el embudo está funcionando correctamente.
busca en la base de datos, las 5 fecha fin que más cantidad de asignaturas autorizadas contienes e ingresa eso al embudo, dame un listado de todas las materias con esa fecha, las asignaturas autorizadas y luego las que salen del embudo.
no tienes que revisar en toda la tabla, con encontrar una que tenga mas de 6 o 7 asignaturas autorizadas alcanza, creo que con eso ya tenemos un ejemplo bastante amplio.
solo busca esa coincidencia de cantidad de asignaturas para una misma fecha fin, simulando que el estado de esas ofertas es publicada, para simular un dia con algunas materias autorizadas.


ok.
Aunque el proyecto sea totalmente determinista, solo se ejecuta por orden mía.
Si luego lo vamos a alojar en github, necesito una forma de hacerle llegar el informe al usuario (docente), en el futuro habrá mas docentes que reviban los informes.
Con lo cual tambien es necesario pensar conjuntos de materias autorizadas, y conjunto de tiempos ocupados y un tiempo de traslado distinto para cada docente.
Por ahora nos ocuparemos principalmente de como hacer llegar los reportes al usuario, no tiene por que se solo excel, evalue pros y contras de distintos mecanismos para hacer llegar la informacion al o los usuarios.


Para agilizar la version publicada en github.
Como cada dia solo va a traer de la api, las ofertas con estado publicadas, y con ellas general el reporte. porque cada día el reporte se vuelve inservible a las 7.30 am del otro día, porque cierran las ofertas, aunque algunas pocas queden abiertas por unos días mas.
Se podría hacer que si la aplicacion se ejecuta con un parámetro particular, solo realice lecturas en la bd con lo cual no necesita guardarnada, o a lo sumo algun log, por trazabilidad.
De esta forma no hay que estar "forzando" la filosofía de las ejecuciones en github.
analice la viabilidad de esto.
Las pruebas simuladas y la actualizacion de la base de datos se realizará manualmente en mi disco local periodicamente.
Antes de proceder Consulte zmbiguedades o zonas grises.


Respecto a que github-actions hasta ahora nunca ha ejecutado.
Tengo un proyecto home server en d:\Desarrollo\homeserver\ es un linux.
Aunque todavía es una version de prueba, suele estar encendido 24/7.
Podría ejecutar allí el proyecto para que notifique por telegram, y que se lance con un cron de linux.
Configure para ello.


El pdf debe incluir tambien la cantidad de ofertas para el distrito, para poder confirmar que la api devolvió datos, y por los filtros el resultado final es vacío.
Este reporte debe estar de forma sintetica en el copete del mensaje de telegram, como una vista rápida compacta.
En el pie del reporte, donde indica por ejemplo "Generado: 2026-12-21 14:38 — ejecución manual local", que indique el equipo, ahora hay 2 equipos locales + github


Como ahora se ha agregado un segundo equipo local, analice la forma automática de que la version del server esté actualizada con la rama main.


Consulta. El sistema ammite ingresar tiempo ocupado sin dato de escuela? Como si fuera tiempo ocupado por otras actividades?

-

Para analizar y documentar:

Evaluar la clave primaria para docente, la candidata es el cuil, aunque tambien sería necesario un id, para elegir prioridad en el proceso de armado de informes pdf. Aunque toda la informacion es publica, solo es publica entre docentes, no con el publico en general.
- Al habilitar multi-docente. Se crean nuevos inconvenientes y posibles problemas a tener en cuenta.
Geolocalizar escuelas, obligatorio solo para distrito Merlo, definir que hacer con el resto de las escuelas, la geolocalizacion es una tarea manual, que de a poco iré realizando, pero necesito tomar una posicion general para cuando la escuela no está geolocalizada para calcular los tiempos de traslado.
- Al leer de la api, ahora no serán varios distritos. Por ejemplos, solo 3 docentes, en total 9 distritos posibles, 
El flujo para poder comenzar a realizar los informes es:
Leer las ofertas estado publicadas de todos los distritos que tienen los docentes sin repeticion. Una vez que se tienen todas las ofertas que importan, sin volver a leer las ofertas, armar el reporte para cada docente. Aunque tambien se debe analizar si no conviene ir tomando datos de la api a medida que se necesitan, para no leer todos los datos de la api a la vez y correr riesgo de ser baneado, de esta forma, naturalmente genera tiempos intermedios hasta proxima lectura.
Evaluar la efectividad de Conservar una especie de temporal de ofertas publicadas hasta terminar el informe.
Por ahora, la base de datos solo se mantiene con todo el detalle e historial, solo para Distrito Merlo, pero podría aumentarse la cantidad de distritos, pero no creo que se llegue a todo distrito que algun docente hubiera seleccionado, seria una tarea muy muy larga, La privincia de Buenos Aires tiene unos 125 Distritos.

Quisiera Porder tener Distritos y Materias configurables cuales tomar y cuales no. Uno puede elegir tomar menos que las posibles, en mi caso los distritos son Merlo, Ituzaingó y Moreno, pero elijo solo buscar ofertas en Merlo.

Dato: Los distritos los elige cada docente una vez al año, siempre con un maximo de 3.
Dato: Al haber escuelas de varios distritos, va a ser necesario guardar el codigo de escuela con código completo para todos los casos en que se necesite determinar una escuela.


cosas que quisiera acotar y tal vez necesiten ajustes a lo definido actualmente.

El cuil es el id natural para identificar docentes, si es opcionar hay funciones a las que no se podrá acceder, como la ingesta de incumbecias por parte del sistema, se necesita dni (incluido en el cuil). Las materias autorizadas te lo dá el informe que me queda pendiente identificar empriricamente el endpoint.

Estoy pensando que si el equipo definitivo que va a procesar los envíos, es mejor que conserve estado. De esta forma cuando toma datos de la api para armar los reportes pdf, no necesite racipiente temporal, la propia tabla de ofertas funciona de recipiente para el armado de los pdf. Y en segundo lugar, si se ha procesado la tabla postulantes, sinve para tomar los datos para indicar cuantos hay en la oferta, si el puesto del docente al que va dirigido el informe, o si directamente todavía no tiene postulantes, y es buena oportunidad para postularse.
Como todas las ofertas cierran en una pequeña franja de 3hs consecutivas, la tabla ofertas, hasta puede servir de cache temporal ademas de recipiente, solo debiendo cotejar si hay ofertas nuevas.
consulte sobre zonas grises o ambiguedades.


1. ok
2. Suponer el escenario mas real y fecuente posible y analizar el camino a tomar. Y el costo de tener 2 caminos armados.
Zonas grises
1. Creo que el equipo principal debería ser el home server statefull y github actions como respaldo, con las limitaciones de ser statefull. Pienso el el recipiente, una vez alimentado por completo y realizado los informes, puede alimentar la tabla ofertas, tanto para registros nuevos como para cambios. De esta forma parte de la ingesta de la tabla ofertas ya habria sido pre-procesada.
2. REcuerde que el ige es el id de la oferta, así que es la ige la que cambia de estado.
3. ok
4. Creo que el cuil no debería ser obligatorio, aceptando las limitacones de no tenerlo, por ejemplo cargar manualmente las materias para un id de docente. al no tener cuil no se puede automatizar.
5. Solo como dato para conocer el flujo, el cierre de ofertas se produce a las 7.30 y 10 am, los reportes se envían al final del día, cuando ya no se suelen cargar mas ofertas, porque las escuelas estan cerradas, las ofertas las carga un responsable de cada escuela, ademas las ofertas deben estar publicadas al menos 12 hs para ser consideradas válidas (hora de carga versus hora de cierre de oferta)


Datos adicionales

La consulta minima para realizar el reporte pdf es consultar las ofertas publicadas de un partido por vez, (no por restriccion sino por volumen).
Estoy pensando que para el armado del reporte pdf, con controlar que no hubiera superposicion horaria en base a horario ocupado y ofertas,  o situacion de empalme entre escuelas distintas, es suficiente, cada docente conoce su recorrido diario, y eso simplifica muchísimo el embudo.


Un punto clave que se me acaba de ocurrir, en la aplicacion, me dá la sensacion de que carga tooodas las ofertas de una sola vez al ingresar a la aplicacion web. Eso lo supongo, porque el frontend, deja de estar activo alrededor de la 1am argentina, pero si estoy dentro, si no recargo la pagina de consulta de ofertas, puedo seguir filtrando sin problema, aun pasadas varias horas de que el front end ha finalizado su horario activo. Pero si recargo la página luego de ese horario, ya no puedo acceder. Si estoy en lo cierto, eso permitiría cargar al menos los datos de las ofertas de los 125 distritos de una sola vez, simulando ser la aplicación, sin riesgo de ser detectado y/o baneado. (Por ahora sigamos con cuidado con lo que conocemos, pero creo que es un punto importante)


1. El cuil es opcional, aunque eso signifique limitantes en los datos que puede presentar el pdf y la obtencion de alguns datos de docente no puedan obtenerse automatizados.
2. Recipiente es el artefacto que funciona como temporal de ingesta de ofertas, y segun como sea el flujo puede alimentar la tabla ofertas de la base de datos.
3. Si no se persisten en BBDD hay datos que no se pueden rearmar, esto es porque actualizar las ofertas anteriores requiere mucho tiempo de proceso.
4. Es un requisito formal que las ofertas deben estar ubicables al menos 12hs, antes de que cierre la oferta, son atributos de las ofertas y es verificable. Si no se cumple hau un error de carga en la oferta. y puede ser recurrida.
5. Si hay ige duplicados con distintos datos de oferta, eso es una inconsistencia de datos y de analizarse prioritariamente, es como si 2 personar del mundo real del mismo pais tuvieran el mismo numero de licencia de conducir. es una inconsistencia severa.
6. Adoptar el uso mas seguro para conservar integridad de datos y correspondencia del informe generado.
7. Detercat el techo para proceder con certeza de cual es ess techo.
8. No enendí.
1. clarifique el caso
2.  no entendí
11. Si la limpieza no puede corregir horario entra en elegibles con descripcion correspondiente reemplazando al campo horario. Esto provoca que el docente evidencie ese error de carga en una materia que le interesa y es viable que la elija.
12. Si. Fase 2, es un dato dependiente de todo lo anterior, mientras no debe ser tomado en cuenta.
13. En produccion el repo es privado, asi que ese dato se mantiene oculto.
14. Lo que se busca es realizar el informe, luego del ultimo momento de carga posible, pero no tan tarde que el docente ya esté durmiento, es solo un dato, una oferta puede cambiar en cualquier momento del día, sobretodo si el responsable que cargó una oferta corrije un error mientras la oferta está activa, aunque si la oferta tiene al menos un postulante, me dá la impresion de que la oferta es anulada y vuelve a cargarse, esta vez con los datos corregidos, es un problema para el que estaba postulado pero es lo que me dá la impresion de que es el flujo ante esos errores de carga.
15. no entendí


He encontrado estas Request Url, pero ninguna carga todos los datos, solo algunos resumens con cantidades por agrupamiento, como mucho datos de 6 ofertas, que son las que permite ver por vez la aplicacion, luego hay que realizar busquedas paginadas.
De esto deduzco que no he sido baneado de casualidad, la api no controla la cantidad de registros que se piden por vez, se están pidiendo miles de registros cada vez, pero la aplicacion parece que nunca pide mas de 6 registros o las cantidades de sus agrupamientos para saber hasta que numero debe paginar, pero solo de hasta 6 por vez, o al menos eso parece.
estas son las url que pude obtener.

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?q=*%3A*&rows=6&sort=finoferta%20desc&json.nl=map&wt=json&json.wrf=jQuery35101269578392024937_1798074274841&_=1798074274842

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?rows=0&facet=true&facet.limit=-1&facet.mincount=1&json.nl=map&facet.field=descdistrito&q=*:*&wt=json&json.wrf=jQuery35101269578392024937_1798074274841&_=1798074274843

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?rows=0&facet=true&facet.limit=-1&facet.mincount=1&json.nl=map&facet.field=descnivelmodalidad&q=*:*&wt=json&json.wrf=jQuery35101269578392024937_1798074274844&_=1798074274845

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?rows=0&facet=true&facet.limit=-1&facet.mincount=1&json.nl=map&facet.field=cargo&q=*:*&wt=json&json.wrf=jQuery35101269578392024937_1798074274846&_=1798074274847

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?rows=0&facet=true&facet.limit=-1&facet.mincount=1&json.nl=map&facet.field=estado&q=*:*&wt=json&json.wrf=jQuery35101269578392024937_1798074274848&_=1798074274849

https://misservicios.abc.gob.ar/actos.publicos.digitales/js/servado.apd.js?_t=5479839612


# servicios3.abc.gob.ar/valoracion.docente/api

2. cuando pasé a página 2 encontré estas Request URL

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/check/offer/?idop=MzgxODY3N3wzODMxMzIwfDM5OTk1ODd8Mzg5OTU0M3wzOTk1Nzc2fDQwNDEzODk-

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?q=*%3A*&rows=6&sort=finoferta%20desc&json.nl=map&start=6&wt=json&json.wrf=jQuery35101269578392024937_1798074274846&_=1798074274850

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?rows=0&facet=true&facet.limit=-1&facet.mincount=1&json.nl=map&facet.field=descdistrito&q=*:*&wt=json&json.wrf=jQuery35101269578392024937_1798074274846&_=1798074274851

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?rows=0&facet=true&facet.limit=-1&facet.mincount=1&json.nl=map&facet.field=descnivelmodalidad&q=*:*&wt=json&json.wrf=jQuery35101269578392024937_1798074274848&_=1798074274852

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?rows=0&facet=true&facet.limit=-1&facet.mincount=1&json.nl=map&facet.field=cargo&q=*:*&wt=json&json.wrf=jQuery35101269578392024937_1798074274844&_=1798074274853

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?rows=0&facet=true&facet.limit=-1&facet.mincount=1&json.nl=map&facet.field=estado&q=*:*&wt=json&json.wrf=jQuery35101269578392024937_1798074274841&_=1798074274854

Seguido. Al filtrar por distrito encontré estas URL

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?q=*%3A*&rows=6&sort=finoferta%20desc&json.nl=map&fq=descdistrito%3Amerlo&wt=json&json.wrf=jQuery35101269578392024937_1798074274844&_=1798074274855

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?rows=0&facet=true&facet.limit=-1&facet.mincount=1&json.nl=map&facet.field=descdistrito&fq=descdistrito%3Amerlo&q=*:*&wt=json&json.wrf=jQuery35101269578392024937_1798074274844&_=1798074274856

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?rows=0&facet=true&facet.limit=-1&facet.mincount=1&json.nl=map&facet.field=descnivelmodalidad&fq=descdistrito%3Amerlo&q=*:*&wt=json&json.wrf=jQuery35101269578392024937_1798074274848&_=1798074274857

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?rows=0&facet=true&facet.limit=-1&facet.mincount=1&json.nl=map&facet.field=cargo&fq=descdistrito%3Amerlo&q=*:*&wt=json&json.wrf=jQuery35101269578392024937_1798074274841&_=1798074274858

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?rows=0&facet=true&facet.limit=-1&facet.mincount=1&json.nl=map&facet.field=estado&fq=descdistrito%3Amerlo&q=*:*&wt=json&json.wrf=jQuery35101269578392024937_1798074274846&_=1798074274859



1. guardado en: d:\Desarrollo\apd-scrap\servado.apd.js 
2. Al filtrar por materia "APE" obtuve estas URL

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/check/offer/?idop=MzgxODY3N3wzODMxMzIwfDM4OTk1NDN8Mzk5NTc3Nnw0MDQxMzg5fDM5OTk1ODc-

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?q=*%3A*&rows=6&sort=finoferta%20desc&json.nl=map&fq=cargo%3A%22instalaciones%20y%20aplicaciones%20de%20la%20energ%C3%ADa%20(ape)%22&wt=json&json.wrf=jQuery3510733561889133327_1798075761554&_=1798075761558


https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?rows=0&facet=true&facet.limit=-1&facet.mincount=1&json.nl=map&facet.field=descdistrito&fq=cargo%3A%22instalaciones%20y%20aplicaciones%20de%20la%20energ%C3%ADa%20(ape)%22&q=*:*&wt=json&json.wrf=jQuery3510733561889133327_1798075761554&_=1798075761559


https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?rows=0&facet=true&facet.limit=-1&facet.mincount=1&json.nl=map&facet.field=descnivelmodalidad&fq=cargo%3A%22instalaciones%20y%20aplicaciones%20de%20la%20energ%C3%ADa%20(ape)%22&q=*:*&wt=json&json.wrf=jQuery3510733561889133327_1798075761556&_=1798075761560


https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?rows=0&facet=true&facet.limit=-1&facet.mincount=1&json.nl=map&facet.field=cargo&fq=cargo%3A%22instalaciones%20y%20aplicaciones%20de%20la%20energ%C3%ADa%20(ape)%22&q=*:*&wt=json&json.wrf=jQuery3510733561889133327_1798075761552&_=1798075761561

https://servicios3.abc.gob.ar/valoracion.docente/api/apd.oferta.encabezado/select?rows=0&facet=true&facet.limit=-1&facet.mincount=1&json.nl=map&facet.field=estado&fq=cargo%3A%22instalaciones%20y%20aplicaciones%20de%20la%20energ%C3%ADa%20(ape)%22&q=*:*&wt=json&json.wrf=jQuery3510733561889133327_1798075761549&_=1798075761562



Lunes: 13:00 a 17:10  
Escuela: 0073MT0002
Materia: IAE, parece un error, pero ocupe el horario mientras tanto. 

MARTES: 12:50 a 17:10
Escuela: 0136MT0002
Materia: PRM

JUEVES: 20:10 a 22:20
Escuela: 0073MT0002
Materia: SHN 

VIERNES: 15:10 a 17:20
Escuela: 0073MT0002
Materia: CME 

Lunes: IAE 6° 3°.   13:00  17:10  EEST #2 MORENO-------
MARTES : DPM 4° alo 12:50 17;10--EEST2 ITU 
JUEVES :NEUMATICA 5°7° 20:10 22:20 EEST 2 MORENO-------
VIERNES : conocimiento  de los materiales 4°9°.  15:10 17:20


Antes de continuar con el plan de impplementacion:
Para verificar que el embudo está funcionando.
Realice un envio real con datos simulados para ambos docentes.
Ambos envios al unico telegram que se tienene datos.
Elija una fecha con datos en la base de datos, que tenga al menos una materia elegible para ambos docentes. Y como que todas las ofertas con estado designada, fueran con estado Publicadas.
Todas las escuelas donde ocupan horario son en distrito= Merlo
El horario ocupado, respete el de cada uno.
Consulta, se entiende lo que estoy intentando verificar?


Los mensajes recibidos por telegram parecen ser correcto.
Las justificaciones de caída tambien parecen ser correctos.
Solo algunos ajustes menores en el reporte, el solape de horarios se le dice "Incompatibilidad Horaria"
En el pdf colocar el codigo completo de la materia, verificar el nuevo ancho de la columna.
Ampliar 15 caracteres el ultimo campo del pdf (tanto en la primera como en la segunda parte del pdf)
Reeenvíe los mensajes nuevamente para verificar el cambio visual en los reportes.

-

# Consultar el nombre publico del bot, siendo el dueño del bot.

curl "https://api.telegram.org/bot<TELEGRAM_BOT_TOKEN>/getMe"
curl "https://api.telegram.org/bot9198746276:AAG-7Xay5hxA23MSKOs-873vWbxyCH8hJ9E/getMe"
@apd_informes_bot


curl "https://api.telegram.org/bot<TELEGRAM_BOT_TOKEN>/getUpdates"
curl "https://api.telegram.org/bot9198746276:AAG-7Xay5hxA23MSKOs-873vWbxyCH8hJ9E/getUpdates"

Id Noe
Your own ID is:     


 Opción 1 — el docente consulta un bot de ID (recomendada)

 1. El docente abre @userinfobot o @myidbot (oficiales y muy conocidos) y le manda /start o cualquier mensaje.
 2. El bot le responde con su Id numérico — ese es su chat_id.
 3. El docente te lo pasa y lo escribís en su YAML.


Actualice mis datos desde la consulta a la oblea en al api. Recuerde soy id 1
Pero, solo por esta vez, no siga el procedimiento standard.
Distrito activo, solo Merlo.
Mis materias actuales que sean las activas, las nuevas que traiga, que se marquen como excluidas, para no alterar la cantida actual.
Indique si algunas de las que tengo actualmente no vienen entre las autorizadas.


Analice una variante de escuelas excluidas, que en lugar de excluidas sea informada siempre en caidas y con la justificacion pertinente.
Evalue el costo de agregar otro estado al binario que venimos manejando


Genere un reporte pdf a modo de prueba para los id 3 y 4.
Para cada uno, elija una fecha pasada, pero lo mas reciente posible, de distrito Merlo en la te tenga alguna designacion y ademas contenga otras ofertas elegibles.
Envíe a telegram.

-

6 al backlog, todavía son pruebas internas.
7 al bcklog. En modo lectura no hay persistencia con la base de datos como es hasta ahora.
8 Retomar luego
9 al backlog
10. al backlog
11. al backlog, por ahora es eleccion manual segun las prueba
12. realizar solo por comando, que ejecuta cada docente que recibe informes
13. al backlog, insume mucho tiempo.
14. implemente
15. al backlog
16. clarifique

-----


Si. Arme la extensión del router con perfiles: un router/plan (GLM) y router/pago (OpenRouter u otro) que enumera candidatos por orden y hace failover en retry
 cuando hay 429.
Por ahora utilizaré deepseek/deepseek-v4.1-flash-1214 [openrouter], que es muy bueno para codificación y muy económico.
Como openrouter varia los precios constantemente, es posible que le informe para cambiar de modelo, pero por ahora tome ese modelo.



coords;3:498:1|13;250000|15;250000|209;21|210;20|211;20|202;17|203;24|205;16|605;18|606;24|608;1|609;21|610;69|611;31|612;44|613;48|701;13|702;14|704;14|707;14|708;7|709;1
 3|710;7|711;7|712;7|713;15|714;18|715;17|716;13|717;13|206;24|207;17|208;16|220;17