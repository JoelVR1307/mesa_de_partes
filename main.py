import os
import sys

from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QComboBox, QDialog, QDialogButtonBox,
    QFormLayout, QHeaderView, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
    QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from archivos import cargar_areas, cargar_expedientes, guardar_expedientes, importar_expedientes
from expedientes import (
    AREA, ASUNTO, CODIGO, CORREO, DNI, NOMBRE, actualizar_expediente, buscar_expediente,
    crear_expediente, ordenar_expedientes,
)
from validaciones import validar_area

CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_TXT = os.path.join(CARPETA, "expedientes.txt")
ARCHIVO_CARGAR = os.path.join(CARPETA, "expedientes-cargar.txt")
ARCHIVO_AREAS = os.path.join(CARPETA, "areas.txt")


class FormularioExpediente(QDialog):
    def __init__(self, ventana, expediente=None):
        super().__init__(ventana)
        self.ventana = ventana
        self.expediente = expediente
        if expediente is None:
            self.setWindowTitle("Registrar expediente")
        else:
            self.setWindowTitle("Actualizar expediente")
        self.setMinimumWidth(430)
        formulario = QFormLayout(self)  #ordena etiquetas y campos en dos columnas

        if expediente is not None:
            formulario.addRow("Código", QLabel(expediente[CODIGO]))

        self.dni = QLineEdit()  #crea un campo de texto de una línea
        self.nombre = QLineEdit()
        self.correo = QLineEdit()
        self.asunto = QLineEdit()

        if expediente is not None:
            self.dni.setText(expediente[DNI])  #carga el valor actual en el campo
            self.nombre.setText(expediente[NOMBRE])
            self.correo.setText(expediente[CORREO])
            self.asunto.setText(expediente[ASUNTO])

        formulario.addRow("DNI", self.dni)  #agrega la etiqueta y el campo a una fila
        formulario.addRow("Nombre completo", self.nombre)
        formulario.addRow("Correo", self.correo)
        formulario.addRow("Asunto", self.asunto)

        self.area = QComboBox()  #crea una lista desplegable para las áreas
        self.area.addItem("Seleccione un área", "")
        for area in ventana.areas:
            id_area = area[0]
            nombre_area = area[1]
            opcion = f"{id_area} - {nombre_area}"
            self.area.addItem(opcion, id_area)  #muestra el nombre y guarda el id
        if expediente is not None:
            id_area = expediente[AREA]
            posicion = self.area.findData(id_area)  #busca la opción por su id
            self.area.setCurrentIndex(posicion)  #selecciona el área actual
        formulario.addRow("Área de destino", self.area)

        botones = QDialogButtonBox()  #agrupa los botones del formulario
        botones.addButton("Guardar", QDialogButtonBox.ButtonRole.AcceptRole)
        botones.addButton("Cancelar", QDialogButtonBox.ButtonRole.RejectRole)
        botones.accepted.connect(self.guardar)  #llama a guardar al pulsar el botón
        botones.rejected.connect(self.reject)  #cierra el formulario al cancelar
        formulario.addRow(botones)

    def guardar(self):
        dni = self.dni.text()
        nombre = self.nombre.text()
        correo = self.correo.text()
        asunto = self.asunto.text()
        id_area = self.area.currentData()  #obtiene el id del área elegida

        dni = dni.strip()
        nombre = nombre.strip()
        correo = correo.strip()
        asunto = asunto.strip()

        areas = self.ventana.areas
        nuevos = self.ventana.expedientes.copy()  #copia la lista antes de intentar guardar
        if self.expediente is None:
            codigo, errores = crear_expediente(nuevos, dni, nombre, correo, asunto, id_area, areas)
            mensaje = f"Expediente {codigo} registrado."
        else:
            codigo = self.expediente[CODIGO]
            datos = [dni, nombre, correo, asunto, id_area]
            datos_actuales = self.expediente[1:]  #toma los campos después del código
            if datos == datos_actuales:
                self.ventana.estado.setText("No se realizaron cambios.")
                self.accept()
                return
            actualizado, errores = actualizar_expediente(
                nuevos, codigo, dni, nombre, correo, asunto, id_area, areas
            )
            if not actualizado:
                aviso = "\n".join(errores)
                QMessageBox.warning(self, "Revise los datos", aviso)
                return
            mensaje = f"Expediente {codigo} actualizado."

        if len(errores) > 0:
            aviso = "\n".join(errores)
            QMessageBox.warning(self, "Revise los datos", aviso)
            return

        guardado = self.ventana.guardar(nuevos, mensaje, self, codigo)
        if guardado:
            self.accept()  #cierra el formulario después de guardar


