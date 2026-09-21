#set page(
  paper: "us-letter",
  margin: (x: 2.5cm, top: 2.5cm, bottom: 2.4cm),
  header: context {
    let p = counter(page).get().first()
    if p > 1 [
      #grid(
        columns: (1fr, 1fr),
        align(left)[#text(size: 8.5pt, fill: rgb("#333333"))[Evidencia GA2-291901060-AA1-EV03]],
        align(right)[#text(size: 8.5pt, fill: rgb("#333333"))[Informe Técnico: Componentes en Sector Lácteo]]
      )
      #v(-3pt)
      #line(length: 100%, stroke: 0.5pt + rgb("#666666"))
    ]
  },
  footer: context {
    let p = counter(page).get().first()
    align(center)[#text(size: 9pt)[#p]]
  }
)

#set text(
  font: "New Computer Modern",
  size: 9.8pt,
  lang: "es"
)

#set par(
  justify: true,
  leading: 0.65em,
  first-line-indent: 1.5em
)

#set list(spacing: 9pt)
#set enum(spacing: 9pt)

#set heading(numbering: "1.1.")

// Espaciado generoso y elegante antes y después de cada título y subtítulo
#show heading: it => {
  set text(weight: "bold")
  if it.level == 1 {
    v(17pt)
    text(size: 12pt)[#it]
    v(10pt)
  } else if it.level == 2 {
    v(14pt)
    text(size: 10.5pt)[#it]
    v(8pt)
  } else {
    v(11pt)
    text(size: 9.8pt)[#it]
    v(6pt)
  }
}

#show figure: it => {
  v(9pt)
  it
  v(9pt)
}
#show figure: set text(size: 8.2pt)
#show table.cell: set text(size: 8pt)

// =========================================================================
// PÁGINA 1: PORTADA ACADÉMICA, RESUMEN E ÍNDICE DE CONTENIDO
// =========================================================================
#align(center)[
  #text(size: 11pt, weight: "bold")[SERVICIO NACIONAL DE APRENDIZAJE (SENA)] \
  #v(2pt)
  #text(size: 9.5pt, weight: "bold")[INFORME TÉCNICO DE EVALUACIÓN DE COMPONENTES] \
  #v(8pt)
  #text(size: 13pt, weight: "bold")[Clasificación y Características de los Componentes para Tarjetas Electrónicas en el Sector Lácteo de Carlosama (Nariño)] \
  #v(6pt)
  #text(size: 9pt)[
    *Evidencia:* GA2-291901060-AA1-EV03 \
    *Aprendiz:* Hernan Jair Telpiz Cuaran \
    *Programa de Formación:* Tecnólogo en Desarrollo de Productos Electrónicos \
    *Ficha:* 3466155 \
    *Fecha de Presentación:* Septiembre de 2026
  ]
]

#v(4pt)
#line(length: 100%, stroke: 0.5pt)
#v(4pt)

#[
  #set par(first-line-indent: 0pt, leading: 0.54em)
  #text(size: 9pt)[
    *Resumen* --- El presente informe documenta el relevamiento, caracterización y análisis taxonómico de los componentes electrónicos implementados en una tarjeta de circuito impreso (PCB) orientada a solucionar problemáticas críticas en la cadena productiva láctea del municipio de Cuaspud-Carlosama (Nariño). A partir de las exigencias térmicas para la conservación de leche cruda a $4~°"C"$ en tanques de enfriamiento veredales y el monitoreo de humedad en pasturas altoandinas, se analiza la arquitectura de hardware del sistema de telemetría SML-400. Se clasifica de forma sistemática la totalidad de sus componentes bajo cuatro criterios normativos del SENA: estructura física (discretos e integrados), material base (semiconductores y no conductores), principio de funcionamiento (activos y pasivos) y tipo de energía que interactúa (electromagnéticos, electroacústicos y optoelectrónicos). Finalmente, se desglosan sus hojas de datos y se evalúan los requerimientos de ensamble bajo la norma IPC-A-610G Clase 2.

    #v(3pt)
    *Palabras clave:* Tarjeta electrónica PCB, componentes discretos, circuitos integrados, semiconductores, cadena de frío láctea, telemetría agropecuaria, Carlosama Nariño, IPC-A-610.
  ]
]

#v(6pt)

#outline(
  title: [Índice de Contenido],
  indent: auto,
  depth: 1
)



// =========================================================================
// PÁGINA 2: OBJETIVOS Y DIAGNÓSTICO EN CARLOSAMA
// =========================================================================
= Objetivos de la Evidencia

== Objetivo General
Elaborar un informe técnico exhaustivo sobre la clasificación, selección y características funcionales de los componentes electrónicos ensamblados en una tarjeta de circuito impreso (PCB) aplicada al sector productivo lechero de Cuaspud-Carlosama (Nariño), fundamentando su análisis en hojas de datos comerciales y normas internacionales de manufactura IPC.

