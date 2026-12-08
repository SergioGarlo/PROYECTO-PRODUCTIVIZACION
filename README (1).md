# Predicción de cosechas con Flask

Este proyecto es una API hecha con Flask que predice el rendimiento de un cultivo a partir de seis datos: el país, el cultivo, el año, la lluvia (mm), la temperatura media (°C) y los pesticidas (toneladas). Detrás hay un modelo de Machine Learning (un Random Forest de scikit-learn) que se carga una sola vez cuando arranca la aplicación.

Lo hicimos como proyecto de productivización: construir la API, meterle un modelo, trabajar en equipo con Git y desplegarlo para que cualquiera pueda usarlo desde una URL pública.

## La API ya está desplegada

**https://proyecto-productivizacion-4m8o.onrender.com**

La tenemos en el plan gratuito de Render, que duerme el servicio cuando pasa un rato sin recibir peticiones. Si la primera petición tarda cerca de un minuto en responder, es normal: está despertando. Después va con normalidad.

## Rutas

| Método | Ruta | Qué hace |
| --- | --- | --- |
| GET | `/` | Portada con la lista de rutas |
| GET | `/health` | Comprueba que el servicio está vivo |
| GET | `/paises` | Lista de países y cultivos que acepta el modelo |
| GET | `/historico/<pais>/<cultivo>` | Rendimiento medio histórico (parámetros en el path) |
| GET | `/predict?pais=...&cultivo=...` | Predicción con los parámetros en la query |
| POST | `/predict` | Predicción con los datos en el cuerpo, en JSON |

Los países y los cultivos hay que escribirlos tal como salen en `/paises`, en inglés y con las mismas mayúsculas (`Spain`, `Wheat`...).

### Un ejemplo

Una petición `POST` a `/predict` con este JSON:

```json
{
  "pais": "Spain",
  "cultivo": "Wheat",
  "anio": 2013,
  "lluvia_mm": 636,
  "temp_media": 15.71,
  "pesticidas_t": 54197
}
```

Devuelve el rendimiento predicho en hg/ha (hectogramos por hectárea):

```json
{
  "rendimiento_predicho_hg_ha": 32688.18
}
```

La misma predicción por GET, con todo en la dirección:

```
https://proyecto-productivizacion-4m8o.onrender.com/predict?pais=Spain&cultivo=Wheat&anio=2013&lluvia_mm=636&temp_media=15.71&pesticidas_t=54197
```

Si algo falta o no es válido, la API responde con un error claro. Por ejemplo, con un país que no existe devuelve un `400` con un mensaje como `{"error": "País no disponible: ..."}`.

## Cómo está organizado el repositorio

```
PROYECTO-PRODUCTIVIZACION/
├── .vscode/          configuración de VS Code
├── data/             datos procesados (processed.csv)
├── docs/             documentación del proyecto
├── models/           modelo entrenado (model.pkl)
├── notebooks/        notebook de entrenamiento (entrenamiento.ipynb)
├── .gitignore        lo que no se sube a GitHub (por ejemplo, el entorno virtual)
├── app.py            la API de Flask
└── requirements.txt  librerías necesarias
```

En la carpeta `docs/` está la documentación:

- Las **instrucciones de ejecución y despliegue**, paso a paso y desde cero.
- El **documento de Git**, donde contamos cómo hemos trabajado con ramas, commits y pull requests.

`app.py` y `requirements.txt` tienen que estar en la raíz, no dentro de ninguna carpeta, porque Render los busca ahí. Y `app.py` espera encontrar `data/` y `models/` justo a su lado.

## Cómo ejecutarlo en local

Hace falta Python (nosotros desplegamos con la 3.13.0) y Git.

1. Clonamos el repositorio y entramos en la carpeta:

   ```
   git clone https://github.com/SergioGarlo/PROYECTO-PRODUCTIVIZACION.git
   cd PROYECTO-PRODUCTIVIZACION
   ```

2. Creamos un entorno virtual y lo activamos. En Mac o Linux:

   ```
   python -m venv venv
   source venv/bin/activate
   ```

   En Windows el segundo comando es `venv\Scripts\activate`.

3. Instalamos las librerías:

   ```
   pip install -r requirements.txt
   ```

4. Arrancamos la API:

   ```
   python app.py
   ```

5. Abrimos http://127.0.0.1:5000/health en el navegador. Si sale `{"status":"ok"}`, está funcionando.

En Mac, si aparece el error `Address already in use`, es porque el puerto 5000 lo usa otro programa del sistema. Se soluciona cambiando el puerto en la última línea de `app.py`. Todos los detalles están en las instrucciones de la carpeta `docs/`.

## El modelo

Es un `RandomForestRegressor` con 50 árboles dentro de un pipeline de scikit-learn, que codifica el país y el cultivo con `OneHotEncoder` y escala las variables numéricas con `StandardScaler`. Predice el logaritmo del rendimiento, y la API lo convierte de nuevo al valor real.

Sobre los datos de prueba (el 20 % del total) obtuvimos un R² de 0,959 y un MAE de 7733 hg/ha. Se entrena en `notebooks/entrenamiento.ipynb`.

Guardamos el modelo con scikit-learn 1.9.1, así que esa es la versión que fijamos en `requirements.txt`. Con otra versión, el `model.pkl` puede dar avisos o errores al cargarse.

## Cómo lo desplegamos

Está en Render, conectado a este repositorio:

- Se despliega desde la rama `main`. Cada vez que se fusiona algo ahí, Render vuelve a desplegar solo.
- Comando de construcción: `pip install -r requirements.txt`
- Comando de arranque: `gunicorn app:app`
- Variable de entorno: `PYTHON_VERSION` con el valor `3.13.0`
- Región: Frankfurt, plan gratuito.

## Limitaciones

- Los datos del modelo van de 1990 a 2013. La API acepta años fuera de ese rango, pero la predicción no sería fiable.
- Solo funciona con los países y cultivos que salen en `/paises`.
- El plan gratuito de Render tarda en responder cuando el servicio estaba dormido.

## Cómo hemos trabajado con Git

Cada tarea se ha hecho en su propia rama, con commits pequeños, y los cambios han llegado a `main` mediante pull requests revisados por otra persona del equipo. El detalle está en el documento de Git de la carpeta `docs/`.

## Autores

Sergio, Maxima, Noa y Catalin.
