from expedientes import (leer, registrar_expediente, buscar_expediente,
                         ordenar_expedientes, listar_expedientes,
                         mostrar_expediente, actualizar_expediente, NOMBRE, CODIGO)
from archivos import (guardar_expedientes, cargar_expedientes, cargar_areas,
                          importar_expedientes)
import os

CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_TXT = os.path.join(CARPETA, "expedientes.txt")
ARCHIVO_CARGAR = os.path.join(CARPETA, "expedientes-cargar.txt")
ARCHIVO_AREAS = os.path.join(CARPETA, "areas.txt")


def mostrar_menu():
    print("==========================")
    print("  MESA DE PARTES DIGITAL")
    print("==========================")
    print("1. Registrar expediente")
    print("2. Buscar expediente por código")
    print("3. Listar expedientes")
    print("4. Ordenar y listar por código")
    print("5. Ordenar y listar por nombre")
    print("6. Actualizar expediente")
    print("7. Importar desde expedientes-cargar.txt")
    print("8. Salir")
    print("==========================")


def menu_buscar(expedientes, areas):
    codigo = leer("Ingrese el código a buscar: ")
    posicion = buscar_expediente(expedientes, codigo)
    if posicion == -1:
        print("Expediente no encontrado.")
    else:
        mostrar_expediente(expedientes[posicion], areas)


def menu_registrar(expedientes, areas):
    nuevos = expedientes[:]
    codigo = registrar_expediente(nuevos, areas)
    if len(nuevos) == len(expedientes):
        return
    try:
        guardar_expedientes(nuevos, ARCHIVO_TXT)
    except FileNotFoundError:
        print("ERROR: no se pudo guardar. El nuevo expediente no se incorporó al sistema.")
        return
    expedientes[:] = nuevos
    print("Expediente registrado correctamente. Código: " + codigo)
    print("Expediente guardado en expedientes.txt.")


def menu_importar(expedientes, areas):
    nuevos, cantidad, errores = importar_expedientes(expedientes, ARCHIVO_CARGAR, areas)
    if nuevos is None:
        for mensaje in errores:
            print("ERROR: " + mensaje)
        print("No se importó nada; los expedientes actuales se conservan.")
        return
    if cantidad == 0:
        print("No hay expedientes nuevos para importar.")
        return
    try:
        guardar_expedientes(nuevos, ARCHIVO_TXT)
    except FileNotFoundError:
        print("ERROR: no se pudo guardar la importación en expedientes.txt.")
        return
    expedientes[:] = nuevos
    print("Se importaron " + str(cantidad) + " expedientes y se guardaron en expedientes.txt.")


def menu_actualizar(expedientes, areas):
    codigo = leer("Código del expediente a actualizar (0 para cancelar): ")
    if codigo.strip() == "0":
        print("Actualización cancelada.")
        return
    posicion = buscar_expediente(expedientes, codigo)
    if posicion == -1:
        print("Expediente no encontrado.")
        return
    mostrar_expediente(expedientes[posicion], areas)
    print("Enter conserva el dato actual. Escriba 0 para cancelar.")
    etiquetas = ["DNI", "Nombre completo", "Correo", "Asunto", "ID del área"]
    cambios = expedientes[posicion][1:]
    for i in range(len(etiquetas)):
        if i == 4:
            for area in areas:
                print(area[0] + ". " + area[1])
        valor = leer(etiquetas[i] + " [" + cambios[i] + "]: ").strip()
        if valor == "0":
            print("Actualización cancelada.")
            return
        if valor != "":
            cambios[i] = valor
    if cambios == expedientes[posicion][1:]:
        print("No se realizaron cambios.")
        return
    nuevos = expedientes[:]
    correcto, errores = actualizar_expediente(nuevos, codigo, cambios[0], cambios[1],
                                             cambios[2], cambios[3], cambios[4], areas)
    if not correcto:
        for mensaje in errores:
            print("ERROR: " + mensaje)
        print("El expediente conserva sus datos anteriores.")
        return
    confirmar = leer("¿Guardar cambios? (s/n): ").strip().lower()
    if confirmar != "s":
        print("Actualización cancelada.")
        return
    try:
        guardar_expedientes(nuevos, ARCHIVO_TXT)
    except FileNotFoundError:
        print("ERROR: no se pudo guardar. El expediente conserva sus datos anteriores.")
        return
    expedientes[:] = nuevos
    print("Expediente actualizado y guardado. Código: " + expedientes[posicion][CODIGO])


expedientes = []
inicio_correcto = True
try:
    areas = cargar_areas(ARCHIVO_AREAS)
except FileNotFoundError:
    print("No se encontró areas.txt.")
    areas = []
    inicio_correcto = False

if len(areas) == 0:
    inicio_correcto = False

# Recupera los registros guardados antes de abrir el menú.
if inicio_correcto and os.path.exists(ARCHIVO_TXT):
    expedientes, errores = cargar_expedientes(ARCHIVO_TXT, areas)
    if expedientes is None:
        for mensaje in errores:
            print("ERROR: " + mensaje)
        print("Revise expedientes.txt antes de iniciar el sistema.")
        inicio_correcto = False

while inicio_correcto:
    mostrar_menu()
    eleccion = leer("Ingrese una opción: ").strip()
    if eleccion == "1":
        menu_registrar(expedientes, areas)
    elif eleccion == "2":
        menu_buscar(expedientes, areas)
    elif eleccion == "3":
        listar_expedientes(expedientes, areas)
    elif eleccion == "4":
        ordenar_expedientes(expedientes, CODIGO)
        listar_expedientes(expedientes, areas)
    elif eleccion == "5":
        ordenar_expedientes(expedientes, NOMBRE)
        listar_expedientes(expedientes, areas)
    elif eleccion == "6":
        menu_actualizar(expedientes, areas)
    elif eleccion == "7":
        menu_importar(expedientes, areas)
    elif eleccion == "8":
        print("Saliendo del sistema. Hasta luego.")
        break
    else:
        print("Opción inválida.")