== Objetivos Específicos
- *Caracterizar las necesidades tecnológicas del sector lechero* de Carlosama (Nariño), focalizando los cuellos de botella en la conservación de la cadena de frío y el balance hídrico de pasturas.

- *Describir la topología de hardware* de la tarjeta de telemetría y control SML-400, desglosando sus bloques de alimentación, procesamiento, acondicionamiento de señales y conmutación de potencia.

- *Clasificar metódicamente los componentes* de acuerdo con los cuatro criterios formativos del SENA: estructura física, material de fabricación, funcionamiento circuital y tipo de energía transformada.

- *Analizar las especificaciones de hojas de datos (datasheets)* para componentes críticos (ESP32, LM358, MP1584, MOSFET IRF540N, diodo Zener y optoacoplador 4N35), verificando sus márgenes térmicos y de sobretensión.

- *Establecer pautas de ensamble y control de calidad* basadas en los estándares IPC-A-610G e IPC J-STD-001G para garantizar durabilidad en ambientes con alta humedad relativa y vibraciones mecánicas.

= Contextualización del Sector Productivo Lácteo en Carlosama (Nariño)

== Dinámica Pecuaria y Problemática de la Cadena de Frío
El municipio de Cuaspud, cuya cabecera urbana es Carlosama, se localiza en la subregión del Altiplano de Túquerres e Ipiales (departamento de Nariño), a una altitud media de $3.050~"m.s.n.m."$ y con temperaturas medias que oscilan entre $8~°"C"$ y $12~°"C"$. Esta región constituye uno de los polos ganaderos de leche especializada más productivos del país, caracterizado por el pastoreo de razas bovinas de alta genética (Holstein, Normando y sus cruces). La producción diaria de leche cruda es acopiada por cooperativas campesinas y pasteurizadoras industriales, representando el principal sustento socioeconómico de la comunidad rural.

No obstante, las fincas lecheras ubicadas en veredas como Macas, Carchi, San Francisco y La Cruz afrontan dos vulnerabilidades operativas severas:

+ *Pérdida de la cadena de frío en tanques de almacenamiento:* Tras el ordeño matutino y vespertino, la leche ingresa a los tanques de enfriamiento a una temperatura corporal de aproximadamente $35~°"C"$. La normativa sanitaria exige descender la temperatura por debajo de $4~°"C"$ en menos de dos horas para inhibir la multiplicación bacteriana. Las fallas recurrentes en la red de suministro eléctrico rural o las averías mecánicas no detectadas a tiempo en el compresor provocan la acidificación del lote lácteo, causando el rechazo total del producto en la planta pasteurizadora con cuantiosas pérdidas financieras.

+ *Degradación de praderas por heladas y estrés hídrico:* En épocas secas o durante las heladas nocturnas características del páramo andino, los pastizales (Kikuyo y Ryegrass) sufren estrés fisiológico severo. El control manual del riego por aspersión resulta ineficiente en términos de consumo energético y recurso hídrico, requiriéndose una dosificación automática basada en mediciones precisas de humedad de suelo.



// =========================================================================
// PÁGINA 3: EMPRESAS DEL SECTOR Y ARQUITECTURA DE LA PCB
// =========================================================================
== Exploración de Empresas del Sector Eléctrico-Electrónico
A partir de la exploración de catálogos y plataformas de ingeniería de empresas nacionales y talleres especializados del sur del país, se evaluaron tres referentes tecnológicos involucrados en el suministro de soluciones para el sector productivo:

#figure(
  caption: [Empresas del sector eléctrico-electrónico y su vinculación con el sector productivo.],
  table(
    columns: (1.3fr, 1.1fr, 1.8fr, 1.8fr),
    stroke: none,
    table.hline(stroke: 1.0pt),
    [*Empresa / Organización*], [*Ubicación*], [*Línea Tecnológica*], [*Capacidades de Ensamble*],
    table.hline(stroke: 0.5pt),
    [*Colcircuitos S.A.S.*],
    [Medellín / Nacional],
    [Manufactura electrónica (EMS), telemetría IoT, controladores para cadena de frío.],
    [Líneas automáticas SMT de alta velocidad, pick-and-place para 0402, QFN y BGA; inspección AOI.],
    [*Celsa S.A.S.*],
    [Medellín / Nacional],
    [Medición inteligente, protecciones eléctricas y tableros de transferencia.],
    [Ensamble industrial de potencia y control, pruebas dieléctricas de aislamiento bajo norma IEC.],
    [*Integradores Electrónicos del Sur*],
    [Pasto / Ipiales],
    [Automatización de tanques de leche, variadores solares y telemetría rural.],
    [Diseño e integración de PCBs a medida, ensamble mixto SMD/THT con protección contra condensación.],
    table.hline(stroke: 1.0pt)
  )
)

