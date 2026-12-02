import os
import joblib
import numpy as np
import pandas as pd
from flask import Flask, request, jsonify

# 
# 1. ARRANQUE: crear la app y cargar el modelo UNA sola vez
# 
app = Flask(__name__)
app.json.ensure_ascii = False   # para que se vean bien las tildes y la ñ en las respuestas

# Carpeta donde está este archivo (así las rutas funcionan igual en local y en Render)
CARPETA = os.path.dirname(os.path.abspath(__file__))

modelo = joblib.load(os.path.join(CARPETA, 'models', 'model.pkl'))
datos = pd.read_csv(os.path.join(CARPETA, 'data', 'processed.csv'))

PAISES = sorted(datos['pais'].unique())
CULTIVOS = sorted(datos['cultivo'].unique())
CAMPOS = ['pais', 'cultivo', 'anio', 'lluvia_mm', 'temp_media', 'pesticidas_t']


# 
# 3. RUTAS


# Ruta de estado del servicio
@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})


# Portada: explica qué rutas hay
@app.route('/', methods=['GET'])
def home():
    return jsonify({
        'mensaje': 'API de predicción de cosechas',
        'rutas': {'GET /health': 'Comprueba que la API funciona',
            'GET /paises': 'Lista de países disponibles',
            'GET /historico/<pais>/<cultivo>': 'Rendimiento medio histórico (parámetros en el path)',
            'GET /predict?pais=...&cultivo=...&anio=...&lluvia_mm=...&temp_media=...&pesticidas_t=...':
                'Predicción con parámetros en la query',
            'POST /predict': 'Predicción enviando los datos en el cuerpo (JSON)',},})


# Lista de países y cultivos 
@app.route('/paises', methods=['GET'])
def paises():
    return jsonify({'paises': PAISES, 'cultivos': CULTIVOS})


# Parámetros en el PATH: van dentro de la propia dirección
# Ejemplo: /historico/Spain/Wheat
@app.route('/historico/<pais>/<cultivo>', methods=['GET'])
def historico(pais, cultivo):
    filas = datos[(datos['pais'] == pais) & (datos['cultivo'] == cultivo)]
    if filas.empty:
        return jsonify({'error': f'No hay datos de {cultivo} en {pais}'}), 404
    return jsonify({
        'pais': pais,
        'cultivo': cultivo,
        'anios': f"{filas['anio'].min()}-{filas['anio'].max()}",
        'media_historica_hg_ha': round(filas['rendimiento'].mean()),})


# Si alguien pide una ruta que no existe
@app.errorhandler(404)
def no_encontrada(e):
    return jsonify({'error': 'Esa ruta no existe. Mira la lista de rutas en /'}), 404



# 4. ARRANCAR EN LOCAL (en Render arranca gunicorn y esto no se usa)

if __name__ == '__main__':
    app.run(debug=True)