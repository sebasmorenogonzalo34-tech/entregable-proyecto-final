"""
Descarga las librerías front-end a Xportbike/Public (uso sin internet).
Ejecutar una sola vez con internet:   python descargar_librerias.py
Luego en Xportbike/settings.py poner:  USAR_CDN = False
"""
import os
import urllib.request

PUB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Xportbike', 'Public')
BI = 'https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/'
FA = 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/4.7.0/'
ARCHIVOS = {
    'Css/bootstrap.css': 'https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.css',
    'Css/bootstrap.css.map': 'https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.css.map',
    'Css/bootstrap-icons.css': BI + 'bootstrap-icons.css',
    'Css/fonts/bootstrap-icons.woff2': BI + 'fonts/bootstrap-icons.woff2',
    'Css/fonts/bootstrap-icons.woff': BI + 'fonts/bootstrap-icons.woff',
    'Css/font-awesome.min.css': FA + 'css/font-awesome.min.css',
    'fonts/fontawesome-webfont.woff2': FA + 'fonts/fontawesome-webfont.woff2',
    'fonts/fontawesome-webfont.woff': FA + 'fonts/fontawesome-webfont.woff',
    'fonts/fontawesome-webfont.ttf': FA + 'fonts/fontawesome-webfont.ttf',
    'Js/bootstrap.bundle.js': 'https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.js',
    'Js/jquery-3.7.1.min.js': 'https://code.jquery.com/jquery-3.7.1.min.js',
    'Js/sweetalert2@11.js': 'https://cdn.jsdelivr.net/npm/sweetalert2@11',
    'Js/jspdf.umd.min.js': 'https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js',
}

for destino, url in ARCHIVOS.items():
    ruta = os.path.join(PUB, destino)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    print('Descargando', destino)
    urllib.request.urlretrieve(url, ruta)
print('Listo. Cambie USAR_CDN = False en settings.py')