= Producto Electrónico Regional y Arquitectura de la Tarjeta PCB

== Sistema de Telemetría Láctea y Control de Riego (SML-400)
El dispositivo analizado corresponde al *Sistema de Monitoreo Lácteo y Control de Riego SML-400*, instalado en salas de ordeño de Carlosama para supervisar la temperatura de la leche cruda ($< 4~°"C"$), activar el agitador mecánico y dosificar el riego de pasturas.

== Bloques Circuitales de la Tarjeta Electrónica Principal
La tarjeta PCB está fabricada en sustrato FR-4 de doble faz ($1.6~"mm"$ de espesor). Físicamente, el circuito se distribuye en cinco etapas funcionales:

#figure(
  caption: [Distribución de bloques funcionales de la tarjeta electrónica SML-400.],
  table(
    columns: (1.4fr, 1.9fr, 2.7fr),
    stroke: none,
    table.hline(stroke: 1.0pt),
    [*Bloque Circuital*], [*Función en el Sistema Lácteo*], [*Componentes Principales Empleados*],
    table.hline(stroke: 0.5pt),
    [*1. Alimentación y Respaldo*],
    [Conversión de $12~"V"$ DC a $3.3~"V"$ lógicos; carga y conmutación de batería de litio.],
    [CI regulador Step-Down MP1584, CI cargador TP4056, diodo Schottky SS34, inductores de $10~mu"H"$, capacitores electrolíticos y cerámicos.],
    [*2. Procesamiento Central*],
    [Control térmico PID, temporización de agitación y procesamiento de telemetría.],
    [Microcontrolador SoC ESP32-WROOM-32D, oscilador de cuarzo de $32.768~"kHz"$, pulsador de reset y red pull-up.],
    [*3. Acondicionamiento Analógico*],
    [Amplificación y filtrado de la sonda de temperatura de leche y sensor de humedad.],
    [CI amplificador operacional doble LM358 en encapsulado SOIC-8, red resistiva de precisión al 1%, capacitores MLCC de $100~"nF"$],
    [*4. Comunicación y Telemetría*],
    [Transmisión de alarmas por red celular GSM y enlace de radiofrecuencia rural.],
    [Módulo celular SIM800L / LoRa SX1278, conector de antena SMA, diodos de protección TVS y capacitor tantalio de $470~mu"F"$],
    [*5. Conmutación de Potencia*],
    [Activación de contactores para el compresor frigorífico y electroválvula de riego.],
    [Optoacoplador 4N35, transistor MOSFET IRF540N, diodo de rueda libre 1N4007, diodo Zener 12V BZX55C12 y relé de $12~"V"$.],
    table.hline(stroke: 1.0pt)
  )
)



// =========================================================================
// PÁGINA 4: CLASIFICACIÓN TAXONÓMICA SISTEMÁTICA
// =========================================================================
= Clasificación Taxonómica Sistemática de Componentes Electrónicos

== Fundamentación de los Criterios de Clasificación
En concordancia con los referentes formativos del SENA (Competencia 291901060), los componentes de la tarjeta SML-400 se clasifican bajo cuatro criterios físicos e ingenieriles:

- *Estructura física:* Discrimina entre componentes *discretos* (encapsulados como una única unidad funcional individual con terminales exteriores, como un transistor o una resistencia) e *integrados* (aquellos que combinan múltiples elementos interconectados sobre una misma pastilla de silicio, como amplificadores operacionales o microcontroladores).

- *Material base de elaboración:* Distingue los componentes *semiconductores* (elaborados a base de silicio o germanio dopados, cuya conductividad varía con la polarización o temperatura) frente a componentes *no conductores / pasivos* (conductores metálicos, aislantes dieléctricos o ferritas magnéticas).

- *Principio de funcionamiento:* Agrupa elementos *activos* (capaces de controlar, amplificar, regular o conmutar señales y corrientes) y componentes *pasivos* (aquellos que no entregan energía neta ni amplificación, limitándose a disipar calor o almacenar energía en campos eléctricos o magnéticos).

- *Tipo de energía transformada:* Identifica componentes *electromagnéticos* (intercambio entre electricidad y magnetismo/fuerza motriz), *electroacústicos* (conversión bidireccional entre electricidad y sonido) y *optoelectrónicos* (conversión entre corriente eléctrica y radiación luminosa).

== Matriz de Clasificación de la Tarjeta SML-400
La Tabla 3 compendia la clasificación taxonómica de los doce componentes esenciales identificados en la tarjeta electrónica del sector lácteo.

