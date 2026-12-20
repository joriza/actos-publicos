# Prompt para verificcion 

Analice profundamente el proyecto, para verificar que se respeta el patron DRY y en busqueda de posibles optimizaciones al ptoyecto en general

# Prompt de cierre

pushee a remoto, documente todo lo necesario, cierre acá, voy a limpiar contexto.

# 1. Auditoría puntual (la más común):

«Auditá el diseño de software del proyecto en modo lectura: SOLID/GRASP, acoplamiento entre módulos, manejo de errores, nombrado, complejidad y testabilidad. Hallazgos ordenados por impacto con evidencia path:línea y corrección propuesta, sin modificar código.»

# 2. Auditoría con plan de corrección (recomendada para tu proyecto):

«Auditá el diseño de software (principios SOLID/GRASP, arquitectura y acoplamiento, manejo de errores, testabilidad, consistencia). Entregá hallazgos ordenados por  impacto con evidencia y, para cada uno, indicá si conviene implementarlo, descartarlo con justificación o solo documentarlo — igual que las rondas DRY anteriores. Sin tocar código hasta que confirme etapas.»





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

-

Cree una nueva rama para evaluar la mejor forma de trabajar con otro proyecto, con el que tiene algunos puntos en común
En este proyecto, el acto publico llamado "Destino Definitivo" es la segunda etapa del proceso para titularizar una cantidad de horas, actualmente asignadas a un curso, se realiza durante algunos días a fin de año, luego. Luego, antes del inicio del siguiente ciclo lectivo se realiza uno muy similar, que se llama "Titular Interino" que es la primera etapa para titularizar horas.
Este otro proyecto, se la denomina "APD".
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

