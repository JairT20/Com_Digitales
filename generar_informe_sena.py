import os
import sys
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """Canvas de dos pasadas: calcula total de páginas, encabezados y pies de página APA 7 en negro."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        # Portada (Página 1): según APA 7 formal no lleva encabezado decorativo
        if self._pageNumber == 1:
            return

        self.saveState()
        self.setFont("Times-Roman", 9)
        self.setFillColor(colors.black)

        # Encabezado superior formal
        self.drawString(54, 750, "SERVICIO NACIONAL DE APRENDIZAJE (SENA)")
        self.drawRightString(558, 750, "GA2-291901060-AA1-EV03")
        
        self.setStrokeColor(colors.black)
        self.setLineWidth(0.6)
        self.line(54, 744, 558, 744)

        # Pie de página inferior
        self.line(54, 45, 558, 45)
        self.drawString(54, 33, "Sector Productivo Lácteo - Carlosama (Nariño)")
        page_str = f"Página {self._pageNumber} de {page_count}"
        self.drawRightString(558, 33, page_str)
        self.restoreState()


def build_pdf(filename):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=58,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Única familia tipográfica para todo el documento: Times New Roman (APA 7)
    font_name = "Times-Roman"
    font_bold = "Times-Bold"
    font_italic = "Times-Italic"
    font_bold_italic = "Times-BoldItalic"

    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName=font_bold,
        fontSize=17,
        leading=22,
        textColor=colors.black,
        alignment=1, # Centrado
        spaceAfter=15
    )

    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName=font_name,
        fontSize=11,
        leading=15,
        textColor=colors.black,
        alignment=1,
        spaceAfter=25
    )

    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Heading1'],
        fontName=font_bold,
        fontSize=12.5,
        leading=16,
        textColor=colors.black,
        spaceBefore=6,
        spaceAfter=4,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Heading2'],
        fontName=font_bold,
        fontSize=10.5,
        leading=14,
        textColor=colors.black,
        spaceBefore=5,
        spaceAfter=3,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName=font_name,
        fontSize=9.2,
        leading=13.0,
        textColor=colors.black,
        alignment=4, # Justificado
        spaceAfter=5
    )

    body_bold = ParagraphStyle(
        'BodyBold',
        parent=body_style,
        fontName=font_bold
    )

    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=body_style,
        leftIndent=14,
        firstLineIndent=-10,
        spaceAfter=3
    )

    meta_label = ParagraphStyle(
        'MetaLabel',
        parent=styles['Normal'],
        fontName=font_bold,
        fontSize=9.5,
        leading=13.5,
        textColor=colors.black,
        alignment=1
    )

    meta_val = ParagraphStyle(
        'MetaVal',
        parent=styles['Normal'],
        fontName=font_name,
        fontSize=9.5,
        leading=13.5,
        textColor=colors.black,
        alignment=1
    )

    table_cell = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName=font_name,
        fontSize=7.8,
        leading=10.2,
        textColor=colors.black
    )

    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=table_cell,
        fontName=font_bold
    )

    table_cell_header = ParagraphStyle(
        'TableHeader',
        parent=table_cell,
        fontName=font_bold,
        textColor=colors.black,
        alignment=1
    )

    callout_text = ParagraphStyle(
        'CalloutText',
        parent=styles['Normal'],
        fontName=font_italic,
        fontSize=8.5,
        leading=11.8,
        textColor=colors.black
    )

    story = []

    # =========================================================================
    # PÁGINA 1: PORTADA OFICIAL (NORMAS APA 7 / SENA, TODO EN NEGRO)
    # =========================================================================
    story.append(Spacer(1, 45))
    story.append(Paragraph("SERVICIO NACIONAL DE APRENDIZAJE (SENA)", ParagraphStyle(
        'SenaHeader', fontName=font_bold, fontSize=14, leading=18, alignment=1, textColor=colors.black
    )))
    story.append(Spacer(1, 8))
    story.append(Paragraph("SISTEMA NACIONAL DE FORMACIÓN PARA EL TRABAJO", ParagraphStyle(
        'SenaSub', fontName=font_name, fontSize=10, leading=14, alignment=1, textColor=colors.black
    )))

    story.append(Spacer(1, 35))
    story.append(HRFlowable(width="85%", thickness=1.5, color=colors.black, spaceAfter=22, spaceBefore=8))

    title_text = (
        "INFORME TÉCNICO: CLASIFICACIÓN Y CARACTERÍSTICAS DE COMPONENTES "
        "PARA TARJETAS ELECTRÓNICAS EN EL SECTOR PRODUCTIVO LÁCTEO DE LA REGIÓN"
    )
    story.append(Paragraph(title_text, title_style))
    story.append(Paragraph(
        "Evidencia: GA2-291901060-AA1-EV03<br/>"
        "Aplicación tecnológica: Sistema de Monitoreo de Cadena de Frío Láctea y Pasturas en Carlosama (Nariño)",
        subtitle_style
    ))

    story.append(HRFlowable(width="85%", thickness=1, color=colors.black, spaceAfter=35, spaceBefore=8))

    meta_table_data = [
        [Paragraph("Programa de Formación:", meta_label), Paragraph("Tecnólogo en Desarrollo de Productos Electrónicos", meta_val)],
        [Paragraph("Código de Ficha:", meta_label), Paragraph("3466155", meta_val)],
        [Paragraph("Competencia Técnica:", meta_label), Paragraph("Ensamblar tarjetas electrónicas según normativa y documentación técnica (291901060)", meta_val)],
        [Paragraph("Aprendiz:", meta_label), Paragraph("Hernan Jair Telpiz Cuaran", meta_val)],
        [Paragraph("Ubicación y Fecha:", meta_label), Paragraph("Carlosama (Nariño), Colombia - Septiembre de 2026", meta_val)],
    ]
    meta_table = Table(meta_table_data, colWidths=[175, 290])
    meta_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('LINEBELOW', (0,0), (-1,-1), 0.5, colors.black),
    ]))
    story.append(meta_table)
    story.append(PageBreak())

    # =========================================================================
    # PÁGINA 2: ÍNDICE DE CONTENIDOS CON HIPERVÍNCULOS Y RESUMEN
    # =========================================================================
    story.append(Paragraph("Índice de Contenido", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.black, spaceAfter=8, spaceBefore=2))

    index_data = [
        [Paragraph('<a href="#sec1" color="black"><b>1. Introducción y Objetivos de la Evidencia</b></a>', body_style), Paragraph('<a href="#sec1" color="black"><b>Pág. 3</b></a>', body_bold)],
        [Paragraph('&nbsp;&nbsp;&nbsp;&nbsp;<a href="#sec1_1" color="black">1.1. Introducción al aseguramiento técnico en ensamble de tarjetas</a>', body_style), Paragraph('<a href="#sec1_1" color="black">3</a>', body_style)],
        [Paragraph('&nbsp;&nbsp;&nbsp;&nbsp;<a href="#sec1_2" color="black">1.2. Objetivos generales y específicos</a>', body_style), Paragraph('<a href="#sec1_2" color="black">3</a>', body_style)],
        [Paragraph('<a href="#sec2" color="black"><b>2. Contextualización del Sector Productivo Lácteo en Carlosama (Nariño)</b></a>', body_style), Paragraph('<a href="#sec2" color="black"><b>Pág. 4</b></a>', body_bold)],
        [Paragraph('&nbsp;&nbsp;&nbsp;&nbsp;<a href="#sec2_1" color="black">2.1. Dinámica pecuaria y cadena de frío en el municipio de Cuaspud-Carlosama</a>', body_style), Paragraph('<a href="#sec2_1" color="black">4</a>', body_style)],
        [Paragraph('&nbsp;&nbsp;&nbsp;&nbsp;<a href="#sec2_2" color="black">2.2. Exploración de iniciativas del sector eléctrico-electrónico</a>', body_style), Paragraph('<a href="#sec2_2" color="black">4</a>', body_style)],
        [Paragraph('<a href="#sec3" color="black"><b>3. Producto Electrónico Regional y Arquitectura de la Tarjeta PCB</b></a>', body_style), Paragraph('<a href="#sec3" color="black"><b>Pág. 5</b></a>', body_bold)],
        [Paragraph('&nbsp;&nbsp;&nbsp;&nbsp;<a href="#sec3_1" color="black">3.1. Sistema de Telemetría para Tanques de Enfriamiento y Pastizales (SML-400)</a>', body_style), Paragraph('<a href="#sec3_1" color="black">5</a>', body_style)],
        [Paragraph('&nbsp;&nbsp;&nbsp;&nbsp;<a href="#sec3_2" color="black">3.2. Bloques circuitales funcionales de la tarjeta electrónica</a>', body_style), Paragraph('<a href="#sec3_2" color="black">5</a>', body_style)],
        [Paragraph('<a href="#sec4" color="black"><b>4. Clasificación Taxonómica de Componentes Electrónicos</b></a>', body_style), Paragraph('<a href="#sec4" color="black"><b>Pág. 6</b></a>', body_bold)],
        [Paragraph('&nbsp;&nbsp;&nbsp;&nbsp;<a href="#sec4_1" color="black">4.1. Matriz de clasificación cuádruple (Estructura, Material, Función, Energía)</a>', body_style), Paragraph('<a href="#sec4_1" color="black">6</a>', body_style)],
        [Paragraph('<a href="#sec5" color="black"><b>5. Análisis Técnico de Componentes Activos e Integrados</b></a>', body_style), Paragraph('<a href="#sec5" color="black"><b>Pág. 7</b></a>', body_bold)],
        [Paragraph('&nbsp;&nbsp;&nbsp;&nbsp;<a href="#sec5_1" color="black">5.1. Microcontrolador, acondicionador de instrumentación y regulador conmutado</a>', body_style), Paragraph('<a href="#sec5_1" color="black">7</a>', body_style)],
        [Paragraph('&nbsp;&nbsp;&nbsp;&nbsp;<a href="#sec5_2" color="black">5.2. Transistores de conmutación de carga y diodos de referencia Zener</a>', body_style), Paragraph('<a href="#sec5_2" color="black">7</a>', body_style)],
        [Paragraph('<a href="#sec6" color="black"><b>6. Análisis Técnico de Componentes Pasivos y Transductores</b></a>', body_style), Paragraph('<a href="#sec6" color="black"><b>Pág. 8</b></a>', body_bold)],
        [Paragraph('&nbsp;&nbsp;&nbsp;&nbsp;<a href="#sec6_1" color="black">6.1. Redes de filtrado RLC, desacople y supresión de transitorios</a>', body_style), Paragraph('<a href="#sec6_1" color="black">8</a>', body_style)],
        [Paragraph('&nbsp;&nbsp;&nbsp;&nbsp;<a href="#sec6_2" color="black">6.2. Componentes optoelectrónicos, electromagnéticos y electroacústicos</a>', body_style), Paragraph('<a href="#sec6_2" color="black">8</a>', body_style)],
        [Paragraph('<a href="#sec7" color="black"><b>7. Criterios de Ensamble y Normativa Técnica IPC</b></a>', body_style), Paragraph('<a href="#sec7" color="black"><b>Pág. 9</b></a>', body_bold)],
        [Paragraph('&nbsp;&nbsp;&nbsp;&nbsp;<a href="#sec7_1" color="black">7.1. Estándares IPC-A-610G Clase 2 e IPC J-STD-001G en manufactura</a>', body_style), Paragraph('<a href="#sec7_1" color="black">9</a>', body_style)],
        [Paragraph('&nbsp;&nbsp;&nbsp;&nbsp;<a href="#sec7_2" color="black">7.2. Tropicalización, control ESD y confiabilidad en entorno ganadero</a>', body_style), Paragraph('<a href="#sec7_2" color="black">9</a>', body_style)],
        [Paragraph('<a href="#sec8" color="black"><b>8. Conclusiones Técnicas y Referencias Bibliográficas (Normas APA 7)</b></a>', body_style), Paragraph('<a href="#sec8" color="black"><b>Pág. 10</b></a>', body_bold)],
    ]
    t_index = Table(index_data, colWidths=[430, 74])
    t_index.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('LINEBELOW', (0,0), (-1,-1), 0.3, colors.black),
    ]))
    story.append(t_index)

    story.append(Spacer(1, 14))
    story.append(Paragraph("Resumen", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.8, color=colors.black, spaceAfter=8, spaceBefore=2))

    summary_text = (
        "El presente informe técnico expone el relevamiento y análisis taxonómico de los componentes electrónicos "
        "montados en una tarjeta de circuito impreso (PCB) diseñada para resolver problemáticas críticas en el sector "
        "productivo lechero del municipio de Cuaspud-Carlosama (Nariño). A partir de la caracterización de las necesidades "
        "de la cuenca lechera altoandina —específicamente el aseguramiento de la cadena de frío en tanques de enfriamiento a "
        "4 °C y la monitorización de humedad para el riego de pasturas de pastoreo—, se analiza la arquitectura de hardware "
        "del Sistema de Monitoreo Lácteo SML-400. Se clasifica de forma sistemática la totalidad de sus componentes bajo cuatro "
        "ejes normativos: estructura física (discretos e integrados), material base de fabricación (semiconductores y no conductores), "
        "principio de funcionamiento (activos y pasivos) y forma de energía procesada (electromagnética, electroacústica y "
        "optoelectrónica). Finalmente, se evalúan las especificaciones técnicas de las hojas de datos y se determinan los criterios "
        "de ensamble e inspección de soldadura bajo la norma IPC-A-610G Clase 2 para asegurar operatividad continua en clima frío y alta humedad."
    )
    story.append(Paragraph(summary_text, body_style))

    story.append(Spacer(1, 6))
    keywords_box = [
        [Paragraph("<b>Palabras clave:</b> Tarjeta electrónica PCB, componentes discretos, circuitos integrados, semiconductores, cadena de frío láctea, telemetría ganadera, Carlosama Nariño, IPC-A-610.", callout_text)]
    ]
    t_kw = Table(keywords_box, colWidths=[504])
    t_kw.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 0.8, colors.black),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(t_kw)
    story.append(PageBreak())

    # =========================================================================
    # PÁGINA 3: 1. INTRODUCCIÓN Y OBJETIVOS
    # =========================================================================
    story.append(Paragraph('<a name="sec1"/>1. Introducción y Objetivos de la Evidencia', h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.black, spaceAfter=8, spaceBefore=2))

    story.append(Paragraph('<a name="sec1_1"/>1.1. Introducción al Aseguramiento Técnico en Ensamble de Tarjetas', h2_style))
    p_intro_1 = (
        "El desarrollo y ensamble de tarjetas de circuito impreso (PCB) representa un componente estratégico en la modernización "
        "de las economías rurales en Colombia. En entornos productivos agropecuarios, las tarjetas electrónicas están sometidas a "
        "condiciones ambientales severas caracterizadas por amplias oscilaciones térmicas, condensación por humedad relativa elevada "
        "y fluctuaciones en las redes eléctricas veredales. Por lo tanto, la selección y verificación exhaustiva de los componentes "
        "electrónicos no constituye únicamente un paso en la lista de materiales (BOM), sino el fundamento que garantiza que el "
        "dispositivo opere con altos índices de fiabilidad sin interrupciones que puedan generar pérdidas económicas irreparables."
    )
    story.append(Paragraph(p_intro_1, body_style))

    p_intro_2 = (
        "Para garantizar un ensamble conforme a estándares industriales, el profesional en electrónica debe dominar las clasificaciones "
        "estructurales, funcionales y de materiales de cada componente. Esto involucra discriminar entre componentes discretos y "
        "circuitos integrados, entender la física de juntura en los semiconductores frente a los elementos pasivos lineales, y aplicar "
        "criterios rigurosos de transducción energética en actuadores y sensores. El presente informe aborda estas taxonomías a partir "
        "de una aplicación tangible en el municipio de Carlosama (Nariño), articulando los conocimientos teóricos con los requerimientos "
        "de manufactura y normatividad técnica vigente."
    )
    story.append(Paragraph(p_intro_2, body_style))

    story.append(Spacer(1, 6))
    story.append(Paragraph('<a name="sec1_2"/>1.2. Objetivos Generales y Específicos', h2_style))
    story.append(Paragraph("<b>Objetivo General:</b>", body_bold))
    p_obj_gen = (
        "Elaborar un informe técnico detallado que clasifique y describa las características funcionales, eléctricas y físicas de los "
        "componentes electrónicos montados en una tarjeta PCB aplicada al sector productivo lácteo del municipio de Cuaspud-Carlosama "
        "(Nariño), fundamentando su selección en hojas de datos comerciales y normatividad internacional de ensamble IPC."
    )
    story.append(Paragraph(p_obj_gen, body_style))

    story.append(Paragraph("<b>Objetivos Específicos:</b>", body_bold))
    obj_bullets = [
        "<b>Caracterizar el sector ganadero lácteo</b> de Carlosama (Nariño), identificando los cuellos de botella térmicos y de monitoreo donde la electrónica embebida aporta valor directo a la calidad del producto alimentario.",
        "<b>Describir la arquitectura de hardware</b> de una tarjeta electrónica de telemetría y control para tanques de leche y riego de pastos, delimitando sus bloques de alimentación, cómputo, acondicionamiento y potencia.",
        "<b>Clasificar rigurosamente</b> los componentes de la tarjeta según los cuatro criterios rectores del SENA: estructura (discretos e integrados), material base (semiconductores y no conductores), funcionamiento (activos y pasivos) y tipo de energía.",
        "<b>Analizar las especificaciones críticas</b> de hojas de datos (encapsulados SMD/THT, tolerancias, coeficientes de temperatura, disipación de potencia y márgenes de sobretensión) de componentes clave.",
        "<b>Establecer pautas de manufactura y control de calidad</b> basadas en la norma IPC-A-610G e IPC J-STD-001G para prevenir fallas por fatiga térmica, vibración y corrosión ambiental en campo."
    ]
    for b in obj_bullets:
        story.append(Paragraph(f"• {b}", bullet_style))

    story.append(PageBreak())

    # =========================================================================
    # PÁGINA 4: 2. CONTEXTUALIZACIÓN DEL SECTOR PRODUCTIVO LÁCTEO EN CARLOSAMA
    # =========================================================================
    story.append(Paragraph('<a name="sec2"/>2. Contextualización del Sector Productivo Lácteo en Carlosama (Nariño)', h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.black, spaceAfter=8, spaceBefore=2))

    story.append(Paragraph('<a name="sec2_1"/>2.1. Dinámica Pecuaria y Cadena de Frío en Cuaspud-Carlosama', h2_style))
    p_carlosama_1 = (
        "El municipio de Cuaspud (cuya cabecera municipal es Carlosama) se ubica en el altiplano de Túquerres e Ipiales, en el "
        "departamento de Nariño, a una altitud aproximada de 3.050 m.s.n.m. y con una temperatura media anual de entre 8 °C y 12 °C. "
        "Esta zona es reconocida como uno de los epicentros de la cuenca lechera más tecnificada y productiva del suroccidente colombiano. "
        "La economía campesina y comunitaria gira predominantemente en torno al ganado bovino especializado (razas Holstein y Normando), "
        "con una producción diaria significativa que abastece a plantas procesadoras regionales y a cooperativas de acopio lechero."
    )
    story.append(Paragraph(p_carlosama_1, body_style))

    p_carlosama_2 = (
        "A pesar del potencial lechero, los productores de las veredas de Carlosama (como Carchi, Macas, San Francisco y La Cruz) "
        "enfrentan dos retos críticos que impactan directamente la calidad higiénica y el precio de venta de la leche cruda: "
        "<b>1) La vulnerabilidad en la cadena de frío:</b> la leche recién ordeñada debe enfriarse por debajo de 4 °C en menos de dos "
        "horas para detener la proliferación bacteriana; fallas eléctricas en la red rural o paradas no detectadas del compresor del "
        "tanque provocan la acidificación del producto y el rechazo en planta. <b>2) El estrés hídrico de pasturas:</b> en temporadas "
        "secas o de heladas nocturnas, la biomasa de los pastos (Kikuyo y Ryegrass) se reduce drásticamente si no se dosifica el riego "
        "adecuadamente. Ambas problemáticas justifican plenamente la implementación de un nodo electrónico de telemetría y control automático."
    )
    story.append(Paragraph(p_carlosama_2, body_style))

    story.append(Paragraph('<a name="sec2_2"/>2.2. Exploración de Iniciativas del Sector Eléctrico-Electrónico', h2_style))
    p_carlosama_3 = (
        "En la exploración del ecosistema tecnológico que suministra insumos y servicios de ensamble para este sector productivo, "
        "se identificaron actores clave en la industria nacional y regional:"
    )
    story.append(Paragraph(p_carlosama_3, body_style))

    companies_data = [
        [Paragraph("Empresa / Actor Técnico", table_cell_header), Paragraph("Ubicación / Alcance", table_cell_header), Paragraph("Líneas de Solución Electrónica", table_cell_header), Paragraph("Capacidad y Tecnología de Ensamble", table_cell_header)],
        [
            Paragraph("<b>Colcircuitos S.A.S.</b>", table_cell_bold),
            Paragraph("Medellín / Cobertura Nacional", table_cell),
            Paragraph("Manufactura por contrato (EMS), tarjetas de telemetría IoT, controladores de cadena de frío y pesaje ganadero.", table_cell),
            Paragraph("Líneas SMT automatizadas de alta velocidad, colocación de componentes 0402, QFN, BGA e inspección óptica AOI.", table_cell)
        ],
        [
            Paragraph("<b>Sistemas Electrónicos del Sur</b> (Integradores Locales Nariño)", table_cell_bold),
            Paragraph("Pasto - Ipiales - Carlosama", table_cell),
            Paragraph("Tableros de control automático para tanques de leche, arrancadores suaves, sistemas solares y telemetría rural.", table_cell),
            Paragraph("Diseño e integración de PCBs a medida, ensamble mixto SMD y THT de potencia con protección tropicalizada.", table_cell)
        ],
        [
            Paragraph("<b>Celsa S.A.S.</b>", table_cell_bold),
            Paragraph("Nivel Nacional", table_cell),
            Paragraph("Equipos de medición eléctrica, protección contra sobretensiones y conmutadores de transferencia de energía.", table_cell),
            Paragraph("Ensamble industrial de tarjetas de potencia y medición metrológica certificada bajo normas IEC e IPC.", table_cell)
        ],
    ]
    t_comp = Table(companies_data, colWidths=[110, 100, 154, 140])
    t_comp.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LINEBELOW', (0,0), (-1,0), 1.2, colors.black),
    ]))
    story.append(t_comp)

    story.append(PageBreak())

    # =========================================================================
    # PÁGINA 5: 3. PRODUCTOS ELECTRÓNICOS Y TARJETAS PCB
    # =========================================================================
    story.append(Paragraph('<a name="sec3"/>3. Producto Electrónico Regional y Arquitectura de la Tarjeta PCB', h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.black, spaceAfter=8, spaceBefore=2))

    story.append(Paragraph('<a name="sec3_1"/>3.1. Sistema de Telemetría para Tanques de Enfriamiento y Pastizales (SML-400)', h2_style))
    p_prod_1 = (
        "El producto analizado corresponde a la tarjeta principal del <b>Sistema de Monitoreo Lácteo y Control de Riego SML-400</b>, "
        "un equipo electrónico instalado en fincas y centros de acopio lechero de Carlosama. El equipo cumple tres funciones simultáneas: "
        "<b>a)</b> Registrar continuamente la temperatura de la leche en el tanque mediante sondas de inmersión herméticas de grado alimenticio; "
        "<b>b)</b> Conmutar automáticamente el compresor de refrigeración y el motor agitador para evitar la separación de grasa y la congelación puntual; "
        "<b>c)</b> Transmitir alertas vía GSM/GPRS y radiofrecuencia de largo alcance (LoRa) al teléfono celular del mayordomo o propietario ante cortes "
        "de energía eléctrica o incrementos anómalos de temperatura por encima de 4.5 °C."
    )
    story.append(Paragraph(p_prod_1, body_style))

    story.append(Paragraph('<a name="sec3_2"/>3.2. Bloques Circuitales Funcionales de la Tarjeta Electrónica', h2_style))
    p_prod_2 = (
        "La tarjeta PCB está construida sobre un sustrato de fibra de vidrio FR-4 de doble faz (1.6 mm de grosor y capa de cobre de 1 oz). "
        "Su topología esquemática se subdivide en cinco etapas interconectadas:"
    )
    story.append(Paragraph(p_prod_2, body_style))

    blocks_data = [
        [Paragraph("Bloque Circuital", table_cell_header), Paragraph("Función en la Operación Láctea", table_cell_header), Paragraph("Componentes Electrónicos Clave", table_cell_header)],
        [
            Paragraph("<b>1. Alimentación y Respaldo Ininterrumpido</b>", table_cell_bold),
            Paragraph("Conversión de 12V DC (fuente/red rural) a 3.3V estables, con cargador de batería de respaldo para cortes de luz.", table_cell),
            Paragraph("CI regulador conmutado Step-Down MP1584, CI cargador TP4056, diodos Schottky SS34, inductores de 10 µH, condensadores electrolíticos de filtrado.", table_cell)
        ],
        [
            Paragraph("<b>2. Control y Procesamiento Central</b>", table_cell_bold),
            Paragraph("Ejecución del algoritmo de control térmico PID, muestreo de sensores y sincronización de transmisiones.", table_cell),
            Paragraph("Microcontrolador ESP32-WROOM-32 (arquitectura Xtensa dual-core de 32 bits), cristal de cuarzo de 32.768 kHz, botón pulsador de reset.", table_cell)
        ],
        [
            Paragraph("<b>3. Acondicionamiento de Señal</b>", table_cell_bold),
            Paragraph("Adaptación de nivel y filtrado de ruido para sonda analógica PT100/NTC y sensor de humedad capacitivo de suelo.", table_cell),
            Paragraph("CI amplificador operacional dual LM358 en encapsulado SOIC-8, red resistiva de precisión al 1%, condensadores cerámicos de 100 nF.", table_cell)
        ],
        [
            Paragraph("<b>4. Comunicación y Alerta Inalámbrica</b>", table_cell_bold),
            Paragraph("Conexión celular GSM (módulo SIM800L) para envío de mensajes SMS de alarma y telemetría por protocolo MQTT.", table_cell),
            Paragraph("Transceptor RF/GSM, conector de antena u.FL/SMA, condensador tantalio de 470 µF (para soportar ráfagas de transmisión de 2A).", table_cell)
        ],
        [
            Paragraph("<b>5. Conmutación de Potencia y Aislamiento</b>", table_cell_bold),
            Paragraph("Activación de contactores de potencia para el compresor de refrigeración, bomba de vacío y electroválvula de riego.", table_cell),
            Paragraph("Optoacoplador 4N35, transistor MOSFET IRF540N, diodo de rueda libre 1N4007, diodo Zener 12V BZX55C12, relé electromecánico de 12V.", table_cell)
        ],
    ]
    t_blocks = Table(blocks_data, colWidths=[120, 164, 220])
    t_blocks.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LINEBELOW', (0,0), (-1,0), 1.2, colors.black),
    ]))
    story.append(t_blocks)

    story.append(Spacer(1, 8))
    callout_arch = [
        [Paragraph("<b>Requerimiento Crítico de Diseño:</b> El aislamiento galvánico de la etapa de potencia mediante optoacopladores es obligatorio en instalaciones lecheras de Carlosama, ya que el arranque cíclico de los compresores frigoríficos induce picos inductivos que pueden dañar o bloquear el microcontrolador si comparten tierra directa.", callout_text)]
    ]
    t_ca = Table(callout_arch, colWidths=[504])
    t_ca.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 0.8, colors.black),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_ca)

    story.append(PageBreak())

    # =========================================================================
    # PÁGINA 6: 4. CLASIFICACIÓN TAXONÓMICA SISTEMÁTICA
    # =========================================================================
    story.append(Paragraph('<a name="sec4"/>4. Clasificación Taxonómica de Componentes Electrónicos', h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.black, spaceAfter=8, spaceBefore=2))

    story.append(Paragraph('<a name="sec4_1"/>4.1. Matriz de Clasificación Cuádruple', h2_style))
    p_clasif_intro = (
        "Siguiendo los lineamientos de la Guía de Aprendizaje N° 2 del SENA, se clasifica la totalidad de los componentes "
        "electrónicos encontrados en la tarjeta SML-400 de acuerdo con cuatro criterios técnicos independientes: "
        "<b>1) Estructura</b> (discretos e integrados); <b>2) Material de elaboración</b> (semiconductores y no conductores); "
        "<b>3) Funcionamiento</b> (activos y pasivos); y <b>4) Tipo de energía que interactúa</b> (electromagnéticos, electroacústicos y optoelectrónicos)."
    )
    story.append(Paragraph(p_clasif_intro, body_style))

    tax_table_data = [
        [
            Paragraph("Componente", table_cell_header),
            Paragraph("Criterio 1: Estructura", table_cell_header),
            Paragraph("Criterio 2: Material", table_cell_header),
            Paragraph("Criterio 3: Funcionamiento", table_cell_header),
            Paragraph("Criterio 4: Tipo de Energía", table_cell_header)
        ],
        [
            Paragraph("<b>Resistencia de Película Metálica (10 kΩ)</b>", table_cell_bold),
            Paragraph("Discreto", table_cell),
            Paragraph("No conductor / Aleación metálica", table_cell),
            Paragraph("Pasivo (disipa potencia en calor)", table_cell),
            Paragraph("Eléctrica pura", table_cell)
        ],
        [
            Paragraph("<b>Condensador Cerámico SMD (100 nF)</b>", table_cell_bold),
            Paragraph("Discreto", table_cell),
            Paragraph("No conductor / Dieléctrico cerámico", table_cell),
            Paragraph("Pasivo (almacena campo eléctrico)", table_cell),
            Paragraph("Eléctrica (electrostática)", table_cell)
        ],
        [
            Paragraph("<b>Inductor de Potencia Blindado (10 µH)</b>", table_cell_bold),
            Paragraph("Discreto", table_cell),
            Paragraph("No conductor / Núcleo de ferrita y cobre", table_cell),
            Paragraph("Pasivo (almacena campo magnético)", table_cell),
            Paragraph("Electromagnético", table_cell)
        ],
        [
            Paragraph("<b>Diodo Rectificador (1N4007)</b>", table_cell_bold),
            Paragraph("Discreto", table_cell),
            Paragraph("Semiconductor (Silicio PN)", table_cell),
            Paragraph("Activo (clasificación SENA: control de flujo)", table_cell),
            Paragraph("Eléctrica", table_cell)
        ],
        [
            Paragraph("<b>Diodo Zener de Regulación (BZX55C12)</b>", table_cell_bold),
            Paragraph("Discreto", table_cell),
            Paragraph("Semiconductor (Silicio PN dopado)", table_cell),
            Paragraph("Activo (clasificación SENA: fija tensión)", table_cell),
            Paragraph("Eléctrica", table_cell)
        ],
        [
            Paragraph("<b>Diodo LED Indicador SMD 0805</b>", table_cell_bold),
            Paragraph("Discreto", table_cell),
            Paragraph("Semiconductor (InGaN / GaAsP)", table_cell),
            Paragraph("Activo (conmutación luminosa)", table_cell),
            Paragraph("Optoelectrónico (emisión fotones)", table_cell)
        ],
        [
            Paragraph("<b>Transistor MOSFET de Potencia (IRF540N)</b>", table_cell_bold),
            Paragraph("Discreto", table_cell),
            Paragraph("Semiconductor (Canal N silicio)", table_cell),
            Paragraph("Activo (amplificación / conmutación)", table_cell),
            Paragraph("Eléctrica", table_cell)
        ],
        [
            Paragraph("<b>Optoacoplador Galvánico (4N35)</b>", table_cell_bold),
            Paragraph("Integrado (híbrido monolítico)", table_cell),
            Paragraph("Semiconductor (LED IR + Fototransistor)", table_cell),
            Paragraph("Activo (control por acople óptico)", table_cell),
            Paragraph("Optoelectrónico", table_cell)
        ],
        [
            Paragraph("<b>Amplificador Operacional (LM358)</b>", table_cell_bold),
            Paragraph("Integrado", table_cell),
            Paragraph("Semiconductor (Silicio monolítico)", table_cell),
            Paragraph("Activo (ganancia de tensión)", table_cell),
            Paragraph("Eléctrica", table_cell)
        ],
        [
            Paragraph("<b>Microcontrolador SoC (ESP32-WROOM)</b>", table_cell_bold),
            Paragraph("Integrado (VLSI)", table_cell),
            Paragraph("Semiconductor (CMOS silicio)", table_cell),
            Paragraph("Activo (cómputo y modulación RF)", table_cell),
            Paragraph("Eléctrica / Electromagnética", table_cell)
        ],
        [
            Paragraph("<b>Zumbador Piezoeléctrico / Buzzer</b>", table_cell_bold),
            Paragraph("Discreto", table_cell),
            Paragraph("No conductor / Cerámica piezoeléctrica", table_cell),
            Paragraph("Pasivo (transductor electroacústico)", table_cell),
            Paragraph("Electroacústico (ondas sonoras)", table_cell)
        ],
        [
            Paragraph("<b>Relé Electromecánico de 12V</b>", table_cell_bold),
            Paragraph("Discreto (electromecánico)", table_cell),
            Paragraph("No conductor / Bobinado e inducido", table_cell),
            Paragraph("Pasivo (actuación por bobina)", table_cell),
            Paragraph("Electromagnético (fuerza magnética)", table_cell)
        ],
    ]
    t_tax = Table(tax_table_data, colWidths=[124, 80, 105, 105, 90])
    t_tax.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 2.8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.8),
        ('LINEBELOW', (0,0), (-1,0), 1.2, colors.black),
    ]))
    story.append(t_tax)

    story.append(PageBreak())

    # =========================================================================
    # PÁGINA 7: 5. ANÁLISIS DE COMPONENTES ACTIVOS E INTEGRADOS
    # =========================================================================
    story.append(Paragraph('<a name="sec5"/>5. Análisis Técnico de Componentes Activos e Integrados', h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.black, spaceAfter=8, spaceBefore=2))

    story.append(Paragraph('<a name="sec5_1"/>5.1. Circuitos Integrados de Control, Acondicionamiento y Regulación', h2_style))
    p_act_1 = (
        "Los circuitos integrados son los elementos responsables del procesamiento digital, la conversión estática de energía "
        "y el acondicionamiento de precisión. A continuación, se detallan sus parámetros críticos según las hojas de datos oficiales:"
    )
    story.append(Paragraph(p_act_1, body_style))

    ci_table_data = [
        [Paragraph("Dispositivo / Matrícula", table_cell_header), Paragraph("Función en la Tarjeta SML-400", table_cell_header), Paragraph("Encapsulado", table_cell_header), Paragraph("Parámetros Eléctricos y Operativos Críticos", table_cell_header)],
        [
            Paragraph("<b>ESP32-WROOM-32D</b><br/>(Espressif Systems)", table_cell_bold),
            Paragraph("CPU central, algoritmo de temperatura para leche, interfaz de reloj RTC y transmisión LoRa/GSM.", table_cell),
            Paragraph("SMD (38 pads laterales castellated)", table_cell),
            Paragraph("Alimentación: 3.0V a 3.6V DC. Frecuencia de reloj: hasta 240 MHz. Modo Deep Sleep: 5 µA. Tolerancia térmica: -40 °C a +85 °C.", table_cell)
        ],
        [
            Paragraph("<b>LM358DR</b><br/>(Texas Instruments)", table_cell_bold),
            Paragraph("Amplificación de la señal de la sonda de temperatura sumergible y filtrado pasabajas activo.", table_cell),
            Paragraph("SOIC-8 (Montaje superficial)", table_cell),
            Paragraph("Tensión de alimentación simple: 3V a 32V. Ancho de banda (GBW): 1.0 MHz. Corriente de consumo: 0.7 mA. Tensión de offset: 2.0 mV máx.", table_cell)
        ],
        [
            Paragraph("<b>MP1584EN</b><br/>(Monolithic Power)", table_cell_bold),
            Paragraph("Regulador conmutado Step-Down (Buck) para reducir la entrada de 12V de la batería a 3.3V con alta eficiencia.", table_cell),
            Paragraph("SOIC-8 con pad térmico inferior", table_cell),
            Paragraph("Tensión de entrada: 4.5V a 28V. Corriente de salida: hasta 3A continuo. Frecuencia de conmutación: 1.5 MHz. Eficiencia energética: hasta 92%.", table_cell)
        ],
    ]
    t_ci = Table(ci_table_data, colWidths=[120, 140, 94, 150])
    t_ci.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LINEBELOW', (0,0), (-1,0), 1.2, colors.black),
    ]))
    story.append(t_ci)

    story.append(Paragraph('<a name="sec5_2"/>5.2. Semiconductores Discretos de Conmutación y Regulación', h2_style))
    p_act_2 = (
        "Los dispositivos semiconductores discretos asumen las tareas de conmutación de potencia en contactores y protección de líneas:"
    )
    story.append(Paragraph(p_act_2, body_style))

    semi_data = [
        [Paragraph("Componente", table_cell_header), Paragraph("Función en el Circuito", table_cell_header), Paragraph("Tecnología Física", table_cell_header), Paragraph("Límites y Valores Nominales", table_cell_header)],
        [
            Paragraph("<b>MOSFET IRF540N</b>", table_cell_bold),
            Paragraph("Conmutador de lado bajo (Low-Side) para energizar la bobina del relé del compresor.", table_cell),
            Paragraph("Semiconductor unipolar canal N (HEXFET)", table_cell),
            Paragraph("V_DS = 100V, I_D = 33A a 25 °C, R_DS(on) = 44 mΩ, V_GS(th) = 2.0V a 4.0V. Conmutación rápida para minimizar disipación térmica.", table_cell)
        ],
        [
            Paragraph("<b>Diodo Zener BZX55C12</b>", table_cell_bold),
            Paragraph("Referencia y recortador de sobretensiones transitorias en la línea de 12V del relé.", table_cell),
            Paragraph("Semiconductor unión PN abrupta", table_cell),
            Paragraph("Tensión Zener nominal (Vz): 12V (±5%), Potencia máxima disipable: 500 mW, Corriente de prueba: 5 mA.", table_cell)
        ],
        [
            Paragraph("<b>Diodo Schottky SS34</b>", table_cell_bold),
            Paragraph("Diodo de libre rueda en el convertidor reductor conmutado MP1584.", table_cell),
            Paragraph("Semiconductor barrera metal-silicio", table_cell),
            Paragraph("V_RRM = 40V, I_F(AV) = 3.0A, Tensión directa muy reducida (V_F = 0.50V a 3A), respuesta a transitorios en nanosegundos.", table_cell)
        ],
    ]
    t_semi = Table(semi_data, colWidths=[110, 130, 114, 150])
    t_semi.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LINEBELOW', (0,0), (-1,0), 1.2, colors.black),
    ]))
    story.append(t_semi)

    story.append(PageBreak())

    # =========================================================================
    # PÁGINA 8: 6. ANÁLISIS DE COMPONENTES PASIVOS Y TRANSDUCTORES
    # =========================================================================
    story.append(Paragraph('<a name="sec6"/>6. Análisis Técnico de Componentes Pasivos y Transductores', h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.black, spaceAfter=8, spaceBefore=2))

    story.append(Paragraph('<a name="sec6_1"/>6.1. Componentes Pasivos de Filtrado, Desacople y Almacenamiento', h2_style))
    p_pas_1 = (
        "Los componentes pasivos proporcionan la estabilidad analógica y energética requerida para la precisión metrológica del sensor térmico:"
    )
    story.append(Paragraph(p_pas_1, body_style))

    pas_data = [
        [Paragraph("Componente Pasivo", table_cell_header), Paragraph("Función en la Tarjeta SML-400", table_cell_header), Paragraph("Material de Elaboración", table_cell_header), Paragraph("Tolerancia y Características Técnicas", table_cell_header)],
        [
            Paragraph("<b>Resistor SMD 0805 (10 kΩ, 1%)</b>", table_cell_bold),
            Paragraph("Resistencia de polarización (Pull-Up) en bus I2C y divisor de tensión para sensor de humedad.", table_cell),
            Paragraph("Película metálica (Thick Film) sobre sustrato de alúmina cerámica.", table_cell),
            Paragraph("Tolerancia: ±1%, Potencia: 1/8 W (125 mW), Coeficiente térmico: ±100 ppm/°C, Operación: -55 °C a +155 °C.", table_cell)
        ],
        [
            Paragraph("<b>Condensador Cerámico MLCC 0805 (100 nF)</b>", table_cell_bold),
            Paragraph("Desacople de ruidos de conmutación en los pines de alimentación VDD de los circuitos integrados.", table_cell),
            Paragraph("Dieléctrico cerámico Clase II tipo X7R multicapa.", table_cell),
            Paragraph("Capacitancia: 0.1 µF, Tensión nominal: 50V DC, Tolerancia: ±10%, Deriva térmica baja (±15% entre -55 °C y +125 °C).", table_cell)
        ],
        [
            Paragraph("<b>Condensador Electrolítico (220 µF)</b>", table_cell_bold),
            Paragraph("Filtrado de rizado de baja frecuencia en la entrada de alimentación principal de 12V.", table_cell),
            Paragraph("Electrolito líquido no conductor con placas de aluminio oxidado.", table_cell),
            Paragraph("Tensión: 35V DC, Tolerancia: ±20%, Vida útil: 2000 horas a 105 °C, Resistencia serie equivalente reducida (Low ESR).", table_cell)
        ],
        [
            Paragraph("<b>Inductor Blindado SMD (10 µH, 3A)</b>", table_cell_bold),
            Paragraph("Almacenamiento de energía en el ciclo conmutado del convertidor Buck MP1584.", table_cell),
            Paragraph("Bobinado de cobre esmaltado sobre núcleo de ferrita cerrada.", table_cell),
            Paragraph("Inductancia: 10 µH ±20%, Corriente de saturación: 3.8A, Resistencia en DC (DCR): 45 mΩ máx., blindaje contra EMI.", table_cell)
        ],
    ]
    t_pas = Table(pas_data, colWidths=[120, 134, 120, 130])
    t_pas.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 3.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3.5),
        ('LINEBELOW', (0,0), (-1,0), 1.2, colors.black),
    ]))
    story.append(t_pas)

    story.append(Paragraph('<a name="sec6_2"/>6.2. Transductores Energéticos (Optoelectrónicos, Electromagnéticos y Electroacústicos)', h2_style))
    p_pas_2 = (
        "La interacción con las variables físicas del entorno ganadero se canaliza a través de transductores específicos:"
    )
    story.append(Paragraph(p_pas_2, body_style))

    trans_bullets = [
        "<b>Optoelectrónica (Aislamiento con 4N35 y señalización LED):</b> El optoacoplador integra un diodo emisor infrarrojo (GaAs) y un fototransistor de silicio, brindando una barrera de aislamiento dieléctrico de hasta <b>5000 Vrms</b>. Por su parte, los diodos LED SMD 0805 convierten corriente en luz visible por electroluminiscencia a 10 mA para indicar el estado de enfriamiento.",
        "<b>Electromagnetismo (Relé de control de 12V y electroválvula):</b> La bobina del relé transforma pulsos eléctricos en fuerza de atracción magnética para conmutar contactos de hasta 10A / 250VAC hacia el contactor del compresor. Requiere un diodo 1N4007 en antiparalelo como supresor de fuerza contraelectromotriz (Flyback).",
        "<b>Electroacústica (Zumbador / Buzzer piezoeléctrico de alarma local):</b> Transforma señales eléctricas alternadas a 2.4 kHz en ondas de presión sonora (85 dB a 10 cm) mediante la deformación mecánica de un disco cerámico piezoeléctrico ante alertas de calentamiento en el tanque de leche."
    ]
    for tb in trans_bullets:
        story.append(Paragraph(f"• {tb}", bullet_style))

    story.append(PageBreak())

    # =========================================================================
    # PÁGINA 9: 7. CRITERIOS DE ENSAMBLE Y NORMATIVA IPC
    # =========================================================================
    story.append(Paragraph('<a name="sec7"/>7. Criterios de Ensamble y Normativa Técnica IPC', h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.black, spaceAfter=8, spaceBefore=2))

    story.append(Paragraph('<a name="sec7_1"/>7.1. Estándares IPC Aplicables en la Manufactura de la Tarjeta SML-400', h2_style))
    p_norm_1 = (
        "El ensamble de tarjetas electrónicas destinadas al sector ganadero lácteo debe apegarse a normas internacionales de calidad "
        "para garantizar durabilidad en condiciones de alta humedad y vibración mecánica continua impuesta por los motores de los tanques:"
    )
    story.append(Paragraph(p_norm_1, body_style))

    ipc_data = [
        [Paragraph("Norma Técnica Internacional", table_cell_header), Paragraph("Alcance en el Proceso de Ensamble", table_cell_header), Paragraph("Criterio de Aceptabilidad en la Tarjeta SML-400", table_cell_header)],
        [
            Paragraph("<b>IPC-A-610G</b><br/>(Aceptabilidad de Ensambles Electrónicos)", table_cell_bold),
            Paragraph("Inspección visual de uniones de soldadura, alineación de componentes SMD y limpieza de residuos.", table_cell),
            Paragraph("Se exige <b>Clase 2: Productos electrónicos de servicio dedicado</b> (operación continua en campo). Filete de soldadura cóncavo mínimo del 75% en terminales SMD; prohibidos cortos y perlas de estaño.", table_cell)
        ],
        [
            Paragraph("<b>IPC J-STD-001G</b><br/>(Requisitos de Ensambles Soldados)", table_cell_bold),
            Paragraph("Especificación de aleaciones de soldadura, fundentes (flux) y perfiles térmicos.", table_cell),
            Paragraph("Uso de soldadura libre de plomo SAC305 (Sn96.5/Ag3.0/Cu0.5) con fundente No-Clean (ROL0) para evitar corrosión química galvánica en los pads de cobre.", table_cell)
        ],
        [
            Paragraph("<b>IPC-7711/7721</b><br/>(Retrabajo y Reparación de Tarjetas)", table_cell_bold),
            Paragraph("Métodos normalizados para la sustitución de componentes dañados sin estresar térmicamente la PCB.", table_cell),
            Paragraph("Procedimientos de desoldadura por aire caliente a 350 °C máximo con extractores de vacío, evitando el desprendimiento de pistas de cobre.", table_cell)
        ],
    ]
    t_ipc = Table(ipc_data, colWidths=[124, 150, 230])
    t_ipc.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LINEBELOW', (0,0), (-1,0), 1.2, colors.black),
    ]))
    story.append(t_ipc)

    story.append(Paragraph('<a name="sec7_2"/>7.2. Tropicalización, Control ESD y Confiabilidad en el Entorno Ganadero', h2_style))
    p_norm_2 = (
        "Las condiciones ambientales de Carlosama (humedad relativa que suele superar el 85% y temperatura fría) exigen protocolos específicos:"
    )
    story.append(Paragraph(p_norm_2, body_style))

    practices = [
        "<b>Control de Descargas Electrostáticas (ANSI/ESD S20.20):</b> Uso obligatorio de mantas disipativas conectadas a tierra física y pulseras electrostáticas para manipular el microcontrolador ESP32 y el MOSFET IRF540N, cuyas compuertas de óxido de silicio son susceptibles a perforación dieléctrica.",
        "<b>Curva Térmica en Horno de Reflujo:</b> Mantenimiento estricto del perfil térmico: precalentamiento (150 °C a 190 °C en 90 s) para evaporar solventes del flux y pico de reflujo a 245 °C por 25 segundos, previniendo fracturas microestructurales en los condensadores cerámicos MLCC.",
        "<b>Recubrimiento Conformado (Conformal Coating - IPC-CC-830):</b> Aplicación uniforme de barniz acrílico o de silicona sobre la PCB ensamblada. Esta barrera química protege los conductores contra la condensación matutina y los gases corrosivos (amoníaco y vapores de lavado) presentes en las salas de ordeño.",
        "<b>Gabinete Industrial con Grado de Protección IP65:</b> Conexión de borneras tipo prensaestopas para impedir el ingreso de polvo, roedores y gotas de agua provenientes del lavado a presión de los tanques de leche."
    ]
    for pr in practices:
        story.append(Paragraph(f"• {pr}", bullet_style))

    story.append(PageBreak())

    # =========================================================================
    # PÁGINA 10: 8. CONCLUSIONES TÉCNICAS Y REFERENCIAS BIBLIOGRÁFICAS
    # =========================================================================
    story.append(Paragraph('<a name="sec8"/>8. Conclusiones Técnicas y Referencias Bibliográficas', h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.black, spaceAfter=8, spaceBefore=2))

    story.append(Paragraph("8.1. Conclusiones Técnicas", h2_style))
    conclusions = [
        "<b>Impacto directo en la cadena de valor láctea:</b> La aplicación de la tarjeta electrónica SML-400 en el municipio de Cuaspud-Carlosama demuestra que el desarrollo de hardware a medida en la región permite preservar la cadena de frío a 4 °C y optimizar el riego de pasturas, evitando pérdidas por acidificación de la leche cruda y fortaleciendo la economía pecuaria local.",
        "<b>Coherencia en la taxonomía de componentes:</b> La clasificación cuádruple (estructura, material, funcionamiento y energía) no es meramente conceptual; constituye la herramienta de ingeniería para seleccionar componentes compatibles que permitan aislar etapas de potencia de las líneas de señal débil sin comprometer la velocidad ni la precisión.",
        "<b>Diferenciación entre teoría circuital y clasificación formativa:</b> Se identificó que elementos como los diodos y transistores, clasificados formativamente como activos debido a su capacidad de control o regulación no lineal, deben ser analizados térmicamente como dispositivos pasivos disipadores de potencia en los cálculos de diseño para evitar fallas catastróficas.",
        "<b>Rigor en la manufactura bajo estándares IPC:</b> La adopción de la norma IPC-A-610G Clase 2 y la protección por recubrimiento conformado (IPC-CC-830) son condiciones indispensables para que las tarjetas electrónicas ensambladas soporten el ambiente de alta humedad relativa, vapor y vibraciones de las fincas ganaderas de Carlosama."
    ]
    for c in conclusions:
        story.append(Paragraph(f"• {c}", bullet_style))

    story.append(Spacer(1, 8))
    story.append(Paragraph("8.2. Referencias Bibliográficas (Normas APA 7.ª Edición)", h2_style))

    ref_style = ParagraphStyle(
        'RefCustom',
        parent=body_style,
        leftIndent=18,
        firstLineIndent=-18,
        spaceAfter=4,
        fontSize=8.2,
        leading=11.5
    )

    references = [
        "Boylestad, R. L., & Nashelsky, L. (2018). <i>Electrónica: Teoría de circuitos y dispositivos electrónicos</i> (11.ª ed.). Pearson Educación.",
        "Colcircuitos S.A.S. (2025). <i>Guía de diseño para manufactura electrónica (DFM) y ensamble de circuitos impresos</i>. Medellín, Colombia: Documento corporativo de ingeniería.",
        "Espressif Systems. (2024). <i>ESP32 Series Datasheet: 2.4 GHz Wi-Fi and Bluetooth combo chip</i> (v4.2). Documentación técnica de Espressif.",
        "IPC - Association Connecting Electronics Industries. (2020). <i>IPC-A-610G: Aceptabilidad de Ensambles Electrónicos</i>. Bannockburn, IL: Estándar IPC.",
        "IPC - Association Connecting Electronics Industries. (2020). <i>IPC J-STD-001G: Requisitos para ensambles eléctricos y electrónicos soldados</i>. Bannockburn, IL: Estándar IPC.",
        "Malvino, A. P., & Bates, D. J. (2016). <i>Principios de electrónica</i> (8.ª ed.). McGraw-Hill Interamericana.",
        "Monolithic Power Systems. (2023). <i>MP1584: 3A, 1.5MHz, 28V Step-Down Converter Datasheet</i> (Rev. 1.0). MPS Technical Library.",
        "Servicio Nacional de Aprendizaje - SENA. (2026). <i>Guía de aprendizaje 2: Ensamble de tarjetas electrónicas según normativa y documentación técnica</i> (Código 291901060). Bogotá: Dirección de Formación Profesional.",
        "Texas Instruments. (2023). <i>LM358, Dual Operational Amplifiers Datasheet</i> (Rev. W). Texas Instruments Incorporated."
    ]
    for r in references:
        story.append(Paragraph(r, ref_style))

    # Construcción final del documento
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Documento generado exitosamente en: {filename}")

if __name__ == "__main__":
    out_path = sys.argv[1] if len(sys.argv) > 1 else "informe_GA2-291901060-AA1-EV03.pdf"
    build_pdf(out_path)