#figure(
  caption: [Matriz de clasificación sistemática de componentes de la tarjeta SML-400.],
  table(
    columns: (1.5fr, 1.0fr, 1.4fr, 1.4fr, 1.1fr),
    stroke: none,
    table.hline(stroke: 1.0pt),
    [*Componente*], [*Estructura*], [*Material Base*], [*Funcionamiento*], [*Energía*],
    table.hline(stroke: 0.5pt),
    [Resistor $10~"k"Omega$, 1%], [Discreto], [No conductor / Metal], [Pasivo (disipador)], [Eléctrica],
    [Capacitor cerámico $100~"nF"$], [Discreto], [No conductor / Cerámica], [Pasivo (almacena $E$)], [Eléctrica],
    [Inductor blindado $10~mu"H"$], [Discreto], [No conductor / Ferrita], [Pasivo (almacena $B$)], [Electromagnético],
    [Diodo rectificador 1N4007], [Discreto], [Semiconductor (Silicio)], [Activo (control unidireccional)], [Eléctrica],
    [Diodo Zener BZX55C12], [Discreto], [Semiconductor (Silicio PN)], [Activo (regulación de tensión)], [Eléctrica],
    [Diodo LED SMD 0805], [Discreto], [Semiconductor (InGaN)], [Activo (control luminoso)], [Optoelectrónico],
    [MOSFET IRF540N], [Discreto], [Semiconductor (Silicio N)], [Activo (conmutación / ganancia)], [Eléctrica],
    [Optoacoplador 4N35], [Integrado], [Semiconductor híbrido], [Activo (aislamiento galvánico)], [Optoelectrónico],
    [Op-Amp dual LM358], [Integrado], [Semiconductor monolítico], [Activo (amplificación analógica)], [Eléctrica],
    [SoC ESP32-WROOM], [Integrado], [Semiconductor CMOS], [Activo (cómputo y modulación)], [Eléctrica / RF],
    [Zumbador piezoeléctrico], [Discreto], [No conductor / Cerámica], [Pasivo / Transductor], [Electroacústico],
    [Relé electromecánico $12~"V"$], [Discreto], [No conductor / Cobre-Fe], [Pasivo (actuador por bobina)], [Electromagnético],
    table.hline(stroke: 1.0pt)
  )
)



// =========================================================================
// PÁGINA 5: DISCUSIÓN FORMATIVA Y CIRCUITOS INTEGRADOS CRÍTICOS
// =========================================================================
== Discusión Técnica sobre Clasificación Formativa y Teoría Circuital
Un aspecto formativo de vital relevancia analizado en la tarjeta SML-400 radica en la frontera entre la clasificación pedagógica y la teoría de redes eléctricas:

- *Diodos y Semiconductores en la Taxonomía Formativa:* En la clasificación didáctica del SENA según su funcionamiento, dispositivos como el diodo rectificador 1N4007 y el diodo Zener BZX55C12 se catalogan como *activos* debido a su facultad para ejercer *control*, regulación de umbral y conducción no lineal sobre la corriente.

- *Análisis Físico y Térmico Riguroso:* En teoría estricta de circuitos, los diodos carecen de ganancia de potencia ($v(t) dot i(t) >= 0$), por lo que físicamente son dispositivos *pasivos no lineales*. En el diseño de la PCB, esta disipación térmica ($P_D = V_F dot I_F$) debe ser calculada exhaustivamente para evitar derivas térmicas que afecten la precisión de las lecturas analógicas del tanque de leche.

= Análisis Técnico de Componentes Activos e Integrados

== Circuitos Integrados de Control y Procesamiento
Los circuitos integrados constituyen el núcleo computacional y de conversión de la tarjeta electrónica:

=== Microcontrolador SoC ESP32-WROOM-32D (Espressif Systems)
Módulo embebido dotado de microprocesador Xtensa Dual-Core 32-bit LX6 operando a una frecuencia de hasta $240~"MHz"$. Incorpora memoria ROM de $448~"kB"$, SRAM de $520~"kB"$ y memoria Flash SPI externa de $4~"MB"$. En el sistema SML-400, ejecuta el lazo de control de temperatura de la leche, gestiona las lecturas del ADC y modula la conectividad inalámbrica. Su tensión de alimentación nominal es de $3.3~"V"$ ($3.0~"V" - 3.6~"V"$). La hoja de datos resalta una corriente de consumo en modo de transmisión Wi-Fi/RF de hasta $240~"mA"$, mientras que en modo de reposo profundo (*Deep Sleep*) consume apenas $5~mu"A"$, posibilitando una prolongada autonomía cuando el equipo opera con batería durante cortes de energía en Carlosama.

