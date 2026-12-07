"""Información ampliada de los productos que no son motos (cascos, chaquetas, guantes, escapes...).

Cada producto tiene varios paneles: titulo, icono (Bootstrap Icons), principal (dato grande), etiqueta y una lista
de pares (dato, valor). Son datos de REFERENCIA: confirme con el fabricante antes de publicarlos.
Se buscan por el nombre del producto; si no está, se usa la información de su categoría.
"""

GARANTIA = ('bi-shield-check', 'Garantía y entrega', '12 meses', 'Garantía del producto', [
    ('Garantía', '12 meses contra defectos de fabricación'),
    ('Entrega', 'En tienda o envío a todo el país'),
    ('Cambios', 'Hasta 8 días con etiqueta y empaque'),
    ('Asesoría', 'Te ayudamos a elegir la talla o el modelo'),
])

def _casco(proteccion, principal, etq, extra):
    return [
        ('bi-shield-fill-check', 'Protección', principal, etq, proteccion),
        ('bi-eye', 'Visor y visión', extra[0], extra[1], extra[2]),
        ('bi-wind', 'Comodidad', 'Ventilación', 'Pensado para rodar horas', [
            ('Ventilación', 'Entradas frontales y salidas traseras'),
            ('Interior', 'Forro removible y lavable'),
            ('Ajuste', 'Almohadillas de mejillas ajustables'),
            ('Tallas', 'XS a XXL'),
        ]),
        GARANTIA,
    ]


