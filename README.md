# Despliegue local de una API de credit scoring

## Objetivo

Ejecutar un pipeline entrenado como un servicio HTTP local y obtener predicciones desde un cliente Python independiente.

La API recibe un JSON, valida sus campos, construye un DataFrame, ejecuta el pipeline y devuelve un JSON. El servidor utiliza FastAPI y Uvicorn; el cliente utiliza httpx. La clase 1 representa incumplimiento y la clase 0, ausencia de incumplimiento. La probabilidad corresponde a la clase 1.

## Requisitos previos

- Windows con Python 3.12 de 64 bits y su lanzador `py` instalado. La comprobación en una terminal es `py -3.12 --version`.
- Conexión a Internet durante la instalación inicial de dependencias.
- Archivo original `pipeline_credit_scoring.joblib`, con el preprocesamiento y el modelo entrenado.
- Puerto 8000 disponible. Si existe un servidor de una práctica anterior, detenerlo antes de iniciar esta aplicación.

Las versiones de requirements.txt corresponden a las declaradas en el material de la sesión 9. El modelo original no se incluye en este paquete; debe copiarse a la carpeta extraída. No se realiza entrenamiento durante el despliegue.

## Archivos

| Archivo | Función |
|---|---|
| api_credito.py | Aplicación FastAPI y carga del modelo. |
| consultar_api.py | Datos del solicitante, solicitud HTTP y presentación de la respuesta. |
| requirements.txt | Dependencias y versiones. |
| iniciar_api.bat | Preparación del entorno e inicio del servidor. |
| consultar_api.bat | Ejecución del cliente con el mismo entorno. |
| README.md | Guía de ejecución y práctica. |
| pipeline_credit_scoring.joblib | Modelo existente que debe añadirse a la carpeta. |

## Secuencia de clase

### 1. Preparar la carpeta

Extraer completamente el ZIP. Copiar `pipeline_credit_scoring.joblib` a la misma carpeta que `api_credito.py` y los archivos BAT. No ejecutar los BAT desde la vista comprimida del ZIP.

Abrir `api_credito.py` con un editor de texto para identificar la carga del modelo, la clase `SolicitudCredito` y las rutas. Abrir `consultar_api.py` para identificar la URL y el diccionario del solicitante.

### 2. Iniciar el servidor

Ejecutar `iniciar_api.bat` con doble clic.

En la primera ejecución se crea `.venv`, se instalan las dependencias y se inicia Uvicorn. Al terminar la instalación se registra un marcador para omitirla en las siguientes ejecuciones. Los scripts utilizan directamente el Python del entorno virtual; no es necesario activarlo manualmente.

Esperar los mensajes `Application startup complete` y `Uvicorn running on http://127.0.0.1:8000`. La ventana debe permanecer abierta mientras se realizan consultas. El proceso sigue activo aunque la consola no muestre nuevos mensajes.

### 3. Comprobar la API en el navegador

Abrir <http://127.0.0.1:8000/>. La respuesta esperada es:

```json
{"mensaje": "API de credit scoring activa"}
```

Abrir <http://127.0.0.1:8000/docs>. Expandir `POST /predict`, seleccionar **Try it out**, sustituir el contenido por el siguiente JSON y seleccionar **Execute**:

```json
{
  "person_age": 35,
  "person_income": 65000,
  "person_emp_length": 8,
  "loan_amnt": 8000,
  "person_home_ownership": "MORTGAGE",
  "loan_intent": "EDUCATION"
}
```

Revisar el código HTTP `200` y los campos `clase_predicha` y `probabilidad_incumplimiento`. Los valores numéricos dependen del modelo original.

### 4. Consultar desde Python

Mantener abierta la ventana del servidor y ejecutar `consultar_api.bat` con doble clic. Se abrirá una segunda ventana con el código HTTP, el JSON y la probabilidad expresada como porcentaje.

El cliente envía el diccionario con `httpx.post(..., json=solicitante)`. El código de estado se obtiene con `status_code` y el JSON se convierte en un diccionario mediante `.json()`.

Observar también la ventana del servidor: debe registrarse una solicitud `POST /predict` con respuesta `200 OK`.

