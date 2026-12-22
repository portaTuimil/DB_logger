import sys
from copy import copy
from PySide6.QtCore import QFile, QAbstractTableModel, Qt
from PySide6.QtGui import QColor, QPixmap
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QApplication, QTableView, QPushButton, QHeaderView,QAbstractItemView, QComboBox, QCheckBox

class Modelo(QAbstractTableModel):
    def __init__(self, parent=None):
        super(Modelo, self).__init__(parent)

        self.__datos = {}
        self.__id = []
        self.__cabeceras = ["Fecha/hora", "T (ºC)", "H(%)", "PWM", "ADC", "Puls.", "LED", "R", "G", "B", "Int. RGB"]
        self.tipo = None
        self.currentData = []
        self.currentDataFiltered = []
        self.delta_checked = False

    def muestras(self, currentData):
        self.tipo = "muestras"
        self.currentData = currentData
        self.currentDataFiltered = []
        if self.delta_checked:
            self.filtrar()
        self.layoutChanged.emit()

    def check(self, bool):
        self.delta_checked = bool
        if bool:
            self.filtrar()
        self.layoutChanged.emit()

    def get_cabeceras(self):
        return copy(self.__cabeceras)


    def rowCount(self, posicion):
        if self.delta_checked:
            return len(self.currentDataFiltered)
        else :
            return len(self.currentData)

    def columnCount(self, posicion):
        return len(self.__cabeceras)

    def headerData(self, n_columna, orientacion, peticion):
        if peticion == Qt.ItemDataRole.DisplayRole:
            if orientacion == Qt.Orientation.Horizontal:
                return self.__cabeceras[n_columna]
        return None

    def filtrar(self):
        filtrados = []
        anterior = None
        for fila in self.currentData:
            if anterior is None or fila[4:] != anterior[4:]:
                filtrados.append(fila)
                anterior = fila
        self.currentDataFiltered = filtrados
        self.layoutChanged.emit()

    def filas(self):
        return len(self.currentDataFiltered)


    def data(self, posicion, peticion):
        n_fila = posicion.row()
        n_columna = posicion.column()

        if peticion == Qt.ItemDataRole.DisplayRole or peticion == Qt.ItemDataRole.EditRole:
            if self.delta_checked and self.currentDataFiltered == []:
                self.filtrar()
                return self.currentDataFiltered[n_fila][n_columna]
            elif self.delta_checked and self.currentDataFiltered != []:
                return str(self.currentDataFiltered[n_fila][n_columna])
            else:
                return str(self.currentData[n_fila][n_columna])

        elif peticion == Qt.ItemDataRole.TextAlignmentRole:
            if n_columna == 0:
                return Qt.AlignmentFlag.AlignLeft
            else:
                return Qt.AlignmentFlag.AlignCenter
        return None

    def flags(self, posicion):
        return Qt.ItemIsSelectable | Qt.ItemIsEnabled



