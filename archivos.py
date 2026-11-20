from expedientes import crear_expediente, generar_codigo


def guardar_expedientes(expedientes, ruta):
    archivo = open(ruta, "w", encoding="utf-8")
    for exp in expedientes:
        registro = exp[0] + "," + exp[1] + "," + exp[2] + "," + exp[3] + "," + exp[4] + "," + exp[5]
        archivo.write(registro + "\n")
    archivo.close()
    return len(expedientes)


def cargar_expedientes(ruta, areas):
    try:
        archivo = open(ruta, "r", encoding="utf-8")
        contenido = archivo.read()
        archivo.close()
    except FileNotFoundError:
        return None, ["No se pudo abrir el archivo: " + ruta]

    nuevos = []
    codigos = []
    numero = 0
    for linea in contenido.splitlines():
        numero += 1
        datos = linea.split(",")
        if len(datos) != 6:
            return None, ["Línea " + str(numero) + ": debe tener 6 datos."]
        # Convierte el nombre de archivos anteriores a su ID.
        for area in areas:
            if datos[5].strip().lower() == area[1].lower():
                datos[5] = area[0]
                break
        codigo, errores = crear_expediente(nuevos, datos[1], datos[2], datos[3],
                                           datos[4], datos[5], areas)
        if codigo is None:
            return None, ["Línea " + str(numero) + ": " + " / ".join(errores)]
        nuevos[-1][0] = datos[0]
        codigos.append([datos[0]])

    # Comprueba que no falten ni se repitan códigos.
    for i in range(len(nuevos)):
        esperado = generar_codigo(i)
        cantidad = 0
        for fila in codigos:
            if fila[0] == esperado:
                cantidad += 1
        if cantidad != 1:
            return None, ["Los códigos no son correlativos (EXP-0001, EXP-0002...)."]
    return nuevos, []


def cargar_areas(ruta):
    archivo = open(ruta, "r", encoding="utf-8")
    contenido = archivo.read()
    archivo.close()
    areas = []
    for linea in contenido.splitlines():
        if linea.strip() != "":
            datos = linea.split(",")
            if len(datos) != 2:
                print("ERROR: Cada área debe tener ID,nombre.")
                return []
            id_area = datos[0].strip()
            nombre = datos[1].strip()
            if not id_area.isascii() or not id_area.isdigit() or int(id_area) < 1 or nombre == "":
                print("ERROR: El área debe tener un ID positivo y un nombre.")
                return []
            if str(int(id_area)) != id_area:
                print("ERROR: Escriba el ID sin ceros iniciales.")
                return []
            for area in areas:
                if area[0] == id_area:
                    print("ERROR: El ID del área está repetido: " + id_area)
                    return []
            areas.append([id_area, nombre])
    if len(areas) == 0:
        print("ERROR: El archivo de áreas está vacío.")
        return []
    return areas


def importar_expedientes(expedientes, ruta, areas):
    importados, errores = cargar_expedientes(ruta, areas)
    if importados is None:
        return None, 0, errores
    nuevos = expedientes[:]
    cantidad = 0
    for exp in importados:
        repetido = False
        for actual in nuevos:
            if actual[1:] == exp[1:]:
                repetido = True
                break
        if not repetido:
            codigo, errores = crear_expediente(nuevos, exp[1], exp[2], exp[3],
                                               exp[4], exp[5], areas)
            if codigo is None:
                return None, 0, errores
            cantidad += 1
    return nuevos, cantidad, []