=== Amplificador Operacional Doble LM358DR (Texas Instruments)
Circuito integrado monolítico montado en encapsulado SOIC-8. Contiene dos amplificadores operacionales independientes de alta ganancia y compensación de frecuencia interna. Diseñado para operar desde una sola fuente de alimentación en un rango amplio de $3~"V"$ a $32~"V"$. En la tarjeta SML-400 se configura en topología no inversora para acondicionar el diferencial de milivoltios emitido por la sonda de inmersión PT100. Posee un ancho de banda de ganancia unitaria de $1~"MHz"$, consumo de corriente en reposo de únicamente $0.7~"mA"$ y tensión de offset de entrada típica de $2~"mV"$, adecuada para mediciones térmicas con resolución de $plus.minus 0.1~°"C"$.

=== Regulador Conmutado Step-Down MP1584EN (Monolithic Power Systems)
Convertidor reductor DC-DC monolítico de alta frecuencia ($1.5~"MHz"$) en encapsulado SOIC-8EP con pad térmico disipador en la base. Acepta voltajes de entrada entre $4.5~"V"$ y $28~"V"$ y suministra hasta $3~"A"$ de corriente continua a $3.3~"V"$. Gracias a su conmutación por transistor MOSFET de potencia interno de $100~"m"Omega$, alcanza rendimientos de conversión de hasta el 92 %, superando a reguladores lineales tradicionales que disiparían excesivo calor en un gabinete estanco.



// =========================================================================
// PÁGINA 6: SEMICONDUCTORES DISCRETOS Y COMPONENTES PASIVOS
// =========================================================================
== Semiconductores Discretos de Potencia y Regulación
La interfaz física con los actuadores de la sala de ordeño se efectúa mediante dispositivos semiconductores discretos:

#figure(
  caption: [Especificaciones críticas de semiconductores discretos montados en la PCB.],
  table(
    columns: (1.3fr, 1.5fr, 1.4fr, 1.8fr),
    stroke: none,
    table.hline(stroke: 1.0pt),
    [*Componente*], [*Rol Circuital*], [*Estructura de Juntura*], [*Límites Absolutos de Datasheet*],
    table.hline(stroke: 0.5pt),
    [*MOSFET IRF540N*],
    [Conmutador de lado bajo para relé del compresor],
    [Canal N unipolar, silicio HEXFET],
    [$V_(D S) = 100~"V"$, $I_D = 33~"A"$ a $25~°"C"$, $R_(D S("on")) = 44~"m"Omega$, $V_(G S("th")) = 2.0 - 4.0~"V"$.],
    [*Diodo Zener BZX55C12*],
    [Recortador y referencia de sobretensión de $12~"V"$],
    [Unión PN silicio dopaje abrupto],
    [$V_Z = 12~"V" plus.minus 5%$, $P_("máx") = 500~"mW"$, $I_(Z T) = 5~"mA"$, impedancia dinámica $Z_Z = 25~Omega$.],
    [*Diodo Schottky SS34*],
    [Diodo de libre rueda del regulador MP1584],
    [Barrera metal-semiconductor],
    [$V_(R R M) = 40~"V"$, $I_(F(A V)) = 3~"A"$, $V_F = 0.50~"V"$ a $3~"A"$, tiempo de recuperación casi nulo.],
    [*Diodo 1N4007*],
    [Supresor de fuerza contraelectromotriz (Flyback)],
    [Unión PN de difusión de silicio],
    [$V_(R R M) = 1000~"V"$, $I_(F(A V)) = 1.0~"A"$, sobrecorriente pico transitoria no repetitiva de $30~"A"$.],
    table.hline(stroke: 1.0pt)
  )
)

= Análisis Técnico de Componentes Pasivos y Transductores

== Redes Pasivas RLC de Filtrado y Desacople
Los componentes pasivos garantizan la integridad de las señales analógicas y la inmunidad frente a transitorios de conmutación generados por los motores trifásicos de la sala de ordeño:

- *Resistores de Película Metálica Gruesa (Thick Film SMD 0805):* Para las etapas de acondicionamiento de temperatura se seleccionaron resistencias con tolerancia del $plus.minus 1%$ y coeficiente térmico de $plus.minus 100~"ppm"/°"C"$. En un divisor de tensión o puente de Wheatstone, la deriva por temperatura ambiente debe ser mínima para no introducir errores en la lectura de la leche en el tanque ($Delta T < 0.2~°"C"$). Potencia nominal de disipación: $1/8~"W" (125~"mW")$.

- *Condensadores Cerámicos Multicapa MLCC 0805 ($100~"nF"$ X7R):* Montados físicamente adyacentes a cada pin de alimentación de los circuitos integrados (ESP32 y LM358). Su función es filtrar ruidos de alta frecuencia procedentes de las conmutaciones lógicas y proveer corriente instantánea. El dieléctrico cerámico Clase II X7R asegura una variación capacitiva inferior al $plus.minus 15%$ dentro del rango térmico de $-55~°"C"$ a $+125~°"C"$. Tensión nominal de trabajo: $50~"V"$.