class VentanaMesaDePartes(QWidget):
    def __init__(self, expedientes, areas):
        super().__init__()
        self.expedientes = expedientes
        self.areas = areas
        self.setWindowTitle("Mesa de partes digital")
        self.resize(990, 530)

        contenido = QVBoxLayout(self)  #ordena los elementos de arriba hacia abajo
        contenido.setContentsMargins(18, 16, 18, 16)
        contenido.setSpacing(12)
        titulo = QLabel("Mesa de partes digital")
        fuente = titulo.font()
        fuente.setPointSize(17)
        fuente.setBold(True)
        titulo.setFont(fuente)
        contenido.addWidget(titulo)

        controles = QHBoxLayout()  #coloca los controles uno al lado del otro
        self.codigo = QLineEdit()
        self.codigo.setPlaceholderText("Código, ej. EXP-0001")
        self.codigo.setAccessibleName("Código de expediente")
        self.codigo.returnPressed.connect(self.buscar)  #busca al presionar enter
        controles.addWidget(self.codigo, 1)
        buscar = QPushButton("Buscar")
        buscar.clicked.connect(self.buscar)  #llama a la búsqueda al pulsar el botón
        controles.addWidget(buscar)

        ver_todos = QPushButton("Ver todos")
        ver_todos.clicked.connect(self.ver_todos)
        controles.addWidget(ver_todos)
        controles.addSpacing(12)
        controles.addWidget(QLabel("Ordenar por"))
        self.orden = QComboBox()
        self.orden.setAccessibleName("Orden de expedientes")
        self.orden.addItem("Orden de la lista")
        self.orden.addItem("Código", CODIGO)
        self.orden.addItem("Nombre", NOMBRE)
        self.orden.currentIndexChanged.connect(self.mostrar_expedientes)  #actualiza la tabla al cambiar el orden
        controles.addWidget(self.orden)
        contenido.addLayout(controles)

        self.tabla = QTableWidget(0, 6)  #crea una tabla vacía de seis columnas
        self.tabla.setHorizontalHeaderLabels(["Código", "DNI", "Nombre completo", "Correo", "Asunto", "Área"])
        self.tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)  #impide editar directamente las celdas
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)  #selecciona la fila completa
        self.tabla.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)  #permite seleccionar una fila a la vez
        self.tabla.setAlternatingRowColors(True)
        self.tabla.verticalHeader().hide()
        cabecera = self.tabla.horizontalHeader()
        cabecera.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)  #reparte el espacio entre las columnas
        for columna in (CODIGO, DNI):
            cabecera.setSectionResizeMode(columna, QHeaderView.ResizeMode.ResizeToContents)
        self.tabla.cellDoubleClicked.connect(self.editar)  #abre la edición con doble clic
        contenido.addWidget(self.tabla)

        acciones = QHBoxLayout()
        registrar = QPushButton("Registrar expediente")
        registrar.clicked.connect(self.registrar)
        acciones.addWidget(registrar)
        self.editar_bot = QPushButton("Editar seleccionado")
        self.editar_bot.clicked.connect(self.editar)
        self.tabla.itemSelectionChanged.connect(self.actualizar_boton_editar)  #actualiza el botón al cambiar la selección
        acciones.addWidget(self.editar_bot)
        importar = QPushButton("Importar expedientes")
        importar.setToolTip("Cargar desde expedientes-cargar.txt")
        importar.clicked.connect(self.importar)
        acciones.addWidget(importar)
        acciones.addStretch()
        salir = QPushButton("Salir")
        salir.clicked.connect(self.close)
        acciones.addWidget(salir)
        contenido.addLayout(acciones)
        self.estado = QLabel()  #muestra mensajes debajo de la tabla
        self.estado.setWordWrap(True)
        contenido.addWidget(self.estado)

        self.filtro = ""
        self.mostrar_expedientes()

    def mostrar_expedientes(self):
        #usa una copia para ordenar la tabla sin alterar la lista original
        visibles = self.expedientes.copy()
        columna = self.orden.currentData()
        if columna is not None:
            ordenar_expedientes(visibles, columna)
        if self.filtro:
            posicion = buscar_expediente(visibles, self.filtro)
            if posicion == -1:
                visibles = []
            else:
                expediente_encontrado = visibles[posicion]
                visibles = [expediente_encontrado]

        self.tabla.clearSelection()
        self.tabla.setRowCount(len(visibles))
        for fila in range(len(visibles)):
            datos = visibles[fila].copy()
            id_area = datos[AREA]
            posicion_area = validar_area(id_area, self.areas)
            area = self.areas[posicion_area]
            nombre_area = area[1]
            datos[AREA] = f"{id_area} - {nombre_area}"
            for columna in range(len(datos)):
                dato = datos[columna]
                celda = QTableWidgetItem(dato)  #crea una celda con el dato del expediente
                celda.setToolTip(dato)
                self.tabla.setItem(fila, columna, celda)
        self.editar_bot.setEnabled(False)
        if self.filtro and not visibles:
            self.estado.setText("Expediente no encontrado.")
        elif not visibles:
            self.estado.setText("No hay expedientes registrados.")
        else:
            self.estado.setText(f"Expedientes mostrados: {len(visibles)} de {len(self.expedientes)}")

    def actualizar_boton_editar(self):
        seleccion = self.tabla.selectedItems()  #obtiene las celdas seleccionadas
        if len(seleccion) > 0:
            self.editar_bot.setEnabled(True)
        else:
            self.editar_bot.setEnabled(False)

    def buscar(self):
        codigo = self.codigo.text()
        codigo = codigo.strip()
        if codigo == "":
            self.estado.setText("Ingrese el código del expediente para buscar.")
            self.codigo.setFocus()
            return
        self.filtro = codigo
        self.mostrar_expedientes()
        if self.tabla.rowCount() == 1:
            self.tabla.selectRow(0)
            self.actualizar_boton_editar()

    def ver_todos(self):
        self.codigo.clear()
        self.filtro = ""
        self.mostrar_expedientes()

    def registrar(self):
        formulario = FormularioExpediente(self)
        formulario.exec()  #abre el formulario y espera a que se cierre

    def editar(self):
        seleccion = self.tabla.selectedItems()
        if len(seleccion) > 0:
            celda_seleccionada = seleccion[0]
            fila = celda_seleccionada.row()
            celda_codigo = self.tabla.item(fila, CODIGO)
            codigo = celda_codigo.text()
            posicion = buscar_expediente(self.expedientes, codigo)
            expediente = self.expedientes[posicion]
            formulario = FormularioExpediente(self, expediente)
            formulario.exec()

    def importar(self):
        try:
            nuevos, cantidad, errores = importar_expedientes(self.expedientes, ARCHIVO_CARGAR, self.areas)
        except (OSError, UnicodeError) as error:
            QMessageBox.warning(self, "Error de importación", f"No se pudo leer expedientes-cargar.txt.\n{error}")
            return
        if errores:
            QMessageBox.warning(self, "Error de importación", "\n".join(errores))
        elif cantidad == 0:
            self.estado.setText("No hay expedientes nuevos para importar.")
        else:
            self.guardar(nuevos, f"Se importaron {cantidad} expedientes.", self)

    def guardar(self, nuevos, mensaje, dialogo, codigo=""):
        try:
            guardar_expedientes(nuevos, ARCHIVO_TXT)
        except OSError as error:
            QMessageBox.warning(dialogo, "Error de guardado", f"No se pudo guardar expedientes.txt.\n{error}")
            return False
        #actualiza la lista cuando termina el guardado
        self.expedientes[:] = nuevos  #reemplaza los elementos de la lista guardada
        self.ver_todos()
        if codigo:
            for fila in range(self.tabla.rowCount()):
                celda_codigo = self.tabla.item(fila, CODIGO)
                if celda_codigo.text() == codigo:
                    self.tabla.selectRow(fila)
                    self.actualizar_boton_editar()
                    self.tabla.scrollToItem(celda_codigo)
                    break
        self.estado.setText(mensaje)
        return True


def main():
    app = QApplication(sys.argv)  #inicia la aplicación gráfica
    try:
        areas = cargar_areas(ARCHIVO_AREAS)
    except (OSError, ValueError) as error:
        QMessageBox.critical(None, "Revise areas.txt", str(error))
        return 1

    #recupera los datos guardados antes de mostrar la ventana
    try:
        expedientes = []
        if os.path.exists(ARCHIVO_TXT):
            expedientes, errores = cargar_expedientes(ARCHIVO_TXT, areas)
            if errores:
                QMessageBox.critical(None, "Revise expedientes.txt", "\n".join(errores))
                return 1
    except (OSError, UnicodeError) as error:
        QMessageBox.critical(None, "Error de inicio", f"No se pudo cargar el sistema.\n{error}")
        return 1

    ventana = VentanaMesaDePartes(expedientes, areas)
    ventana.show()
    return app.exec()  #mantiene la ventana respondiendo a eventos


if __name__ == "__main__":
    sys.exit(main())
