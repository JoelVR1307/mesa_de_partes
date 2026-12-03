Funcion valido <- validar_correo(correo)
    Definir valido Como Logico
    Definir arroba, arrobas, punto, i Como Entero
    Definir c Como Cadena
    valido <- Verdadero
    arroba <- 0
    arrobas <- 0
    punto <- 0
    i <- 1
    Mientras i <= Longitud(correo) Hacer
        c <- Subcadena(correo, i, i)
        Si c = " " Entonces
            valido <- Falso
        FinSi
        Si c = "@" Entonces
            arrobas <- arrobas + 1
            Si arroba = 0 Entonces
                arroba <- i
            FinSi
        FinSi
        Si c = "." Entonces
            punto <- i
        FinSi
        i <- i + 1
    FinMientras
    Si arrobas <> 1 O arroba <= 1 O punto <= arroba + 1 O punto >= Longitud(correo) Entonces
        valido <- Falso
    FinSi
FinFuncion