- *Condensador Electrolítico de Aluminio ($220~mu"F" / 35~"V"$ Low ESR):* Ubicado en la entrada general de alimentación para suavizar el rizado de baja frecuencia procedente de las fuentes conmutadas veredales. Posee una vida útil garantizada de $2.000~"horas"$ a $105~°"C"$, lo que otorga una elevada confiabilidad a temperatura ambiente de páramo ($10~°"C"$).

- *Inductor de Potencia Blindado ($10~mu"H", 3~"A"$):* Bobina constituida por alambre de cobre esmaltado devanado sobre un núcleo toroidal de ferrita magnéticamente cerrado. Es el componente pasivo donde se acumula y transfiere energía magnética durante el ciclo de conmutación del regulador MP1584, con una resistencia en continua (DCR) menor a $45~"m"Omega$ para minimizar pérdidas por efecto Joule.



// =========================================================================
// PÁGINA 7: TRANSDUCTORES ENERGÉTICOS EN EL CONTEXTO GANADERO
// =========================================================================
== Transductores de Energía en el Contexto Ganadero
La tarjeta SML-400 incorpora transductores que operan en los tres dominios energéticos contemplados en la formación técnica:

=== Transductores Optoelectrónicos
El *optoacoplador 4N35* alberga en su interior un diodo emisor infrarrojo de Arseniuro de Galio (GaAs) acoplado ópticamente a través de un canal dieléctrico transparente hacia un fototransistor bipolar de silicio NPN. Este componente transforma una señal eléctrica lógica en un haz de fotones infrarrojos que saturan la base óptica del fototransistor, logrando una resistencia de aislamiento superior a $10^(11)~Omega$ y una rigidez dieléctrica de $5.000~"V"_(r m s)$. De este modo, si ocurre un cortocircuito en el contactor de $220~"V"$ del compresor frigorífico, la descarga se detiene en el optoacoplador sin propagarse hacia el microcontrolador. Asimismo, los *diodos LED SMD 0805* actúan como transductores que transforman electrones en luz visible (verde para enfriamiento activo, rojo para alarma de sobrecalentamiento) mediante recombinación radiativa en su juntura semiconductora a una corriente de polarización de $10~"mA"$.

=== Transductores Electromagnéticos
El *relé electromecánico de bobina de $12~"V"$ DC* constituye un transductor electromagnético por excelencia. Cuando el transistor MOSFET conduce, circula corriente a través de su devanado de cobre, generando un campo magnético $B$ que atrae una armadura móvil de hierro dulce, conmutando mecánicamente sus contactos de potencia ($10~"A" / 250~"V"_"AC"$). Las electroválvulas solenoides de riego operan bajo el mismo principio para abrir y cerrar el caudal hidráulico hacia los pastos de Carlosama.

#figure(
  caption: [Parámetros electromagnéticos y mecánicos de la bobina del relé de $12~"V"$ DC.],
  table(
    columns: (2fr, 1.8fr, 2.2fr),
    stroke: none,
    table.hline(stroke: 1.0pt),
    [*Parámetro de la Bobina*], [*Valor Nominal*], [*Implicación en el Diseño*],
    table.hline(stroke: 0.5pt),
    [Resistencia óhmica del devanado ($R_"bob"$)], [$400~Omega plus.minus 10%$], [Corriente de accionamiento: $I = 12~"V" / 400~Omega = 30~"mA"$.],
    [Potencia nominal de activación], [$360~"mW"$], [Disipación mínima en la PCB compatible con el MOSFET.],
    [Fuerza contraelectromotriz ($V_"fem"$)], [Hasta $-150~"V"$ en corte], [Requiere diodo 1N4007 en antiparalelo obligatorio.],
    [Aislamiento dieléctrico bobina-contacto], [$1.500~"V"_"AC"$], [Protección contra transitorios de línea trifásica.],
    table.hline(stroke: 1.0pt)
  )
)

=== Transductores Electroacústicos
El *zumbador piezoeléctrico (buzzer)* se encarga de la señalización auditiva de alarma local en la finca ante cortes de luz o tanques que superen los $4.5~°"C"$. Basa su funcionamiento en el efecto piezoeléctrico inverso: al aplicar una señal cuadrada de $2.4~"kHz"$ generada por el ESP32 sobre un disco cerámico de titanato zirconato de plomo (PZT), la estructura cristalina se expande y contrae rítmicamente, produciendo ondas de presión sonora audibles de $85~"dB"$ a $10~"cm"$.



// =========================================================================
// PÁGINA 8: CRITERIOS DE ENSAMBLE Y NORMATIVA IPC
// =========================================================================
= Criterios de Ensamble y Normativa Técnica IPC en la Industria

