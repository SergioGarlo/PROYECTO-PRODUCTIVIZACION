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


def preparar_prediccion(datos_entrada):
    """
    Comprueba los datos recibidos y prepara el DataFrame
    que necesita el modelo.
    """

    # Comprobar que recibimos un diccionario
    if not isinstance(datos_entrada, dict):
        raise ValueError("Los datos deben enviarse como un objeto JSON")

    # Comprobar que están todos los campos
    faltantes = [campo for campo in CAMPOS if campo not in datos_entrada]

    if faltantes:
        raise ValueError(f"Faltan los siguientes campos: {faltantes}")

    # Comprobar país y cultivo
    pais = datos_entrada['pais']
    cultivo = datos_entrada['cultivo']

    if not isinstance(pais, str) or not pais.strip():
        raise ValueError("Debes indicar un país válido")

    if not isinstance(cultivo, str) or not cultivo.strip():
        raise ValueError("Debes indicar un cultivo válido")

    if pais not in PAISES:
        raise ValueError(f"País no disponible: {pais}")

    if cultivo not in CULTIVOS:
        raise ValueError(f"Cultivo no disponible: {cultivo}")

    # Comprobar variables numéricas
    numericas = ['anio', 'lluvia_mm', 'temp_media', 'pesticidas_t']
    valores = {}

    for campo in numericas:
        try:
            valor = float(datos_entrada[campo])
        except (ValueError, TypeError):
            raise ValueError(f"El campo {campo} debe ser numérico")

        if not np.isfinite(valor):
            raise ValueError(f"El campo {campo} debe ser un número válido")

        valores[campo] = valor

    # El año debe ser un número entero
    if not valores['anio'].is_integer():
        raise ValueError("El año debe ser un número entero")

    # Preparar los datos en el orden que espera el modelo
    entrada = pd.DataFrame([{
        'pais': pais,
        'cultivo': cultivo,
        'anio': valores['anio'],
        'lluvia_mm': valores['lluvia_mm'],
        'temp_media': valores['temp_media'],
        'pesticidas_t': valores['pesticidas_t']
    }], columns=CAMPOS)

    return entrada


def ejecutar_prediccion(datos_entrada):
    """Realiza la predicción y devuelve el rendimiento original."""

    entrada = preparar_prediccion(datos_entrada)

    prediccion_log = modelo.predict(entrada)[0]

    rendimiento = np.expm1(prediccion_log)

    return round(float(rendimiento), 2)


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


# GET: recibe los datos mediante parámetros de la URL
@app.route('/predict', methods=['GET'])
def predict_get():

    try:
        datos_entrada = request.args.to_dict()

        rendimiento = ejecutar_prediccion(datos_entrada)

        return jsonify({
            'rendimiento_predicho_hg_ha': rendimiento
        })

    except ValueError as e:
        return jsonify({'error': str(e)}), 400


# POST: recibe los datos mediante un JSON
@app.route('/predict', methods=['POST'])
def predict_post():

    try:
        datos_entrada = request.get_json(silent=True)

        if datos_entrada is None:
            return jsonify({'error': 'Debes enviar un JSON válido'}), 400

        rendimiento = ejecutar_prediccion(datos_entrada)

        return jsonify({
            'rendimiento_predicho_hg_ha': rendimiento
        })

    except ValueError as e:
        return jsonify({'error': str(e)}), 400




# 4. ARRANCAR EN LOCAL (en Render arranca gunicorn y esto no se usa)

if __name__ == '__main__':
    app.run(debug=True)