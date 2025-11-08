import requests
import json
import sys

# --- Configuración ---
API_ENDPOINT = "http://127.0.0.1:8000/api/v1/payments/"
JSON_FILE_PATH = "datos_pagos.json" # Asegúrate que este sea el nombre de tu archivo

def subir_datos():
    """
    Lee el archivo JSON y envía cada registro al API,
    convirtiendo 'payment_id' a string.
    """
    
    # 1. Leer el archivo JSON
    try:
        with open(JSON_FILE_PATH, 'r', encoding='utf-8') as f:
            datos = json.load(f)
    except FileNotFoundError:
        print(f"Error: No se pudo encontrar el archivo '{JSON_FILE_PATH}'.")
        return
    except json.JSONDecodeError:
        print(f"Error: El archivo '{JSON_FILE_PATH}' no es un JSON válido.")
        return

    if not isinstance(datos, list):
        print("Error: El archivo JSON debe contener una lista [...] de pagos.")
        return

    print(f"Iniciando carga de {len(datos)} registros desde '{JSON_FILE_PATH}'...")
    
    exitosos = 0
    fallidos = 0

    # 2. Recorrer la lista y llamar al API por cada registro
    for i, pago in enumerate(datos):
        
        # --- MODIFICACIÓN CLAVE (INICIO) ---

        # 2a. Verificar que los campos esenciales existan (para omitir registros incompletos)
        pid = pago.get('payment_id')
        cid = pago.get('cedula_usuario')

        if not pid or not cid:
            print(f"  (Registro {i+1}/{len(datos)}) FALLO (Datos Incompletos): Se omite. Faltan payment_id o cedula_usuario.")
            fallidos += 1
            continue

        # 2b. Convertir los IDs a String (Tu solicitud)
        # Esto soluciona el error de tipos (número vs string)
        pago['payment_id'] = str(pid)
        pago['cedula_usuario'] = str(cid)
        
        # --- MODIFICACIÓN CLAVE (FIN) ---
            
        try:
            # 3. Hacemos la petición POST a la API con los datos corregidos
            response = requests.post(API_ENDPOINT, json=pago)
            
            # 201 Created (Éxito)
            if response.status_code == 201:
                print(f"  (Registro {i+1}/{len(datos)}) ÉXITO: Payment ID {pago.get('payment_id')} creado.")
                exitosos += 1
            
            # 422 (Error de validación de Pydantic)
            elif response.status_code == 422:
                print(f"  (Registro {i+1}/{len(datos)}) FALLO (Datos Inválidos): Payment ID {pago.get('payment_id')}.")
                print(f"     Detalle: {response.json().get('detail')}")
                fallidos += 1
            
            # Otros errores del servidor
            else:
                print(f"  (Registro {i+1}/{len(datos)}) FALLO (Error {response.status_code}): Payment ID {pago.get('payment_id')}.")
                print(f"     Detalle: {response.text}")
                fallidos += 1
                
        except requests.exceptions.ConnectionError:
            print(f"\nError Fatal: No se pudo conectar a la API en {API_ENDPOINT}.")
            print("¿Estás seguro de que la API (uvicorn) está en ejecución?")
            return
        except Exception as e:
            print(f"\nError inesperado procesando {pago.get('payment_id')}: {e}")
            fallidos += 1

    print("\n--- Resumen de la Carga ---")
    print(f"Registros exitosos: {exitosos}")
    print(f"Registros fallidos:  {fallidos}")

if __name__ == "__main__":
    subir_datos()