== Aplicación de Normas IPC en la Tarjeta SML-400
El ensamble de tarjetas electrónicas para uso productivo en el campo debe ajustarse rigurosamente a las normas de la *Association Connecting Electronics Industries* (IPC) para asegurar que el equipo no falle en campo prematuramente:

#figure(
  caption: [Normas internacionales de ensamble IPC aplicadas a la tarjeta SML-400.],
  table(
    columns: (1.3fr, 1.8fr, 2.9fr),
    stroke: none,
    table.hline(stroke: 1.0pt),
    [*Norma Técnica*], [*Ámbito de Aplicación*], [*Criterio de Aceptabilidad Industrial*],
    table.hline(stroke: 0.5pt),
    [*IPC-A-610G*],
    [Aceptabilidad de ensambles electrónicos soldados],
    [Aplica *Clase 2: Productos electrónicos de servicio dedicado* (exige operación ininterrumpida y vida extendida). Filete de soldadura cóncavo con humectación mayor al 75% en terminales SMD; prohibición absoluta de puentes de soldadura y perlas de estaño sueltas.],
    [*IPC J-STD-001G*],
    [Requisitos para ensambles eléctricos soldados],
    [Uso de soldadura libre de plomo aleación SAC305 ($96.5%~"Sn", 3.0%~"Ag", 0.5%~"Cu"$) con fundente químico tipo *No-Clean* (clasificación ROL0), previniendo la formación de residuos iónicos higroscópicos que degraden las pistas de cobre.],
    [*IPC-7711/7721*],
    [Retrabajo, modificación y reparación de ensambles],
    [Protocolos normalizados para extracción y sustitución de CIs SMD mediante toberas de aire caliente calibradas a $350~°"C"$ máx., evitando el sobrecalentamiento y delaminación del sustrato FR-4.],
    [*IPC-CC-830C*],
    [Calificación y desempeño de recubrimientos conformados],
    [Aplicación de barniz de tropicalización acrílico o de silicona para sellar la superficie de la PCB ensamblada contra la humedad ambiental y gases de amoníaco.],
    table.hline(stroke: 1.0pt)
  )
)

== Buenas Prácticas de Manufactura en el Contexto Ganadero de Nariño
Las salas de ordeño y los cuartos de tanques de leche en Carlosama presentan desafíos ambientales específicos que imponen protocolos de taller y ensamble estrictos:

+ *Protección contra Descargas Electrostáticas (ESD - ANSI/ESD S20.20):* El personal técnico de ensamble debe operar en bancos de trabajo disipativos con pulseras y taloneras conectadas a tierra equipotencial. Componentes de alta densidad como el microcontrolador ESP32 y las compuertas del MOSFET IRF540N poseen un dieléctrico de óxido de silicio con tensiones de ruptura inferiores a $100~"V"$, susceptibles de perforación microscópica ante cargas electrostáticas humanas no disipadas.

+ *Control del Perfil Térmico de Soldadura:* En los hornos de reflujo para montaje SMD, la rampa de elevación térmica debe regularse entre $1~°"C"/s$ y $3~°"C"/s$, manteniendo una zona de precalentamiento ($150~°"C" - 190~°"C"$) durante 90 segundos para evaporar homogéneamente los solventes del flux. El pico de soldadura líquida no debe sobrepasar $245~°"C"$ durante más de 30 segundos para impedir el agrietamiento por choque térmico en los condensadores cerámicos multicapa (MLCC).

+ *Tropicalización y Recubrimiento Protector (*Conformal Coating*):* En Carlosama, la humedad relativa supera habitualmente el 85 %, formándose rocío por condensación durante la madrugada. Además, las labores de limpieza e higienización de los tanques con agentes clorados y desinfectantes generan vapores corrosivos. La aplicación de una capa uniforme de recubrimiento conformado (norma IPC-CC-830) aísla eléctricamente las soldaduras expuestas, evitando la formación de cortocircuitos por dendritas galvánicas de estaño.

+ *Encerramiento y Sellado IP65:* La tarjeta ensamblada se confina en un gabinete de policarbonato industrial con grado de protección IP65, integrando prensacables con empaques de neopreno para las sondas de temperatura y líneas de alimentación, impidiendo la penetración de agua a presión y polvo.



// =========================================================================
// PÁGINA 9: CONCLUSIONES TÉCNICAS
// =========================================================================
= Conclusiones Técnicas

#v(8pt)

+ *Relevancia del desarrollo de hardware en el sector pecuario regional:* El análisis del sistema de telemetría y control SML-400 evidencia que la tecnificación de la cadena productiva lechera en Cuaspud-Carlosama (Nariño) demanda el diseño y ensamble de tarjetas electrónicas personalizadas. La capacidad de controlar en tiempo real el enfriamiento a $4~°"C"$ y la agitación mecánica previene la descomposición de la leche cruda, asegurando el cumplimiento de la normativa higiénico-sanitaria y blindando los ingresos económicos de las familias ganaderas campesinas.

