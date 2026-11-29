from validaciones import (validar_dni, validar_nombre, validar_correo,
                          validar_asunto, validar_area)

MAX_EXPEDIENTES = 100
#cada constante indica una columna del expediente
CODIGO = 0
DNI = 1
NOMBRE = 2
CORREO = 3
ASUNTO = 4
AREA = 5


#genera el código correlativo con ceros a la izquierda
def generar_codigo(cantidad):
    numero = cantidad + 1
    if numero < 10:
        codigo = "EXP-000" + str(numero)
    elif numero < 100:
        codigo = "EXP-00" + str(numero)
    else:
        codigo = "EXP-0" + str(numero)
    return codigo


def crear_expediente(expedientes, dni, nombre, correo, asunto, area, areas):
    if len(expedientes) >= MAX_EXPEDIENTES:
        return None, ["La lista de expedientes está llena (máximo 100)."]
    dni = dni.strip()
    nombre = nombre.strip()
    correo = correo.strip()
    asunto = asunto.strip()
    area = area.strip()

    errores = []
    if not validar_dni(dni):
        errores.append("DNI inválido: debe tener 8 dígitos.")
    if not validar_nombre(nombre):
        errores.append("Nombre inválido: mínimo 3 letras, sin números.")
    if not validar_correo(correo):
        errores.append("Correo inválido: use el formato usuario@dominio.ext.")
    if not validar_asunto(asunto):
        errores.append("Asunto inválido: debe tener entre 5 y 100 caracteres.")
    posicion = validar_area(area, areas)
    if posicion == -1:
        errores.append("Área inválida: ingrese un ID de la lista.")

    for dato in [dni, nombre, correo, asunto, area]:
        if "," in dato or "\n" in dato or "\r" in dato:
            errores.append("No use comas ni saltos de línea en los datos.")
            break

    if len(errores) > 0:
        return None, errores
    #agrega el expediente solo si todos los datos son válidos
    codigo = generar_codigo(len(expedientes))
    id_area = areas[posicion][0]
    expediente = [codigo, dni, nombre, correo, asunto, id_area]
    expedientes.append(expediente)
    return codigo, []


def buscar_expediente(expedientes, codigo):
    #búsqueda lineal por codigo
    posicion = -1
    codigo = codigo.strip().upper()
    for i in range(len(expedientes)):
        if expedientes[i][CODIGO] == codigo:
            posicion = i
    return posicion


def ordenar_expedientes(expedientes, columna):
    #ordena por burbuja comparando filas vecinas
    cantidad = len(expedientes)
    for i in range(cantidad - 1):
        for j in range(cantidad - 1 - i):
            primero = expedientes[j][columna].lower()
            siguiente = expedientes[j + 1][columna].lower()
            if primero > siguiente:
                auxiliar = expedientes[j]
                expedientes[j] = expedientes[j + 1]
                expedientes[j + 1] = auxiliar


def actualizar_expediente(expedientes, codigo, dni, nombre, correo, asunto, area, areas):
    posicion = buscar_expediente(expedientes, codigo)
    if posicion == -1:
        return False, ["Expediente no encontrado."]
    #valida los cambios y conserva el código original
    datos = []
    nuevo_codigo, errores = crear_expediente(datos, dni, nombre, correo, asunto, area, areas)
    if nuevo_codigo is None:
        return False, errores
    datos[0][CODIGO] = expedientes[posicion][CODIGO]
    expedientes[posicion] = datos[0]
    return True, []
