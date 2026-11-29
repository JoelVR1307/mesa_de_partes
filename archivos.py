from expedientes import crear_expediente, generar_codigo


def guardar_expedientes(expedientes, ruta):
    archivo = open(ruta, "w", encoding="utf-8")
    for exp in expedientes:
        registro = ",".join(exp)  #une los campos del expediente con comas 
        archivo.write(registro + "\n")
    archivo.close()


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
        #convierte nombres de áreas antiguos a sus identificadores
        for area in areas:
            if datos[5].strip().lower() == area[1].lower():
                datos[5] = area[0]
                break
        codigo, errores = crear_expediente(nuevos, datos[1], datos[2], datos[3],
                                           datos[4], datos[5], areas)
        if codigo is None:
            return None, ["Línea " + str(numero) + ": " + " / ".join(errores)]
        ultima_fila = len(nuevos) - 1
        codigo_original = datos[0]
        nuevos[ultima_fila][0] = codigo_original
        codigos.append(codigo_original)

    #comprueba que cada código aparezca una sola vez
    for i in range(len(nuevos)):
        esperado = generar_codigo(i)
        cantidad = 0
        for codigo in codigos:
            if codigo == esperado:
                cantidad += 1
        if cantidad != 1:
            return None, ["Los códigos no son correlativos (EXP-0001, EXP-0002...)."]
    return nuevos, []


def cargar_areas(ruta):
    archivo = open(ruta, "r", encoding="utf-8")
    contenido = archivo.read()
    archivo.close()
    areas = []
    numero = 0
    for linea in contenido.splitlines():
        numero += 1
        if linea.strip() != "":
            datos = linea.split(",")
            if len(datos) != 2:
                raise ValueError(f"Línea {numero}: cada área debe tener ID,nombre.")
            id_area = datos[0].strip()
            nombre = datos[1].strip()
            if not id_area.isascii() or not id_area.isdigit() or int(id_area) < 1 or nombre == "":
                raise ValueError(f"Línea {numero}: el área debe tener un ID positivo y un nombre.")
            if str(int(id_area)) != id_area:
                raise ValueError(f"Línea {numero}: escriba el ID sin ceros iniciales.")
            for area in areas:
                if area[0] == id_area:
                    raise ValueError(f"Línea {numero}: el ID del área está repetido: {id_area}.")
            areas.append([id_area, nombre])
    if len(areas) == 0:
        raise ValueError("El archivo de áreas está vacío.")
    return areas


def importar_expedientes(expedientes, ruta, areas):
    #valida todo el archivo antes de incorporar sus registros
    importados, errores = cargar_expedientes(ruta, areas)
    if importados is None:
        return None, 0, errores
    nuevos = expedientes.copy()
    cantidad = 0
    for exp in importados:
        repetido = False
        for actual in nuevos:
            #compara los datos sin contar el código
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