#v(6pt)

+ *Utilidad metodológica de la clasificación taxonómica cuádruple:* La categorización de los componentes según su estructura (discretos e integrados), material (semiconductores y no conductores), funcionamiento (activos y pasivos) y transducción energética no constituye un simple ejercicio teórico; es la base para la selección armónica de la lista de materiales (BOM). Permitió separar físicamente las etapas de potencia inductiva de las líneas lógicas de alta impedancia, garantizando inmunidad electromagnética.

#v(6pt)

+ *Convergencia entre teoría física de circuitos y taxonomía formativa:* Se evidenció con claridad la distinción entre la clasificación didáctica del SENA (donde diodos rectificadores, diodos Zener y transistores se catalogan como activos por su facultad de regular o conmutar el flujo de corriente) y el análisis estricto de redes eléctricas, donde dichos dispositivos operan como elementos pasivos no lineales que disipan energía térmica y requieren un cálculo minucioso de su resistencia térmica unión-ambiente ($R_(theta J A)$).

#v(6pt)

+ *Indispensabilidad de los estándares IPC en ambientes agropecuarios:* La aplicación de normas internacionales de manufactura (IPC-A-610G Clase 2, perfiles de soldadura SAC305 e IPC-CC-830 de recubrimiento conformado) resulta imprescindible para que un producto electrónico soporte los rigores de condensación por frío, polvo y vibración continua característicos de los cuartos de ordeño en el páramo andino nariñense.

#v(6pt)

+ *Viabilidad del ensamble electrónico local en Nariño:* La exploración del sector eléctrico-electrónico confirma que, si bien la producción seriada de circuitos impresos se delega a maquiladoras industriales, el diseño circuital, la integración de sensores de inmersión y el mantenimiento correctivo constituyen nichos profesionales viables para los tecnólogos egresados del SENA en la región surcolombiana.



// =========================================================================
// PÁGINA 10: REFERENCIAS BIBLIOGRÁFICAS (NORMAS APA 7)
// =========================================================================
= Referencias Bibliográficas (Normas APA 7.ª Edición)

#v(10pt)

#set par(first-line-indent: 0pt, hanging-indent: 2em, leading: 0.72em)

Boylestad, R. L., & Nashelsky, L. (2018). _Electrónica: Teoría de circuitos y dispositivos electrónicos_ (11.ª ed.). Pearson Educación.

#v(8pt)
Colcircuitos S.A.S. (2025). _Manual de diseño para manufacturabilidad (DFM) y buenas prácticas en ensamble de circuitos impresos_. Medellín, Colombia: Departamento de Ingeniería y Desarrollo.

#v(8pt)
Espressif Systems. (2024). _ESP32 Series Datasheet: 2.4 GHz Wi-Fi and Bluetooth combo chip_ (v4.2). Espressif Documentation Library.

#v(8pt)
Halliday, D., Resnick, R., & Walker, J. (2014). _Fundamentals of Physics_ (10th ed.). John Wiley & Sons.

#v(8pt)
IPC - Association Connecting Electronics Industries. (2020). _IPC-A-610G: Aceptabilidad de Ensambles Electrónicos_. Bannockburn, IL: IPC Standard Organization.

#v(8pt)
IPC - Association Connecting Electronics Industries. (2020). _IPC J-STD-001G: Requisitos para ensambles eléctricos y electrónicos soldados_. Bannockburn, IL: IPC Standard Organization.

#v(8pt)
IPC - Association Connecting Electronics Industries. (2021). _IPC-CC-830C: Calificación y desempeño de compuestos de recubrimiento conformado eléctrico_. Bannockburn, IL: IPC Standard Organization.

#v(8pt)
Malvino, A. P., & Bates, D. J. (2016). _Principios de electrónica_ (8.ª ed.). McGraw-Hill Interamericana.

#v(8pt)
Monolithic Power Systems. (2023). _MP1584: 3A, 1.5MHz, 28V Step-Down Converter Datasheet_ (Rev. 1.0). MPS Semiconductor Technical Documentation.

#v(8pt)
Servicio Nacional de Aprendizaje - SENA. (2026). _Guía de aprendizaje 2: Ensamble de tarjetas electrónicas según normativa y documentación técnica_ (Código de competencia 291901060). Bogotá, Colombia: Dirección de Formación Profesional.

#v(8pt)
Texas Instruments. (2023). _LM358, LM258, LM158 Dual Operational Amplifiers Technical Datasheet_ (Rev. W). Dallas, TX: Texas Instruments Incorporated.
