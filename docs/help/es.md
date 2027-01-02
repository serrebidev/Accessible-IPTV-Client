<!--
Guía del usuario de Accessible IPTV Client, en español. La referencia en
inglés está en docs/help/en.md. Nota para traductores: conservar los
identificadores {#topic ID} tal cual; traducir solo el texto del encabezado.
Una sección aún sin traducir puede omitirse; F1 abrirá entonces la sección
en inglés.
-->

# Guía del usuario de Accessible IPTV Client {#user-guide}

Accessible IPTV Client reproduce televisión en vivo, radio y video bajo demanda de proveedores IPTV. Está construido para el teclado y para lectores de pantalla como NVDA, JAWS, Narrador y Orca, y soporta listas de reproducción y guías de programación muy grandes.

Esta guía explica cada parte del programa. Pulse F1 en cualquier lugar del programa para abrirla en la sección sobre lo que esté usando en ese momento.

## Usar esta guía {#using-help}

La ventana de la guía tiene cuatro partes, en orden de Tabulación:

- Temas: la lista de secciones. Moverse por ella con las flechas mueve el texto de la guía a esa sección. Pulse Intro para entrar directamente en el texto.
- Texto de la guía: toda la guía como un documento de solo lectura. Léalo con las flechas o con el comando de lectura continua de su lector de pantalla; seleccionar y copiar texto funciona como en cualquier documento.
- Buscar: escriba una palabra y pulse Intro para saltar al siguiente lugar donde aparece.
- Cerrar.

Teclas en la ventana de la guía:

- Ctrl+F: ir al campo Buscar.
- F3: buscar la siguiente coincidencia. Shift+F3: buscar la anterior.
- F1: volver a esta sección.
- Escape: cerrar la guía y volver a donde estaba.

F1 es contextual. Pulsado sobre un elemento de menú, en un diálogo, en el reproductor integrado o sobre un control de la ventana principal, abre la guía en la sección sobre ese elemento. Donde aún no hay sección escrita, la guía se abre al principio. Ayuda > Guía del usuario siempre la abre al principio.

La guía es parte del programa, así que funciona sin conexión a Internet. Se muestra en el idioma de la interfaz del programa cuando existe traducción, y en inglés en caso contrario.

## Primeros pasos {#getting-started}

1. Abra Archivo > Administrador de listas de reproducción (Ctrl+M) y añada su proveedor: un archivo o dirección de lista M3U, una cuenta de Xtream Codes o una cuenta de Stalker Portal. Elija Aceptar. Los canales se cargan en segundo plano.
2. Si su proveedor le da una dirección de guía de programación (EPG), añádala en Archivo > Administrador de EPG (Ctrl+E). Las cuentas de Xtream Codes pueden añadirla por usted.
3. Importe la guía con Archivo > Importar EPG a la base de datos (Ctrl+I). Se ejecuta en segundo plano y le avisa cuando termina.
4. Elija una categoría, elija un canal y pulse Intro para reproducirlo.

Sus listas de reproducción, fuentes de guía y ajustes se conservan entre sesiones, así que esto solo hay que hacerlo una vez.

## La ventana principal {#main-window}

La ventana principal es donde navega y reproduce canales. Tab recorre sus controles en este orden, y Shift+Tab va hacia atrás:

1. Vista de lista de reproducción: qué lista navegar.
2. Categorías: los grupos de canales.
3. Buscar: filtra la lista de canales.
4. Canales: los canales de la categoría elegida, o los resultados de búsqueda.
5. Descripción del episodio: qué se emite ahora en el canal resaltado.
6. URL del flujo: la dirección del canal resaltado, visible solo cuando Opciones > Mostrar la URL del flujo está activada.

Después del último control, Tab vuelve al primero.

En Linux, los menús que describe esta guía están bajo el botón Menú en la parte superior de la ventana.

### Vista de lista de reproducción {#playlist-view}

Cuando tiene más de una lista de reproducción, la lista Vista de lista de reproducción elige qué muestran las categorías y los canales: todas las listas o una sola. Su elección se recuerda.

### Categorías {#categories}

La lista de categorías contiene los grupos de canales de sus listas. Sus primeras filas son Todos los canales y, una vez añadidos algunos, Favoritos. Cada fila indica cuántos canales contiene.

- Las flechas arriba y abajo recorren las categorías sin cambiar la lista de canales, para que pueda escucharlas primero.
- Intro abre la categoría resaltada y pasa a la lista de canales.
- Tab abre la categoría resaltada y pasa al campo Buscar.
- Las flechas izquierda y derecha contraen y expanden una categoría con subgrupos.

La tecla de aplicaciones o Shift+F10 sobre una categoría ofrece Ocultar y Elegir categorías. Una categoría oculta no aparece en la lista de categorías, en Todos los canales ni en las búsquedas; sus canales favoritos siguen en Favoritos. Ver > Elegir categorías muestra todas las categorías con una casilla, para ocultar o mostrar muchas a la vez. Los canales en directo y el vídeo bajo demanda tienen cada uno su propia lista.

### Búsqueda {#search}

Introduzca el nombre del canal o parte de él y pulse Intro o Tab. Vacíe el campo y pulse Intro para volver a mostrar toda la categoría. Para buscar por título un programa en emisión, pulse Ctrl+W y utilice el filtro.

### La lista de canales {#channel-list}

La lista de canales muestra los canales de la categoría o búsqueda elegida.

- Intro reproduce el canal resaltado.
- La tecla de aplicaciones, Shift+F10 o un clic derecho abre el menú del canal: Reproducir, Añadir a favoritos o Quitar de favoritos, Grabar o Detener grabación, Programar grabación, Ver EPG…, y Repetición en los canales que tienen archivo.
- Ctrl+D añade el canal a favoritos o lo quita. En la categoría Favoritos, Supr lo elimina.
- Ctrl+Shift+R inicia la grabación del canal; pulsado de nuevo, la detiene.
- Ctrl+G solicita un número de canal y reproduce el canal correspondiente. Ctrl+0 vuelve al canal anterior y Ctrl+H abre Vistos recientemente.
- Ctrl+Shift+I anuncia el canal actual, los horarios del programa, el próximo programa y el estado de la grabación sin mover el foco.

Los canales favoritos se marcan con "(Favorito)", y cada fila también nombra el programa en emisión cuando la guía lo tiene. Cuando una búsqueda también encontró programas, sus filas nombran el programa y el canal que lo emite.

Ctrl+Av Pág y Ctrl+Re Pág reproducen el canal siguiente y el anterior de la lista en pantalla. Ver > Ordenar canales ordena la lista según la lista de reproducción, por nombre o por número de canal, o pone primero las películas y series más recientes.

### Descripción del episodio y URL del flujo {#episode-description}

Tab desde la lista de canales llega a la Descripción del episodio: el programa en emisión en el canal resaltado, con sus horarios y descripción, y lo que viene después. Shift+Tab vuelve directamente a la lista de canales. El texto sigue al canal resaltado.

Cuando Opciones > Mostrar la URL del flujo está activada, el campo URL del flujo aparece un Tab después. Muestra la dirección del canal, útil para reportar problemas. La mayoría la deja desactivada.

## Favoritos {#favorites}

Los favoritos mantienen en un solo lugar los canales que más ve. Pulse Ctrl+D sobre un canal, use su menú, o Ver > Añadir a favoritos. Los favoritos aparecen en la categoría Favoritos cerca del inicio de la lista de categorías, y Ver > Ir a favoritos le lleva allí.

Para quitar un favorito, pulse Ctrl+D sobre él de nuevo, o pulse Supr en la categoría Favoritos.

Los favoritos se guardan por proveedor y canal, no por dirección de flujo, así que sobreviven a una actualización de la lista. Nada de su cuenta se guarda con ellos.

Ver > Vistos recientemente enumera los canales que ha reproducido. Ver > Canal anterior (Ctrl+0) vuelve al canal que viste antes de este.

En las listas de favoritos puede exportar una sola lista en su orden original, sin direcciones de emisión ni credenciales. Impórtela en el otro equipo con un nombre nuevo, revise las coincidencias y elija el canal local si hay varias opciones. Los canales pendientes conservan su posición y pueden asignarse más tarde.

## Video bajo demanda {#video-on-demand}

Ver > Video bajo demanda (películas && series) cambia la lista de categorías de canales en vivo a las películas y series de su proveedor. Las categorías se llaman Movies o Series seguidas de la categoría del proveedor. Elegir una serie lista sus episodios en orden de temporada y episodio. Pulse Intro para reproducir una película o un episodio.

Ver > TV en vivo && Repetición vuelve a los canales en vivo. El campo de búsqueda se vacía al cambiar.

El video bajo demanda funciona mejor con cuentas de Xtream Codes, que describen bien su catálogo. En listas M3U simples el programa reconoce películas y series por sus nombres de grupo y numeración de episodios.

Reproductor > Reproducir automáticamente el siguiente episodio está desactivado de forma predeterminada. Si se activa, al terminar normalmente un episodio comienza una cuenta atrás de diez segundos para el siguiente identificado. Reproducir ahora inicia inmediatamente; Cancelar o Escape impide la continuación. Detener manualmente o un fallo prematuro no la activa. Los cambios de reproducción o lista descartan una continuación obsoleta; si no hay un siguiente episodio inequívoco, la reproducción termina.

Reproducción > Episodio anterior (Ctrl+RePág) y Episodio siguiente (Ctrl+AvPág) cambian dentro de la serie actual. Los atajos son configurables. La reproducción continúa durante la búsqueda. Si el episodio no está disponible o es ambiguo, no se cambia. Una nueva reproducción o un cambio de lista invalida la búsqueda anterior.

Continuar viendo permite elegir el tipo: vídeo bajo demanda o grabaciones. Las posiciones locales se guardan por separado. La comprobación busca en segundo plano únicamente en las carpetas configuradas y exige coincidencia de ruta y características del archivo. No reproduce archivos ausentes o sustituidos. Quitar o borrar posiciones solo afecta al tipo seleccionado.

Todas las películas y series, al principio de la lista de categorías, contiene el catálogo completo, así que una búsqueda allí abarca todas las categorías. Ctrl+D añade una película o serie a Favoritos, que entonces aparece como categoría. La tecla de aplicaciones sobre un título también ofrece Descargar, que guarda la película o el episodio con sus grabaciones, y Detalles, que lee el argumento, el reparto, el género y la valoración cuando el proveedor los tiene.

## Administrador de listas de reproducción {#playlist-manager}

Archivo > Administrador de listas de reproducción (Ctrl+M) enumera sus fuentes de listas. Se abre con el foco en la lista.

- Agregar archivo: una lista M3U o M3U8 en su equipo.
- Agregar URL: la dirección de internet de una lista M3U.
- Agregar Xtream Codes: una cuenta de Xtream Codes.
- Agregar Stalker Portal: una cuenta de portal Stalker (MAG).

Sobre una fuente de la lista, la tecla de aplicaciones o Shift+F10 abre su menú: Copiar URL, Renombrar (F2) y Eliminar (Supr). Un nombre que dé a una fuente es solo una etiqueta; no cambia la fuente.

Actualizar (F5) en el mismo menú vuelve a descargar esa lista y recarga los canales, y avisa cuando termina. Una lista nueva debe guardarse antes con Aceptar. Las listas también se actualizan cada vez que se inicia el programa y cada tres horas. Solo se actualiza la lista resaltada; las demás conservan sus canales. Para actualizar todas las listas, pulse primero Ctrl+A en la lista.

Elija Aceptar para conservar sus cambios, o Cancelar para descartarlos. Los canales se recargan tras Aceptar.

Editar (Ctrl+E) en el mismo menú cambia la dirección de una fuente o los datos de una cuenta. Una cuenta editada conserva sus favoritos y sus categorías ocultas.

### Cuentas de Xtream Codes {#xtream-codes}

Una cuenta de Xtream Codes necesita la dirección del servidor, su nombre de usuario y su contraseña, que le da su proveedor. El nombre es su propia etiqueta para la cuenta. Deje marcada "Agregar automáticamente la URL de XMLTV" para añadir la guía del proveedor al Administrador de EPG al mismo tiempo.

Las cuentas de Xtream Codes también le dan video bajo demanda, repetición donde el proveedor la ofrece, y el estado de la cuenta en Archivo > Información de la cuenta.

### Cuentas de Stalker Portal {#stalker-portal}

Una cuenta de Stalker Portal necesita la dirección del portal y la dirección MAC que su proveedor registró para usted. Algunos portales también piden usuario y contraseña. "Aleatorizar MAC" inventa una nueva dirección MAC, útil solo cuando el proveedor le pide elegir una. "Intentar agregar el XMLTV del proveedor" añade la guía del portal cuando tiene una.

## Guía de programación (EPG) {#epg}

La guía de programación, o EPG, le dice qué se emite en cada canal ahora y después. Proviene de archivos XMLTV que publica su proveedor u otra fuente. El programa los importa a una base de datos local y los usa para la descripción del episodio, Qué hay ahora, Ver EPG…, listas de repetición y búsquedas.

Ver > Asignar guía de programas permite elegir el canal de la guía correspondiente al canal en directo seleccionado. Busque por nombre o identificador, seleccione una entrada y pulse Aceptar. Usar asignación automática elimina la elección manual. La elección se guarda por separado para cada lista o proveedor y se aplica a los títulos de programas, la guía, las búsquedas y las grabaciones programadas. Si el identificador desaparece tras una importación, los datos del programa no estarán disponibles hasta corregir la asignación o restablecer la selección automática.

### Administrador de EPG {#epg-manager}

Archivo > Administrador de EPG (Ctrl+E) enumera sus fuentes de guía.

- Agregar archivo: un archivo XMLTV en su equipo (.xml o .xml.gz).
- Agregar URL: la dirección de internet de una guía XMLTV.

Usar también la EPG que indica cada lista de reproducción: muchas listas indican su propia EPG en su primera línea. Mientras esta casilla esté marcada (lo está por defecto), esas EPG se importan junto con las fuentes de arriba, y una EPG que ya haya añadido no se importa dos veces.

La tecla de aplicaciones o Shift+F10 sobre una fuente abre su menú: Copiar URL, Renombrar (F2) y Eliminar (Supr). Elija Aceptar para conservar sus cambios.

Editar (Ctrl+E) cambia la dirección de una guía. Si los horarios de una guía están equivocados en una cantidad fija, Opciones > Ajuste horario de la guía los adelanta o los retrasa los minutos que indique y luego vuelve a importar las guías.

### Importar la guía {#import-epg}

Archivo > Importar EPG a la base de datos (Ctrl+I) descarga cada fuente de guía y la carga en la base de datos. Se ejecuta en segundo plano, así que puede seguir viendo y navegando, y un mensaje avisa cuando termina. Las guías grandes pueden tardar varios minutos.

La guía también se refresca automáticamente de vez en cuando, en silencio. Los canales se emparejan con la guía por su identificador y sus nombres, incluidas las variantes habituales de país y calidad en los nombres de canal.

Si una guía importada no aparece para un canal, compruebe que alguna de sus fuentes lo cubra, e importe de nuevo. La importación escribe un registro detallado; vea Solución de problemas.

### Qué hay ahora {#whats-on-now}

En la guía de programación por hora, introduzca la fecha y hora locales. Elija todos los canales, los favoritos o una lista con nombre y pulse Mostrar programas. Cada fila indica el canal, el título y las horas de inicio y fin. Puede programar una grabación o un recordatorio para el programa seleccionado.

Archivo > Qué hay ahora (Ctrl+W) enumera todo programa en emisión ahora en todos los canales, como "programa - canal".

- Escribir letras salta al primer programa que empieza con ellas.
- Tab pasa al campo Filtro; escribir allí acota la lista a los programas o canales coincidentes.
- Intro o el botón Reproducir reproduce el canal.
- Programar grabación, o el menú del programa, programa su grabación.
- Escape cierra la ventana.

En la guía por hora, seleccione una emisión y abra Detalles del programa. Podrá leer la descripción, el título del episodio y su número si la guía los incluye. Escape devuelve el foco a la fila seleccionada.

### Guía del canal (Ver EPG) {#channel-epg}

Ver EPG…, en el menú de un canal, enumera los programas de ese canal desde el que está en emisión hasta donde alcance la guía. El programa en emisión va primero.

- Tab alterna entre la lista y la descripción del programa resaltado.
- La tecla de aplicaciones o Shift+F10 sobre un programa ofrece Programar grabación.
- Escape cierra la ventana.

El recordatorio ofrece Recordar de nuevo en 5 minutos y, antes del inicio, Recordar al comenzar el programa. El aplazamiento se guarda y se conserva al reiniciar; debe ser anterior al final del programa. Cerrar confirma el aviso. La aplicación debe estar abierta; estos recordatorios no despiertan el equipo.

Exportar al calendario, en el menú contextual de un programa o desde un recordatorio seleccionado, guarda un archivo .ics. Incluye título, canal e inicio y fin en UTC, para que el calendario use su zona horaria. No programa grabaciones ni despertares del equipo y no inicia la reproducción.

En los recordatorios de programas, revise los cambios de la guía para comparar el horario anterior con el nuevo. Confirme el cambio deseado. Si aplazó el aviso, puede mantener el aplazamiento respecto a la nueva hora de inicio o volver a la antelación habitual. Active la casilla para recibir avisos después de actualizar la guía.

## Repetición {#catch-up}

Los canales que guardan un archivo permiten ver programas ya emitidos. Estos canales tienen Repetición en su menú en la lista de canales. Abre la ventana de repetición del canal, que lista sus programas pasados con fecha y hora.

- Las flechas arriba y abajo recorren los programas.
- Intro reproduce el programa resaltado.
- La tecla de aplicaciones o Shift+F10 abre su menú: Abrir, para reproducirlo, y Descargar, para guardarlo como archivo.
- Tab pasa a la descripción del programa y vuelve.
- Escape cierra la ventana.

Al cerrar el reproductor integrado tras ver un programa de repetición, vuelve a la lista de repetición en el mismo programa.

Cuánto hacia atrás pueda ir depende de su proveedor, normalmente unos días.

### Descargas de repetición {#catch-up-downloads}

Descargar guarda un programa de repetición en su carpeta de descargas (vea Grabaciones), nombrado por el canal y la emisión del programa. Cada descarga tiene su propia ventana con progreso, tiempo transcurrido, tiempo restante y tamaño hasta ahora, todo en un campo de solo lectura.

- Escape, o cerrar la ventana, la oculta; la descarga continúa.
- Ver > Mostrar descargas (Ctrl+Shift+D) trae de vuelta las ventanas de descarga.
- Cancelar detiene la descarga tras pedir confirmación. Una descarga cancelada no se puede reanudar.

Si una descarga falla, la ventana dice por qué y lo reintenta automáticamente unas veces si el problema puede ser temporal. Muchos proveedores permiten un solo flujo a la vez; detenga otra reproducción de la misma cuenta si se rechaza una descarga.

## Reproductor integrado {#built-in-player}

El reproductor integrado reproduce canales dentro del programa. Se abre al reproducir un canal, salvo que Opciones > Mostrar el reproductor al presionar Entrar esté desactivado; entonces la reproducción empieza sin mostrar la ventana.

El reproductor integrado reproduce a través de VLC, por lo que VLC debe estar instalado en su computadora; el programa no incluye VLC. Si falta VLC, al reproducir un canal se le avisará en lugar de fallar en silencio: instale VLC 3.0 o posterior y vuelva a intentarlo.

Sus controles, en orden de Tabulación: Reproducir/Pausar, Detener, Grabar, Transmitir, Pantalla completa, el deslizador de Volumen y Elegir pista de audio.

Teclas en el reproductor:

- Espacio: pulsa el botón con foco, así que en Reproducir/Pausar pausa y reanuda.
- Ctrl+P: reproducir o pausar.
- Ctrl+S: detener.
- Ctrl+R: grabar lo que está viendo, y detener esa grabación.
- Flechas arriba y abajo: volumen en pasos de 2%. Ctrl+Arriba y Ctrl+Abajo: pasos de 5%.
- A: siguiente pista de audio.
- S: siguiente pista de subtítulos, incluido Off. Reproducción > Subtítulos te permite elegir una pista o cargar un archivo de subtítulos externo.
- Mayús+S: activar o desactivar la lectura de subtítulos.
- C: leer el subtítulo actual, o el último que se mostró.
- Re Pág y Av Pág: retroceder por los subtítulos ya mostrados y volver a avanzar hasta el más reciente.
- I: anuncio el canal actual, los horarios de los programas, el próximo programa y el estado de la grabación.
- D: elegir el dispositivo de salida de audio.
- Ctrl+C: transmitir a un dispositivo.
- F11: pantalla completa activada o desactivada. Escape la abandona.
- Ctrl+W: ocultar la ventana del reproductor; la reproducción continúa.
- Ctrl+Q: cerrar el reproductor y detener la reproducción.

Los mismos comandos están en el menú Reproducción del reproductor. El reproductor se reconecta solo cuando un flujo en vivo se corta, y mantiene la pista de audio que eligió.

Silenciar / Activar sonido silencia el reproductor integrado sin pausar la reproducción ni la grabación. Los atajos predeterminados son Ctrl+Mayús+M en la ventana principal y M en el reproductor; ambos se pueden cambiar en los ajustes de atajos. El silencio se mantiene al cambiar de canal o reconectar. Reproductor > Recordar el volumen de cada canal está desactivado inicialmente y, al activarlo, recuerda el volumen elegido por separado para cada lista o proveedor. Los canales sin valor guardado utilizan el volumen general del reproductor. Estas funciones no cambian el volumen del lector de pantalla.

En el menú Reproducción del reproductor integrado, Añadir marcador con nombre guarda la posición actual de un contenido a la carta o una grabación local. Requiere desplazamiento y duración conocida. Marcadores con nombre muestra los del contenido actual: Intro o Ir al marcador salta a la posición; Cambiar nombre y Eliminar gestionan la entrada seleccionada. Los nombres deben ser únicos dentro del mismo contenido. Se pueden guardar hasta 1000 marcadores en total, independientes de la posición automática de reanudación.

Con el búfer local activo, Reproducción > Guardar los últimos minutos permite guardar un fragmento en un archivo MPEG-TS nuevo. Indique la duración en segundos y elija un nombre. Como se usan segmentos completos, el fragmento puede empezar un poco antes. Puede cancelar la exportación.

N y P reproducen el canal siguiente y el anterior de la lista de la ventana principal. Mayús+I abre Información de la transmisión, con el tamaño de la imagen, los formatos de vídeo y audio y el búfer. En el menú Reproducción, Retardo de audio corrige el sonido que va adelantado o atrasado respecto a la imagen en la transmisión actual, y Forma de la imagen cambia una imagen estirada o aplastada hasta que cierre el reproductor.

### Pistas de audio {#audio-tracks}

Los canales pueden llevar varias pistas de audio, como otros idiomas o audiodescripción. Pulse A para pasar a la siguiente pista, use Reproducción > Pista de audio, o Tab hasta Elegir pista de audio, que siempre nombra la pista en reproducción.

Una pista que elija se recuerda para ese canal y vuelve la próxima vez. Para elegirlas automáticamente, vea Pista de audio preferida.

### Lectura de subtítulos {#subtitle-speech}

Al reproducir una grabación MKV local, elija **Leer una pista de subtítulos integrada** en el menú de reproducción y seleccione el idioma y la pista. Con la lectura de subtítulos activada, el texto se escucha sincronizado con la grabación. También puede volver a escuchar el subtítulo actual o el anterior. Las pistas basadas en imágenes se indican en la lista. La lectura de esta pista termina al cambiar la fuente de subtítulos o detener la reproducción.

El texto de los subtítulos aparece en el vídeo cuando la transmisión lo proporciona. Reproducción > Cargar archivo de subtítulos acepta un archivo de subtítulos externo. Active Reproducción > Leer subtítulos en voz alta (Mayús+S) y la voz seleccionada leerá cada subtítulo de un archivo SRT, ASS, SSA o WebVTT cargado cuando aparezca, también con la ventana del reproductor oculta. El subtítulo actual se muestra además como texto al final de los controles del reproductor. El reproductor integrado todavía no puede leer en voz alta los subtítulos incluidos en la transmisión.

Reproducción > Leer el subtítulo actual (C) lee el subtítulo que está en pantalla, o el último que se mostró si no hay ninguno en pantalla. Reproducción > Subtítulo anterior (Re Pág) y Subtítulo siguiente (Av Pág) recorren los subtítulos ya mostrados, para que pueda volver a oír una línea que se le escapó. Nunca leen por delante de la reproducción y funcionan tanto si Leer subtítulos en voz alta está activado como si no. En Windows, Opciones > Lectura de subtítulos > Velocidad de la voz de la aplicación… permite ajustar la velocidad de -10 a 10; 0 es normal. No modifica la velocidad de reproducción ni los ajustes del lector de pantalla.

Reproducción > Sincronización de subtítulos (Ctrl+Mayús+T) ajusta hasta diez minutos en ambas direcciones, en milisegundos y pasos de 500 ms. Los valores positivos retrasan tanto la visualización como la lectura de archivos de subtítulos. Restablecer pone cero; Cancelar conserva el valor anterior. Un contenido nuevo restablece el ajuste. No cambia la velocidad del contenido ni del lector de pantalla.

Durante la reproducción de una grabación local, el menú de reproducción permite buscar palabras en un archivo de subtítulos cargado o en una pista de texto integrada. Seleccione un resultado y pulse Intro para ir a ese punto. Puede elegir velocidades entre 0,75× y 2×. Seleccione «Velocidad normal» para volver a 1×.

En Reproducción, **Guardar transcripción de subtítulos** exporta la pista de texto con marcas de tiempo. En los resultados de búsqueda, seleccione filas y elija **Guardar subtítulos seleccionados**. Para saltar al momento de un subtítulo, seleccione una sola fila y pulse Intro.

### Dispositivo de salida de audio {#audio-output-device}

Reproducción > Dispositivo de salida de audio… (D) elige los altavoces o auriculares que usa el reproductor, por ejemplo para alejar el sonido del TV de su lector de pantalla. Predeterminado del sistema sigue al dispositivo predeterminado de Windows. La elección se recuerda.


### Ecualizador {#equalizer}

En la ventana del reproductor, abra Reproducción > Ecualizador para dar forma al sonido del reproductor integrado. Recorra los controles con Tab: un interruptor Activar ecualizador, una elección de Preajuste (Plano, Refuerzo de graves, Refuerzo de agudos, Claridad vocal, Clásica, Rock, Pop, Baile, Suave y Auriculares), un control de Preamplificador y diez controles de banda de 60 Hz a 16 kHz. Las teclas de flecha ajustan el control enfocado en un decibelio, de -20 a +20, y cada control anuncia su banda y su valor. Los cambios se escuchan al instante; elegir un preajuste activa el ecualizador, y mover un control convierte el preajuste en Personalizado. Restablecer devuelve cada control a cero. Aceptar guarda sus ajustes; Cancelar, o Escape, restaura los ajustes con los que se abrió el diálogo. Sus ajustes se recuerdan entre sesiones y se aplican a cada canal que reproduce el reproductor integrado. Los reproductores externos conservan sus propios ajustes de sonido, así que el ecualizador no cambia lo que reproducen.

### Controlar el reproductor desde la ventana principal {#player-from-main-window}

El menú Reproductor de la ventana principal actúa sobre el reproductor integrado sin cambiar a él:

- Mostrar reproductor integrado: Ctrl+Shift+J.
- Reproducir/Pausar: Ctrl+Shift+P.
- Detener: Ctrl+Shift+S.
- Transmitir / Conectar…: Ctrl+Shift+C.
- Ctrl+Arriba y Ctrl+Abajo cambian el volumen.

## Reproductor multimedia {#media-player}

Opciones > Reproductor multimedia a usar elige qué reproduce sus canales: el Reproductor integrado, o un reproductor externo como VLC, MPC, MPC-BE, MPV, PotPlayer, Kodi o SMPlayer. Reproductor personalizado… permite elegir cualquier otro programa por su archivo.

La grabación, las descargas de repetición y la transmisión funcionan igual con el reproductor que elija. Las funciones de pista de audio y las teclas del reproductor descritas en esta guía pertenecen al reproductor integrado.

## Pista de audio preferida {#preferred-audio-track}

Opciones > Pista de audio preferida hace que el reproductor integrado elija una pista de audio por sí mismo.

- "Preferir una pista de audiodescripción cuando el canal tenga una" elige audiodescripción dondequiera que se ofrezca. Reconoce los nombres que los proveedores usan realmente en varios idiomas, como audio description, AD, Audiodeskription y Hörfilm, y la marca que las emisoras ponen en tales pistas.
- El campo de texto admite nombres de pista o idiomas, los más deseados primero, separados por comas, por ejemplo: audio description, Spanish. Déjelo vacío para conservar la pista con la que un canal comienza.

Una pista que elija a mano en el reproductor se recuerda para ese canal y tiene prioridad sobre estas reglas la próxima vez que lo vea. La última pista elegida en cualquier lugar se usa en los canales para los que nunca eligió una.

Las grabaciones siguen la misma elección. Una grabación de solo audio conserva la pista que habría oído, y una grabación de video conserva todas las pistas marcando esa como predeterminada.

## Grabaciones {#recordings}

Seleccione una o varias grabaciones en la biblioteca y añádalas a la cola de reproducción. Abra la cola para comprobar el orden. Use Ctrl+Flecha arriba o abajo para mover la selección y Supr para quitarla. Cada grabación se reproduce desde el principio. Detener la reproducción interrumpe la secuencia. También puede dejar que termine la grabación actual. La cola se detiene si un archivo falta, ha cambiado o aún se está grabando. En **Capítulos de la grabación**, elija un capítulo por su nombre y hora de inicio y pulse Intro para ir a él.

En la biblioteca de grabaciones, seleccione un archivo y abra las horas de las incidencias de grabación. Pulse Intro sobre una incidencia para iniciar el reproductor integrado desde ese punto. Las posiciones aproximadas se indican como tales. Se necesita el registro correspondiente al archivo.

El programa puede grabar cualquier canal a un archivo mientras ve otra cosa, o sin reproducir nada.

- Grabaciones > Iniciar grabación (Ctrl+Shift+R) graba el canal resaltado. Pulsado de nuevo, se detiene.
- Grabar en el menú de un canal hace lo mismo, y Grabar en el reproductor integrado (Ctrl+R) graba lo que está viendo.
- Grabaciones > Detener grabación detiene la grabación del canal resaltado, y Detener todas las grabaciones las detiene todas.
- Grabaciones > Abrir carpeta de grabaciones abre la carpeta donde se guardan los archivos.
- Grabaciones > Establecer carpeta de descarga… elige esa carpeta. Las descargas de repetición también van allí.
- Cada grabación escribe un archivo de registro en la carpeta logs, dentro de la carpeta de grabaciones. Si una grabación termina con una advertencia o un error, su mensaje incluye un resumen de las líneas de advertencia, error y error grave encontradas en el registro. Abra el registro para ver los detalles. El registro termina con un resumen: cuánto debía durar la grabación, cuánto duró en realidad y todas las advertencias y errores agrupados por tipo, con los momentos en que ocurrieron.

Grabar lo que ve en el reproductor integrado usa la misma conexión al proveedor, así que funciona incluso con cuentas que permiten un solo flujo a la vez.

Al detener una grabación o salir, el programa da tiempo para terminar de escribir el archivo. El plazo depende del archivo y del formato.

Grabaciones > Supervisión del espacio de grabación comprueba el espacio libre cada cinco segundos mientras se graba. El aviso está activado por defecto por debajo de 1024 MiB. La detención automática está desactivada inicialmente; actívela y elija un umbral, inicialmente de 256 MiB, para solicitar el cierre correcto de los archivos antes de llenar la unidad. El umbral de aviso no puede ser inferior al de detención. Las grabaciones de una misma unidad comparten un aviso y, si se activa la detención, se detienen todas las afectadas. La comprobación no reserva espacio ni garantiza el cierre de archivos en una unidad llena o desconectada.

Grabaciones > Biblioteca de grabaciones muestra archivos terminados de hasta 20 carpetas, incluida la carpeta actual de grabación. Añadir carpeta incorpora una carpeta existente, sin cambiar el destino de las grabaciones nuevas. Quitar carpeta de la biblioteca conserva sus archivos. La carpeta actual de grabación no se puede quitar.

Busque por título, canal o fecha. Reproducir / Reanudar abre el archivo y ofrece la posición guardada, si existe. La duración y el estado se muestran cuando se conocen; los archivos antiguos pueden indicar Desconocido. Se excluyen las grabaciones activas y los archivos abiertos en el reproductor integrado. Cambiar título modifica solo el título visible y conserva el nombre del archivo, la posición y los marcadores. Actualizar vuelve a leer la lista.

Mover a la papelera de grabaciones traslada el archivo a la papelera de la aplicación dentro de su carpeta de grabación, sin liberar espacio. Mostrar grabaciones eliminadas permite verlos. Restaurar grabación devuelve el archivo a su carpeta original sin sobrescribir archivos existentes. En esta vista, Eliminar archivo de grabación lo borra definitivamente tras confirmación. Quitar una entrada de Grabaciones programadas no elimina el archivo multimedia.

Todas las carpetas de grabaciones reúne las carpetas configuradas. Filtre por estado y ordene por fecha, título, duración o tamaño; Descendente invierte el orden. Ctrl+A selecciona todas las filas visibles; se muestran la cantidad y el tamaño total. La papelera, la eliminación permanente y la restauración admiten selección múltiple; reproducir y cambiar el título requieren una grabación. La búsqueda se ejecuta en segundo plano; cerrar no cancela acciones confirmadas.

Biblioteca de grabaciones > Exportar lista a CSV guarda la lista filtrada y ordenada con título, canal, fecha, duración, estado y tamaño. No incluye rutas ni URL de transmisión; protege los prefijos de fórmulas en los textos. Al cerrar, la biblioteca recuerda la carpeta, búsqueda, filtro y ordenación. Al abrirla de nuevo, las grabaciones eliminadas siempre están ocultas. La exportación solo se ejecuta al solicitarla y no vuelve a examinar los archivos multimedia.

En el editor de la cola, **Guardar cola** guarda en orden las grabaciones pendientes con un nombre. Desde la misma ventana puede cargar o eliminar una cola guardada. Los archivos se comprueban por turno. En **Notificaciones de grabación**, puede elegir un cuadro de diálogo, un aviso de voz o solo el historial para los inicios y finales correctos. Para guardar un fragmento, añada un marcador con nombre a una grabación local y elija **Guardar fragmento de grabación** en Reproducción. Elija los límites. El vídeo y el audio se guardan en segundo plano en un MKV nuevo.

### Formato de grabación {#recording-formats}

Grabaciones > Formato de grabación elige cómo se guardan las grabaciones:

- Calidad del proveedor (copia, MKV): el flujo exactamente como se emite, con todas las pistas de audio y subtítulos. Conserva todo lo que el proveedor envía.
- MP4 copia el vídeo original y codifica todas las pistas de audio en AAC con un objetivo de 192 kbit/s por pista. Se omiten los subtítulos y el teletexto. MKA conserva todas las pistas de audio con su codificación original.
- Recodificación x264 (MKV o MP4): un archivo recodificado más pequeño. Usa mucho más tiempo de procesador.
- Solo audio (MP3 V0, FLAC, WAV, AAC M4A u Opus): solo el sonido, útil para radio.

### Grabaciones programadas {#scheduled-recordings}

En las grabaciones programadas, **Revisar los cambios de la guía** busca en el mismo canal hasta seis horas antes y después del inicio original. Compare los horarios, los márgenes y los posibles conflictos antes de confirmar. Las grabaciones manuales y las que se repiten a una hora fija conservan su horario. Puede activar un aviso tras actualizar la guía. Al buscar otra emisión, también se ofrecen fuentes que emiten a la misma hora. Si la cuenta tiene un límite, se muestran las conexiones necesarias y el máximo permitido.

En el menú contextual de una grabación periódica pendiente, elija Omitir solo esta vez. Tras confirmar, se indica la próxima grabación. Si una grabación se perdió, falló o quedó incompleta, puede recuperarla en un archivo aparte mientras el programa siga disponible en el archivo del canal y haya una conexión de grabación libre.

Para grabar un programa futuro, elija Programar grabación sobre un programa en Ver EPG…, Qué hay ahora o una fila de programa en los resultados de búsqueda. Programar grabación sobre un canal abre su guía para que elija primero el programa.

Grabaciones > Grabaciones programadas… enumera cada grabación programada, en curso y terminada con su hora, título, canal, estado y formato.

- La tecla de aplicaciones o Shift+F10 sobre una grabación abre su menú: Actualizar, Cancelar y Eliminar.
- Los menús de programas de View EPG y Qué hay ahora ofrecen Grabar a diario, Grabar semanalmente y Grabar serie junto a Programar grabación. Mientras la aplicación está abierta, una regla de serie busca emisiones futuras con el mismo título en ese canal. Un episodio ya programado, en curso de grabación o grabado correctamente no se vuelve a programar; su número, título o descripción permite identificar las repeticiones.
- Se puede seleccionar más de una grabación; Ctrl+A selecciona todas las filas.
- Supr o Supr del teclado numérico pide confirmación y luego elimina las grabaciones seleccionadas. Si alguna de ellas sigue en curso, el programa la detiene primero.
- Escape cierra la ventana.

Las grabaciones programadas comienzan solas mientras el programa está en ejecución, incluso minimizado a la bandeja del sistema. La ventana se actualiza sola al abrirla y cada vez que una grabación empieza, termina o se cancela, así que la orden Actualizar rara vez hace falta.

Grabaciones > Límites de conexiones para grabaciones asigna entre 1 y 64 conexiones a las grabaciones por cuenta; 0 no añade ningún límite. Reserve capacidad para la reproducción y otros dispositivos; esta opción no consulta el límite real del proveedor. Al programar, se comprueba el máximo de conexiones simultáneas de grabación de la misma cuenta identificada. Superar el presupuesto requiere confirmación; si no se conoce, se muestra el aviso habitual de solapamiento. Si está agotado, se rechaza una grabación nueva y las existentes continúan. Grabar desde el búfer local del reproductor no consume otra conexión al proveedor. Las protecciones existentes para cuentas de un solo flujo siguen vigentes.

El programa pregunta antes de cerrarse si quedan grabaciones programadas esperando a empezar, porque solo pueden empezar mientras el programa está abierto. Si lo cierra de todos modos, esas grabaciones no se iniciarán.

Un archivo no vacío no demuestra por sí solo que una grabación haya finalizado correctamente. Las grabaciones interrumpidas se marcan como Parcial y se conservan sus archivos; una detención voluntaria se indica como Detenida por el usuario. Los episodios fallidos, perdidos o parciales pueden programarse en una emisión posterior, sin reintentar repetidamente la misma emisión. Al actualizar la lista se conserva la selección múltiple y la confirmación de eliminación indica cuántas entradas se quitarán, aunque solo se haya seleccionado parte de la lista.

Si falla el guardado de una cancelación, eliminación o cambio de repetición, se conserva la programación anterior y aparece un error. Antes de guardar otra programación, se crea una copia separada del archivo ilegible. Si tampoco se puede crear esa copia, se bloquean los cambios para proteger el original. Compruebe el espacio y los permisos antes de reiniciar.

En Windows, Grabaciones > Evitar la suspensión automática durante la grabación está activado de forma predeterminada. Solicita que Windows permanezca activo mientras graba, sin mantener encendida la pantalla ni impedir una suspensión iniciada por el usuario, por ejemplo al cerrar la tapa del portátil.

Activar el equipo para grabaciones programadas (Windows) está desactivado de forma predeterminada. Al activarlo, solicita un temporizador de reactivación 60 segundos antes del inicio de la próxima grabación, incluido el margen previo. La aplicación debe permanecer abierta y el hardware y la configuración de energía deben admitir estos temporizadores. No enciende un equipo apagado. Los cambios y cancelaciones actualizan el temporizador; salir de la aplicación lo elimina.

Conflictos de grabación, en Grabaciones programadas, muestra las superposiciones de una entrada seleccionada, incluidos los márgenes. Los detalles indican canal, alias de cuenta y período real de grabación. Editar horarios abre el editor existente. La confirmación ofrece estos detalles y Programar de todos modos. Con un límite de grabación conocido se compara la misma cuenta; sin él se muestran superposiciones, sin afirmar un límite del proveedor.

Seleccione los días de repetición en Programar por hora, o en Grabaciones programadas > Repetir los días seleccionados para una grabación pendiente que no sea una regla de serie. Sin días seleccionados, se graba una sola vez. Al crear una grabación, el primer inicio debe caer en un día elegido. Las repeticiones conservan los horarios locales, los intervalos nocturnos y los márgenes; se omiten los intervalos inexistentes por el cambio de hora. Mantenga la aplicación abierta. Se siguen aplicando los límites de conexiones.

Elija Buscar otra emisión en el menú contextual de una grabación pendiente o en el diálogo de conflictos. Se buscan emisiones en los próximos 14 días. Un número de episodio coincidente identifica el mismo episodio. Si solo coincide el título, se indica una posible repetición. Revise la hora y los conflictos antes de confirmar. Los demás horarios se conservan.

En el menú contextual de las grabaciones programadas puede pausar una regla de grabación periódica o de serie entre dos fechas, ambas incluidas. La grabación se reanuda con la siguiente emisión prevista. Puede quitar la pausa antes. Seleccione varias grabaciones futuras para exportarlas a un único archivo .ics con sus márgenes de grabación. Al salir, la aplicación pide confirmación antes de detener una grabación en curso y termina de escribir los archivos. Antes de confirmar, se muestran la primera grabación que se omitirá y la primera posterior a la pausa, si se conocen sus horarios.

En Grabaciones programadas, pulse Ctrl+F para filtrar por título o canal. Puede ver los próximos siete días, las grabaciones fallidas y parciales o las reglas en pausa. Borre la búsqueda y elija Todo para volver a la lista completa.

### Margen de programación {#schedule-padding}

Los programas rara vez empiezan y terminan exactamente a tiempo. Grabaciones > Margen de programación… fija cuántos minutos antes de un programa comienza una grabación programada, y cuántos minutos después de su fin sigue grabando. Las grabaciones manuales no se ven afectadas. Las descargas de repetición usan los mismos minutos: la ventana de archivo que se pide al proveedor se amplía con ellos siempre que el proveedor pueda servirla, y la descarga se reintenta cuando el archivo llega más corto que el programa.

En el menú contextual de una grabación pendiente, seleccione Ajustar los márgenes de esta grabación. Se conserva el horario original del programa. Para una grabación recurrente también puede aplicar el cambio a las próximas emisiones.

### Apagado tras las grabaciones {#shutdown-after-recordings}

Grabaciones > Apagar el equipo cuando terminen las grabaciones apaga el equipo cuando toda grabación en curso y programada haya terminado, útil para una grabación de madrugada.

Nunca se activa mientras algo siga grabando o esperando en la agenda. Cuando llega el momento, una ventana cuenta atrás 60 segundos; el foco está en Cancelar apagado, así que Intro o Escape lo detienen, y Apagar ahora no espera. La opción se desactiva sola tras usarse o cancelarse.

## Transmisión {#casting}

Transmitir envía un canal a un televisor o altavoz de su red: Chromecast y otros dispositivos Google Cast, altavoces AirPlay, renderizadores DLNA y UPnP, altavoces Sonos, reproductores Roku y Kodi.

Archivo > Transmitir a… busca en su red y enumera los dispositivos que encuentra, cada uno seguido de su tipo. Elija un dispositivo y Conectar. Una vez conectado, reproducir un canal lo envía al dispositivo. Los altavoces, como AirPlay y Sonos, reproducen el sonido del canal. Elegir de nuevo Transmitir a… desconecta.

El botón Transmitir del reproductor integrado, Reproductor > Transmitir / Conectar… (Ctrl+Shift+C) y Ctrl+C en el reproductor hacen lo mismo.

Para transmitir, el equipo y el dispositivo deben estar en la misma red.

## Información de la cuenta {#account-info}

Archivo > Información de la cuenta (Ctrl+Shift+A) muestra el estado de sus cuentas de Xtream Codes y Stalker Portal: si la cuenta está activa, su fecha de caducidad y los días restantes, si es de prueba, y cuántas conexiones permite y tiene abiertas. Las cuentas halladas en direcciones de listas también se enumeran.

Elija una cuenta en la lista; sus detalles aparecen en el campo de solo lectura de abajo. Actualizar pregunta de nuevo al proveedor, y Copiar detalles pone los detalles en el portapapeles. Las contraseñas nunca se muestran.

## Opciones {#options}

El menú Opciones contiene los ajustes del programa. Cada uno se guarda en cuanto lo cambia.

- Reproductor multimedia a usar: vea Reproductor multimedia.
- Pista de audio preferida: vea Pista de audio preferida.
- Idioma: vea Idioma.
- Minimizar a la bandeja del sistema: vea Bandeja del sistema.
- Mostrar el reproductor al presionar Entrar: activado, reproducir un canal muestra la ventana del reproductor integrado. Desactivado, la reproducción empieza y el foco se queda en la lista de canales.
- Mostrar la URL del flujo: añade el campo URL del flujo tras la descripción del episodio en la ventana principal.
- Buscar actualizaciones automáticamente: vea Actualizaciones.
- Anuncios automáticos: elija Ninguno, Sólo errores, Eventos importantes o Estado detallado para obtener comentarios automáticos del reproductor y del canal. El mismo menú activa o desactiva por separado tres tipos de anuncios: Reproducción, Subtítulos y Guía.
- Atajos de teclado: cambia la combinación de teclas de un comando. Se rechazan los atajos conflictivos; reinicie el programa después de guardar.
- Configuración de exportación y configuración de importación: guarde o restaure una copia de seguridad cifrada de listas de reproducción, fuentes de guías, favoritos y preferencias. Guarde la contraseña de respaldo; lo necesita para restaurar las credenciales del proveedor. La importación primero explica y guarda una copia de recuperación cifrada y verificada de sus ajustes actuales con una contraseña nueva que usted crea, y luego pide la contraseña existente de la copia de seguridad que se va a importar; cancelar deja sus ajustes sin cambios.
- Ajustes de reproducción y actualización: el búfer del reproductor, la máxima calidad de transmisión, cada cuánto se actualizan las listas de reproducción (cada tres horas de forma predeterminada) y la guía de programación, y si se reproduce el último canal visto al iniciar el programa.

### Idioma {#language}

Opciones > Idioma elige el idioma del programa. Automático sigue al de su Windows o escritorio y usa inglés cuando no hay traducción para él. El cambio se aplica por completo tras reiniciar el programa.

El programa está disponible en inglés, español, árabe, portugués de Brasil, francés, alemán, ruso, turco, italiano, polaco, hindi, chino simplificado, japonés, húngaro y ucraniano. Las correcciones y los nuevos idiomas son bienvenidos; vea Obtener ayuda.

### Bandeja del sistema {#system-tray}

Cuando Opciones > Minimizar a la bandeja del sistema está activado, cerrar o minimizar la ventana principal la oculta en el área de notificación en lugar de salir, así las grabaciones programadas siguen. Active el icono de la bandeja para recuperar la ventana. Su menú también tiene Restaurar, Controles del reproductor, Detener grabación(es) mientras algo graba, y Salir. Salir usa la misma confirmación que cerrar la ventana: cada grabación en espera se nombra con su hora local programada, para que pueda cancelar la salida en vez de saltársela sin querer.

Para salir del programa por completo, use Archivo > Salir (Ctrl+Q).

## Actualizaciones {#updates}

En Windows el programa puede actualizarse solo. Ayuda > Buscar actualizaciones… busca una versión nueva ahora, y Opciones > Buscar actualizaciones automáticamente comprueba en segundo plano de vez en cuando.

Cuando hay una actualización disponible, se le indica qué novedades trae y se le pregunta si desea instalarla. La descarga se comprueba antes de instalar nada. A partir de ahí, una sola ventana de actualización permanece en pantalla durante todo el proceso: indica qué ocurre en cada paso, ofrece Cancelar mientras se descarga, sigue visible mientras el programa se cierra y se instala la actualización, y le avisa cuando la nueva versión se ha iniciado. Se conservan su configuración, sus favoritos y sus grabaciones.

En Linux, instale el paquete nuevo sobre el antiguo.

Ayuda > Novedades muestra los cambios de cada versión, de la más reciente a la más antigua. Los títulos de las secciones siempre están en su idioma. Las notas de las tres versiones más recientes se muestran en su idioma una vez traducidas, lo que puede ocurrir poco después de una versión; hasta entonces, y para versiones anteriores, aparecen en inglés.

## Solución de problemas {#troubleshooting}

- Ayuda > Abrir carpeta de registros abre la carpeta con los archivos de registro del programa, incluido el registro de las importaciones de guía y un registro por grabación.
- Ayuda > Copiar registro e información de depuración copia un informe con la versión del programa, su sistema y líneas de registro recientes al portapapeles, listo para pegar en un informe de error. Contiene sus direcciones de flujo, que pueden incluir su inicio de sesión del proveedor; revíselo antes de compartirlo públicamente.

Problemas comunes:

- Un canal no reproduce: muchos proveedores permiten un solo flujo por cuenta a la vez. Detenga otra reproducción, grabación o descarga de la misma cuenta e inténtelo de nuevo.
- Un canal no tiene guía: compruebe que una de sus fuentes EPG lo cubra, e importe la guía de nuevo.
- La reproducción se entrecorta: el reproductor integrado ajusta su búfer por sí mismo. Puede subir internal_player_buffer_seconds e internal_player_max_buffer_seconds en iptvclient.conf para un búfer más paciente.
- La repetición dice que el programa no está disponible: probablemente es más antiguo que el archivo de su proveedor.

## Atajos de teclado {#keyboard-shortcuts}

En cualquier lugar:

- F1: ayuda sobre lo que esté usando.

Ventana principal:

- Ctrl+M: Administrador de listas de reproducción.
- Ctrl+E: Administrador de EPG.
- Ctrl+I: Importar EPG a la base de datos.
- Ctrl+W: Qué hay ahora.
- Ctrl+Shift+A: Información de la cuenta.
- Ctrl+D: añadir el canal seleccionado a favoritos, o quitarlo.
- Supr: quitar el canal seleccionado de favoritos, en la categoría Favoritos.
- Ctrl+Shift+R: iniciar o detener la grabación del canal seleccionado.
- Ctrl+Shift+D: mostrar las ventanas de descarga de repetición.
- Ctrl+Shift+J: mostrar el reproductor integrado.
- Ctrl+0: vuelve al canal anterior. Ctrl+H: elige un canal visto recientemente. Ctrl+G: ingresa un número de canal.
- Ctrl+Av Pág y Ctrl+Re Pág: canal siguiente y anterior de la lista.
- Ctrl+Shift+I: anuncia lo que se está reproduciendo ahora y lo próximo, incluido el estado de la grabación.
- Ctrl+Shift+P: reproducir o pausar el reproductor integrado.
- Ctrl+Shift+S: detener el reproductor integrado.
- Ctrl+Shift+C: transmitir o conectar.
- Ctrl+Arriba y Ctrl+Abajo: volumen del reproductor integrado.
- Intro: reproducir el canal seleccionado.
- Tecla de aplicaciones o Shift+F10: el menú del canal.
- Ctrl+Q: salir.

Reproductor integrado:

- Espacio: pulsar el botón con foco, como Pausar.
- Ctrl+P: reproducir o pausar.
- Ctrl+S: detener.
- Ctrl+R: grabar.
- S: Ciclo de pistas de subtítulos. I: Anuncia lo que está sonando. Mayús+S: leer subtítulos en voz alta. C: leer el subtítulo actual. Re Pág y Av Pág: subtítulos anteriores y posteriores.
- N y P: canal siguiente y anterior. Mayús+I: información de la transmisión.
- Arriba y Abajo: volumen en pasos de 2%; con Ctrl, pasos de 5%.
- A: siguiente pista de audio.
- D: dispositivo de salida de audio.
- Ctrl+C: transmitir.
- F11: pantalla completa; Escape la abandona.
- Ctrl+W: ocultar el reproductor.
- Ctrl+Q: cerrar el reproductor.

Listas de fuentes en el Administrador de listas de reproducción y el Administrador de EPG:

- F2: renombrar.
- Supr: eliminar.
- Ctrl+E: editar.

## Obtener ayuda {#support}

Preguntas, informes de errores y noticias de versiones:

- El grupo de Telegram SerrebiProjects: https://t.me/SerrebiProjects
- Informes de errores y sugerencias en GitHub: https://github.com/serrebidev/Accessible-IPTV-Client/issues

Ayuda > Acerca de… muestra la versión en uso y enlaza ambos. Al reportar un problema, Ayuda > Copiar registro e información de depuración da los detalles necesarios para rastrearlo. Ayuda > Informar de un problema en GitHub pide un título y una descripción y abre la página de nueva incidencia de GitHub con ambos rellenados y tu versión añadida; inicia sesión y pulsa «Create».

Si el navegador no abre el informe, vuelva a intentarlo o copie el título y la descripción con «Copiar informe».

## Herramientas personales {#personal-tools}

En una lista de favoritos con nombre, seleccione un canal no disponible y elija Volver a vincular el canal no disponible. Busque el canal de sustitución y confirme la selección. Se conserva su posición en la lista.

Mantenga la aplicación abierta para las grabaciones programadas, recordatorios y avisos de búsquedas guardadas. Los recordatorios y avisos de búsqueda no reactivan el equipo. Las grabaciones pueden solicitar un temporizador en Windows si se activa la opción descrita en Grabaciones programadas.

- Grabaciones > Programar por horario funciona sin guía. Introduzca la hora local como AAAA-MM-DD HH:MM y elija la ocurrencia si hay un cambio de hora. Editar horarios modifica una grabación pendiente o el final de una activa. Confirme los conflictos de conexión según Grabaciones programadas; duración máxima de siete días.
- En reproducción a la carta, Ctrl+Left/Right salta 10 segundos, Ctrl+Shift+Left/Right 60 segundos, Ctrl+T abre el salto temporal y T anuncia el tiempo transcurrido, total y restante. Los atajos son configurables. Se requiere una transmisión que permita saltos y tenga duración conocida; el directo no cambia.
- Ver > Listas de favoritos permite hasta 50 listas con nombre y 2000 canales cada una, independientes de los favoritos originales. Seleccione un canal antes de abrir la ventana para añadirlo. Mover arriba/abajo o Ctrl+Up/Down cambia el orden. Los canales ausentes se conservan, pero no se reproducen hasta estar disponibles.
- Ver > Búsquedas de programas guardadas almacena hasta 30 búsquedas en títulos o descripciones para todos los canales, el seleccionado o una instantánea de una lista de favoritos. Tras importar la guía y cada 15 minutos se revisan los próximos 14 días. Máximo de 500 resultados por búsqueda; limítela si se trunca. Los ajustes de anuncios controlan los nuevos resultados. Puede crear recordatorios o grabaciones desde ellos.
- La exportación cifrada incluye horarios, recordatorios e historial de búsqueda, sin archivos multimedia. La importación muestra cuántos registros reemplazará y cierra la aplicación; vuelva a abrirla para terminar. Finalice antes las grabaciones y descargas. Las grabaciones pasadas o ya iniciadas no se reinician. Las copias antiguas solo reemplazan los ajustes y conservan horarios y recordatorios locales. Antes de importar, se guarda una copia de recuperación cifrada y verificada de sus ajustes actuales con su propia contraseña nueva; solo entonces elige la copia de seguridad e introduce su contraseña existente. Las contraseñas vacías o que no coinciden se pueden corregir y reintentar, o cancelar sin cambiar sus ajustes.

Ver > Historial de notificaciones conserva las últimas 200 notificaciones encoladas durante la sesión actual. Seleccione una para leer Detalles; Actualizar renueva la lista y Copiar detalles copia el texto. Se ocultan las credenciales reconocibles en URL y líneas de autenticación tanto en el historial como al copiar. Esto no garantiza que cualquier mensaje carezca de datos privados. Limpiar historial pide confirmación. El historial se pierde al cerrar la aplicación; los archivos de registro existentes no se modifican.

El guardado de recordatorios e historial de búsquedas, el cifrado de copias y las operaciones con archivos se ejecutan en segundo plano. Un fallo de escritura conserva los datos anteriores. Las entradas con estados no válidos se omiten después de preservar el archivo original; si no es posible, se bloquean los cambios. El índice de grabaciones tiene un límite de tamaño común para lectura y escritura; un reemplazo demasiado grande no sobrescribe el anterior.
