# Mesa de partes digital

Aplicación de consola para registrar hasta 100 expedientes con DNI, nombre,
correo, asunto e ID de área. Usa listas de listas, búsqueda lineal y ordenamiento burbuja.

## Ejecución

Se necesita Python 3, sin instalar paquetes. Desde esta carpeta:

```
python main.py
```

El menú se mantiene con un while y termina con break:

1. Registrar expediente y guardarlo automáticamente.
2. Buscar expediente por código.
3. Listar expedientes.
4. Ordenar y listar por código.
5. Ordenar y listar por nombre.
6. Actualizar expediente.
7. Importar desde expedientes-cargar.txt.
8. Salir.

## Almacenamiento

`areas.txt` contiene un ID fijo y el nombre por línea, por ejemplo `1,Rentas`.
El usuario elige el número y el expediente guarda ese ID. Al consultar se muestran
el ID y su nombre. No se deben reutilizar IDs existentes para otras áreas.

`expedientes.txt` contiene los registros del sistema. Se recupera automáticamente
al iniciar y se actualiza al registrar, actualizar o importar. No hace falta elegir guardar.
Ordenar cambia la presentación en memoria; no cambia los códigos de los expedientes.

Cada registro tiene seis campos separados por comas y termina con un salto de línea:

```
EXP-0001,01234567,Ana Ruiz,ana@example.com,Solicitud de licencia,1
```

Los campos son código, DNI, nombre, correo, asunto e ID del área, sin encabezado.
La escritura usa open, write y close; la lectura usa open, read y close.
No se permiten comas ni saltos de línea dentro de los datos.

## Actualizar expediente

La opción 6 busca por código y muestra los datos actuales. Permite corregir DNI,
nombre, correo, asunto e ID de área. Enter conserva un campo; 0 cancela la edición.
El código original se mantiene y no se crea otro expediente.

Todos los cambios se validan antes de guardar. La respuesta s confirma el guardado
automático en expedientes.txt; otra respuesta cancela. Si los datos son inválidos,
se conserva el expediente anterior. También se puede actualizar con 100 registros.
Las áreas disponibles se muestran al registrar y al editar el ID del área.

## Importación

`expedientes-cargar.txt`.
La opción 7 valida todo el archivo, agrega los registros a la lista actual y guarda
el resultado en expedientes.txt. El archivo de importación permanece intacto.

Se asignan códigos nuevos según la cantidad actual, para evitar conflictos con
los códigos del archivo externo. Los registros que coinciden en DNI, nombre,
correo, asunto e ID de área se omiten. Un ciudadano puede presentar varios asuntos.
Importar otra vez el mismo archivo no duplica esos registros.

Si una fila es inválida o el total supera 100 (registros de prueba), se rechaza toda la importación.
Los registros actuales se conservan. Si expedientes.txt tiene datos inválidos al
iniciar, el programa informa el error y termina para evitar reemplazarlos.
Los archivos anteriores que guardaban el nombre del área se convierten a IDs
al cargarse y usan IDs en el siguiente guardado.

## Validaciones

DNI de 8 dígitos, conservando ceros iniciales; nombre de al menos 3 caracteres
sin dígitos; correo con una sola arroba y punto posterior, sin espacios; asunto
de 5 a 100 caracteres; ID del área existente. Códigos desde EXP-0001 hasta EXP-0100.

## Archivos del proyecto

- main.py: menú, guardado automático e importación.
- expedientes.py: registro, búsqueda, ordenamiento y listado.
- validaciones.py: reglas de los campos.
- archivos.py: lectura y escritura de TXT e integración de importaciones.
- areas.txt: catálogo de áreas.
El formato y los datos se revisan con condiciones y mensajes. Para salir, usa 8.