POR_NOMBRE = {
    'Casco integral Racing': [
        ('bi-shield-fill-check', 'Protección', 'ECE / DOT', 'Certificación de seguridad', [
            ('Carcasa', 'Fibra compuesta de alta resistencia'),
            ('Interior', 'Poliestireno expandido de doble densidad'),
            ('Cierre', 'Correa con doble anilla en D'),
            ('Peso', 'Aprox. 1.450 g'),
        ]),
        ('bi-eye', 'Visor', 'Antivaho', 'Visión clara en cualquier clima', [
            ('Material', 'Policarbonato con filtro UV'),
            ('Tratamiento', 'Antivaho y antirayaduras'),
            ('Cambio', 'Rápido, sin herramientas'),
            ('Visor solar', 'Interno y retráctil'),
        ]),
        ('bi-wind', 'Comodidad', 'Ventilación', 'Pensado para rodar horas', [
            ('Ventilación', 'Entradas frontales y extractor trasero'),
            ('Forro', 'Removible y lavable'),
            ('Ruido', 'Sellos laterales y nuca'),
            ('Tallas', 'XS a XXL'),
        ]),
        GARANTIA,
    ],
    'Chaqueta Racing Pro': [
        ('bi-shield-fill-check', 'Protecciones', 'Nivel 1', 'Protectores certificados', [
            ('Codos y hombros', 'Protectores removibles'),
            ('Espalda', 'Protector con espacio para espaldera'),
            ('Zonas críticas', 'Refuerzo doble en hombros y codos'),
            ('Reflectivos', 'Detalles para ser visto de noche'),
        ]),
        ('bi-layers', 'Materiales', 'Cuero', 'Resistente a la abrasión', [
            ('Exterior', 'Cuero con paneles elásticos'),
            ('Forro', 'Malla transpirable y térmico removible'),
            ('Costuras', 'Triple costura en zonas de impacto'),
            ('Cierres', 'Metálicos de alta resistencia'),
        ]),
        ('bi-person-check', 'Ajuste', 'Ergonómico', 'Cómoda en posición de pista', [
            ('Corte', 'Preformado para posición deportiva'),
            ('Ajustes', 'Cintas en cintura y brazos'),
            ('Ventilación', 'Aberturas con cierre en pecho y espalda'),
            ('Tallas', 'S a XXL'),
        ]),
        GARANTIA,
    ],
    'Guantes de pista': [
        ('bi-shield-fill-check', 'Protección', 'Nudillos', 'Refuerzo contra impacto', [
            ('Nudillos', 'Protector rígido de carbono'),
            ('Palma', 'Refuerzo deslizante'),
            ('Dedos', 'Protectores articulados'),
            ('Muñeca', 'Cierre doble con velcro'),
        ]),
        ('bi-hand-index-thumb', 'Agarre', 'Cuero', 'Tacto y control del manubrio', [
            ('Material', 'Cuero de canguro y textil elástico'),
            ('Palma', 'Antideslizante'),
            ('Pantalla', 'Punta del índice compatible con celular'),
            ('Forro', 'Suave y transpirable'),
        ]),
        ('bi-rulers', 'Tallas', 'S a XL', 'Elige la tuya', [
            ('S', 'Contorno de mano 18–19 cm'),
            ('M', 'Contorno de mano 19–20 cm'),
            ('L', 'Contorno de mano 20–21 cm'),
            ('XL', 'Contorno de mano 21–22 cm'),
        ]),
        GARANTIA,
    ],
    'Escape deportivo Slip-On': [
        ('bi-speedometer2', 'Rendimiento', 'Más potencia', 'Mejor respuesta y mejor sonido', [
            ('Mejora', 'Más potencia a medio y alto régimen'),
            ('Peso', 'Hasta 3 kg menos que el original'),
            ('Sonido', 'Más profundo, sin pasarse del límite'),
            ('Instalación', 'Slip-On: se monta sobre el colector original'),
        ]),
        ('bi-layers', 'Materiales', 'Inox + carbono', 'Hecho para durar', [
            ('Cuerpo', 'Acero inoxidable'),
            ('Tapa', 'Fibra de carbono'),
            ('Acabado', 'Resistente al calor y a la corrosión'),
            ('Soportes', 'Incluidos'),
        ]),
        ('bi-wrench-adjustable', 'Instalación', 'En taller', 'Montaje con nuestros técnicos', [
            ('Montaje', 'Lo instalamos en nuestro taller'),
            ('Tiempo', 'Aprox. 1 hora'),
            ('Compatibilidad', 'Consulta si sirve para tu moto'),
            ('Ajuste', 'Incluye revisión de sellado y soportes'),
        ]),
        GARANTIA,
    ],
    'Alpinestars Supertech S-M10': _casco(
        [('Carcasa', 'Fibra de carbono de competencia'), ('Sistema MIPS', 'Reduce la rotación del impacto'), ('Tipo', 'Motocross / off-road'), ('Cierre', 'Doble anilla en D')],
        'MIPS', 'Carcasa de carbono y protección rotacional',
        ('Visera', 'Aerodinámica y ajustable', [('Visera', 'Larga, para sol y ramas'), ('Gafas', 'Compatible con goggles'), ('Mentonera', 'Con ventilación amplia'), ('Visión', 'Campo abierto')])),
    'AGV K1 S': _casco(
        [('Carcasa', 'Termoplástico de alta resistencia'), ('Tipo', 'Integral deportivo'), ('Cierre', 'Doble anilla en D'), ('Gráfica', 'Starline')],
        'Integral', 'Ligero y deportivo',
        ('Visor', 'Amplio y panorámico', [('Material', 'Policarbonato'), ('Tratamiento', 'Antirayaduras'), ('Cambio', 'Rápido, sin herramientas'), ('Pinlock', 'Preparado para lámina antivaho')])),
    'Alpinestars Supertech R10 Carbono': _casco(
        [('Carcasa', 'Fibra de carbono'), ('Certificación', 'DOT (confirmar ECE)'), ('Tipo', 'Integral de competencia'), ('Aerodinámica', 'Spoiler trasero')],
        'Carbono', 'Ligereza y resistencia de competencia',
        ('Visor espejado', 'Reduce el brillo', [('Material', 'Policarbonato con filtro UV'), ('Acabado', 'Espejado'), ('Cambio', 'Rápido'), ('Sellado', 'Ajuste hermético')])),
}

