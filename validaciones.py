#revisa el dni como texto para conservar los ceros iniciales
def validar_dni(dni):
    valido = True
    if len(dni) != 8:
        valido = False
    else:
        for i in range(8):
            if dni[i] < "0" or dni[i] > "9":
                valido = False
    return valido


def validar_nombre(nombre):
    valido = True
    if len(nombre) < 3:
        valido = False
    else:
        for i in range(len(nombre)):
            letra = nombre[i]
            if letra >= "0" and letra <= "9":
                valido = False
    return valido


def validar_correo(correo):
    valido = True
    #usa un índice negativo mientras no encuentre el simbolo
    arroba = -1
    cantidad_arrobas = 0
    punto = -1
    for i in range(len(correo)):
        c = correo[i]
        if c.isspace():
            valido = False
        if c == "@":
            cantidad_arrobas += 1
            if arroba == -1:
                arroba = i
        if c == ".":
            punto = i
    if cantidad_arrobas != 1 or arroba < 1:
        valido = False
    if punto < arroba + 2 or punto >= len(correo) - 1:
        valido = False
    return valido


def validar_asunto(asunto):
    longitud = len(asunto)
    if longitud < 5 or longitud > 100:
        return False
    return True


def validar_area(id_area, areas):
    posicion = -1
    for i in range(len(areas)):
        if areas[i][0] == id_area.strip():
            posicion = i
    return posicion
