from validaciones import (validar_dni, validar_nombre, validar_correo,
                          validar_asunto, validar_area)

MAX_EXPEDIENTES = 100
# Columnas de cada expediente.
CODIGO, DNI, NOMBRE, CORREO, ASUNTO, AREA = 0, 1, 2, 3, 4, 5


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
    dni, nombre, correo = dni.strip(), nombre.strip(), correo.strip()
    asunto, area = asunto.strip(), area.strip()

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
    codigo = generar_codigo(len(expedientes))
    expedientes.append([codigo, dni, nombre, correo, asunto, areas[posicion][0]])
    return codigo, []


def registrar_expediente(expedientes, areas):
    if len(expedientes) >= MAX_EXPEDIENTES:
        print("ERROR: la lista de expedientes está llena (máximo 100).")
        return
    print("--- REGISTRAR EXPEDIENTE ---")
    dni = leer("DNI (8 dígitos): ")
    nombre = leer("Nombre completo: ")
    correo = leer("Correo electrónico: ")
    asunto = leer("Asunto: ")
    print("Áreas disponibles:")
    for area_disponible in areas:
        print(area_disponible[0] + ". " + area_disponible[1])
    area = leer("ID del área de destino: ")
    codigo, errores = crear_expediente(expedientes, dni, nombre, correo,
                                       asunto, area, areas)
    if codigo is None:
        for mensaje in errores:
            print("ERROR: " + mensaje)
        print("El expediente NO fue registrado.")
    else:
        return codigo


def leer(mensaje):
    return input(mensaje)


def buscar_expediente(expedientes, codigo):
    # Búsqueda lineal.
    posicion = -1
    codigo = codigo.strip().upper()
    for i in range(len(expedientes)):
        if expedientes[i][CODIGO] == codigo:
            posicion = i
    return posicion


def ordenar_expedientes(expedientes, columna):
    # Ordenamiento burbuja.
    cantidad = len(expedientes)
    for i in range(cantidad - 1):
        for j in range(cantidad - 1 - i):
            if expedientes[j][columna].lower() > expedientes[j + 1][columna].lower():
                auxiliar = expedientes[j]
                expedientes[j] = expedientes[j + 1]
                expedientes[j + 1] = auxiliar


def mostrar_expediente(exp, areas):
    print("Código : " + exp[CODIGO])
    print("DNI    : " + exp[DNI])
    print("Nombre : " + exp[NOMBRE])
    print("Correo : " + exp[CORREO])
    print("Asunto : " + exp[ASUNTO])
    posicion = validar_area(exp[AREA], areas)
    nombre_area = "Área no disponible"
    if posicion != -1:
        nombre_area = areas[posicion][1]
    print("Área   : " + exp[AREA] + " - " + nombre_area)


def listar_expedientes(expedientes, areas):
    print("--- LISTA DE EXPEDIENTES ---")
    if len(expedientes) == 0:
        print("No hay expedientes registrados.")
    for exp in expedientes:
        mostrar_expediente(exp, areas)
        print("-----------------------")


def actualizar_expediente(expedientes, codigo, dni, nombre, correo, asunto, area, areas):
    posicion = buscar_expediente(expedientes, codigo)
    if posicion == -1:
        return False, ["Expediente no encontrado."]
    # Valida los cambios antes de reemplazar la fila.
    datos = []
    nuevo_codigo, errores = crear_expediente(datos, dni, nombre, correo, asunto, area, areas)
    if nuevo_codigo is None:
        return False, errores
    datos[0][CODIGO] = expedientes[posicion][CODIGO]
    expedientes[posicion] = datos[0]
    return True, []