TRAJE = [
    ('bi-shield-fill-check', 'Protecciones', 'Nivel 2', 'Pensado para pista', [
        ('Hombros, codos y rodillas', 'Protectores integrados'),
        ('Espalda', 'Espacio para protector dorsal'),
        ('Deslizadores', 'En rodillas, codos y hombros'),
        ('Airbag', 'Compatible con sistema de airbag (confirmar)'),
    ]),
    ('bi-layers', 'Materiales', 'Cuero', 'Resistente a la abrasión', [
        ('Exterior', 'Cuero con paneles elásticos'),
        ('Forro', 'Malla transpirable'),
        ('Costuras', 'Dobles en zonas de impacto'),
        ('Cierres', 'Metálicos de alta resistencia'),
    ]),
    ('bi-person-check', 'Ajuste', 'Una pieza', 'Posición deportiva', [
        ('Corte', 'Preformado para posición de pista'),
        ('Ajustes', 'Cintas en cintura y brazos'),
        ('Ventilación', 'Perforaciones en pecho y espalda'),
        ('Tallas', '44 a 60 EU'),
    ]),
    GARANTIA,
]

BOTAS = [
    ('bi-shield-fill-check', 'Protección', 'Tobillo', 'Refuerzos contra impacto', [
        ('Tobillo', 'Protección rígida articulada'),
        ('Puntera y talón', 'Refuerzo contra impactos'),
        ('Caña', 'Alta, para proteger la pierna'),
        ('Deslizador', 'Pieza de desgaste en la puntera'),
    ]),
    ('bi-layers', 'Materiales', 'Cuero', 'Duraderas y cómodas', [
        ('Exterior', 'Cuero y microfibra'),
        ('Interior', 'Forro transpirable'),
        ('Suela', 'Antideslizante'),
        ('Cierre', 'Hebillas o cremallera con velcro'),
    ]),
    ('bi-rulers', 'Tallas', '38 a 47', 'Elige la tuya', [
        ('Ajuste', 'Se recomienda probar con tu calcetín de moto'),
        ('Cambios', 'Hasta 8 días con etiqueta y empaque'),
        ('Asesoría', 'Te ayudamos a elegir la talla'),
        ('Cuidado', 'Limpiar con paño húmedo'),
    ]),
    GARANTIA,
]

GENERICO = [
    ('bi-stars', 'Detalles', 'Calidad Xportbike', 'Seleccionado por nuestro equipo', [
        ('Disponibilidad', 'Consulta en tienda'),
        ('Compatibilidad', 'Te ayudamos a confirmar que sirva para tu moto'),
        ('Asesoría', 'Atención personalizada'),
        ('Instalación', 'Disponible en nuestro taller'),
    ]),
    GARANTIA,
]

# Color de fondo por categoría (matiz, intensidad)
PALETA_CATEGORIA = {'Motos': (4, 100), 'Cascos': (352, 90), 'Indumentaria': (24, 90), 'Repuestos': (205, 70), 'Accesorios': (150, 60), 'Botas': (28, 70)}
ICONO_CATEGORIA = {'Motos': 'bi-bicycle', 'Cascos': 'bi-shield-fill-check', 'Indumentaria': 'bi-person-fill', 'Repuestos': 'bi-gear-wide-connected', 'Accesorios': 'bi-box-seam', 'Botas': 'bi-arrow-bar-up'}


def paneles_producto(p):
    base = POR_NOMBRE.get(p.nombre)
    if base is None:                                # producto nuevo: se busca por palabra del nombre
        n = p.nombre.lower()
        for clave, datos in (('traje', TRAJE), ('bota', BOTAS), ('chaqueta', POR_NOMBRE['Chaqueta Racing Pro']),
                             ('guante', POR_NOMBRE['Guantes de pista']), ('casco', POR_NOMBRE['Casco integral Racing']),
                             ('escape', POR_NOMBRE['Escape deportivo Slip-On'])):
            if clave in n:
                base = datos
                break
    if base is None:
        base = GENERICO
    return [{'icono': i, 'titulo': t, 'principal': g, 'etiqueta': e, 'lista': l} for (i, t, g, e, l) in base]