### 5. Modificar el monto del préstamo

Abrir `consultar_api.py` con el Bloc de notas u otro editor. Cambiar únicamente `"loan_amnt": 8000` por `"loan_amnt": 14000`, guardar el archivo y volver a ejecutar `consultar_api.bat`.

Comparar las probabilidades antes y después del cambio. El resultado puede cambiar o mantenerse según el modelo; no se presupone un aumento de riesgo. No es necesario reiniciar la API cuando solo se modifican los datos del cliente.

### 6. Consultar un perfil con un dato nulo

Sustituir el diccionario `solicitante` de `consultar_api.py` por:

```python
solicitante = {
    "person_age": 23,
    "person_income": 18000,
    "person_emp_length": None,
    "loan_amnt": 14000,
    "person_home_ownership": "RENT",
    "loan_intent": "MEDICAL",
}
```

Guardar y ejecutar nuevamente `consultar_api.bat`. Se espera `200` si se utiliza el pipeline con imputación del ejercicio. En Python se escribe `None`; httpx lo convierte en `null` al enviar el JSON. El campo debe estar presente aunque su valor sea nulo.

### 7. Observar un error de validación

Eliminar la línea `"loan_amnt": 14000,` del diccionario, guardar y ejecutar el cliente. La respuesta esperada es `422`, con `loan_amnt` identificado como campo obligatorio ausente dentro de `detail`.

Restaurar el campo después de la prueba. Como ejercicio adicional, introducir `"alto"` en `person_income` y observar el error de tipo. El código 422 corresponde a la validación de la solicitud y no a una predicción del modelo.

### 8. Detener y volver a iniciar

Seleccionar la ventana del servidor y pulsar `Ctrl + C`. Si Windows solicita confirmar la terminación del archivo por lotes, confirmar.

Ejecutar el cliente con el servidor detenido para observar el mensaje de conexión. Volver a ejecutar `iniciar_api.bat` y, cuando termine el inicio, repetir la consulta. El entorno ya creado se reutilizará.

## Campos de entrada

| Campo | Tipo | Ejemplo |
|---|---|---|
| person_age | Entero | 35 |
| person_income | Número | 65000 |
| person_emp_length | Número o nulo | 8 / null |
| loan_amnt | Número | 8000 |
| person_home_ownership | Texto | MORTGAGE |
| loan_intent | Texto | EDUCATION |

Todos los campos son obligatorios. Las categorías deben corresponder al modelo utilizado. La validación de esta práctica comprueba los tipos básicos y la presencia de los campos; no incorpora reglas de negocio sobre rangos o categorías.

## Incidencias frecuentes

| Situación | Acción |
|---|---|
| No se encuentra el modelo | Colocar el archivo con el nombre exacto `pipeline_credit_scoring.joblib` junto a `api_credito.py`. |
| No se reconoce `py` o falta Python 3.12 | Instalar Python 3.12 de 64 bits con su lanzador de Windows. |
| Falla la instalación | Revisar el mensaje y la conexión a Internet. Ejecutar nuevamente `iniciar_api.bat`; una instalación incompleta no se marca como finalizada. |
| El puerto 8000 ya está ocupado | Detener el servidor anterior y repetir el inicio. |
| El cliente no se conecta | Confirmar que la ventana del servidor sigue abierta y que terminó el inicio. |
| Se modificó api_credito.py | Detener y volver a iniciar el servidor para cargar los cambios. |
| Se modificó requirements.txt | Borrar únicamente `.venv\instalacion_completa.txt` y volver a iniciar para repetir la instalación. |
| Swagger no carga sus controles | Comprobar Internet: la interfaz usa recursos externos. El cliente Python permite continuar las consultas locales. |

La dirección `127.0.0.1` corresponde al equipo donde se ejecuta el servidor. El cliente y el servidor de esta práctica se ejecutan en el mismo equipo. Google Colab no puede consultar directamente esta dirección del equipo Windows.

## Referencias

- FastAPI: https://fastapi.tiangolo.com/tutorial/first-steps/
- Persistencia y compatibilidad de modelos: https://scikit-learn.org/stable/model_persistence.html
