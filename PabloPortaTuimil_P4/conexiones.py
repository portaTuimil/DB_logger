import mysql.connector

from PySide6.QtCore import Qt
from PySide6.QtCore import QTimer
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QMainWindow, QApplication, QGraphicsOpacityEffect, QMessageBox

from OPCUA import OPC_UA
import sys

from Práctica_4.Modelo import Modelo
from Práctica_4.ui_interfaz import Ui_MainWindow

p_real = "ESP32.WROOM."
p_simulado = "ESP32_Simulator.WROOM."
def establecer_connexion(IP, usuario, contrasinal, puerto, p):
    try:
        cliente = OPC_UA(f"opc.tcp://{usuario}:{contrasinal}@{IP}:{puerto}")

        cliente.registraTag(p + "LED_rojo", OPC_UA.BOOL)
        cliente.registraTag(p + "Pulsador_rojo", OPC_UA.BOOL)

        cliente.registraTag(p + "Temperatura", OPC_UA.UINT16)
        cliente.registraTag(p + "Humedad", OPC_UA.UINT16)
        cliente.registraTag(p + "Potenciometro", OPC_UA.UINT16)

        cliente.registraTag(p + "Azul_RGB", OPC_UA.UINT16)
        cliente.registraTag(p + "Rojo_RGB", OPC_UA.UINT16)
        cliente.registraTag(p + "Verde_RGB", OPC_UA.UINT16)
        cliente.registraTag(p + "Intensidad_RGB", OPC_UA.UINT16)
        cliente.registraTag(p + "Intensidad_azul", OPC_UA.UINT16)
        return cliente
    except Exception as e:
        return "Error de conexión: " + str(e)

def conectar_DB():
    try:
        conexion = mysql.connector.connect(host="localhost", user="usuario", password="clave", database="scada_esp32")
        return conexion
    except mysql.connector.Error as e:
        QMessageBox.warning(None, "Error", "Error al conectar con la base de datos")
        sys.exit("Error al conectar: " + str(e))


class ventanaPrincipal(Ui_MainWindow, QMainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.pix_led_rojo = QPixmap("imagenes_p3/LamparaRoja.png")
        self.pix_led_gris = QPixmap("imagenes_p3/LamparaGris.png")
        self.led_rojo.setPixmap(self.pix_led_gris)
        self.pb_pulsador.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.lbl_sensor.setPixmap(QPixmap("imagenes_p3/dth11.png"))
        self.effect = QGraphicsOpacityEffect(self.lbl_azul)
        self.lbl_azul.setGraphicsEffect(self.effect)

        self.pb_conectar.clicked.connect(self.conectar)
        self.pb_desconectar.clicked.connect(self.desconectar)
        self.cliente = None
        self.pb_led_rojo.clicked.connect(self.led_rojo_toogle)
        self.pb_rgb.clicked.connect(self.rgb_aplicar)

        self.timer = QTimer()
        self.timer.timeout.connect(self.check_pulsador)

        self.le_IP.setText("localhost")
        self.le_usuario.setText("Administrator")
        self.le_contrasinal.setText("InformaticaIndustrial2026")
        self.sb_puerto.setValue(49320)
        self.p = None

        self.lbl_warning.setVisible(False)
        self.pb_led_rojo.setEnabled(False)
        self.pb_desconectar.setEnabled(False)
        self.pb_rgb.setEnabled(False)

        #Práctica 4:
        self.canal = None
        try:
            self.conexion = conectar_DB()
            if isinstance(self.conexion, str):
                raise Exception(self.conexion)
            else:
                self.cursor = self.conexion.cursor()
        except Exception as e:
            self.error(str(e))

        self.pb_iniciar.clicked.connect(self.iniciar)
        self.pb_finalizar.setEnabled(False)
        self.pb_finalizar.clicked.connect(self.finalizar)
        self.db_timer = QTimer()
        self.db_timer.timeout.connect(self.registrar)
        self.db_id = None
        self.alarmaTemp = 0
        self.alarmaHum = 0
        self.pb_mostrar.clicked.connect(self.mostrar)
        self.listWidget.itemSelectionChanged.connect(self.currentItem)
        self.current = None
        self.currentID = None
        self.pb_eliminar_ensayo.clicked.connect(self.eliminar_ensayo)
        self.pb_eliminar_ensayo.setEnabled(False)
        self.modelo = Modelo()
        self.tableView.setModel(self.modelo)
        self.pb_muestras.clicked.connect(self.muestras)
        self.pb_alarmas.clicked.connect(self.alarmas)
        self.pb_muestras.setEnabled(False)
        self.pb_alarmas.setEnabled(False)
        self.check_cambios.stateChanged.connect(self.filtrar)
        self.currentData = None
        self.currentDataFiltered = None




    def conectar(self):
        try:
            if self.checkBox.isChecked():
                self.cliente = establecer_connexion(self.le_IP.text(), self.le_usuario.text(), self.le_contrasinal.text(), self.sb_puerto.value(), p_simulado)
                if not isinstance(self.cliente, str):
                    self.p = p_simulado
                    self.canal = "Simulado"
            else:
                self.cliente = establecer_connexion(self.le_IP.text(), self.le_usuario.text(), self.le_contrasinal.text(), self.sb_puerto.value(), p_real)
                if not isinstance(self.cliente, str):
                    self.p = p_real
                    self.canal = "Real"
            if isinstance(self.cliente, str):
                self.error(self.cliente)
                self.cliente = None
            else:
                self.chequear_led_rojo()
                self.prompt.setText("Conectado")
                self.pb_conectar.setEnabled(False)
                self.sb_B.setValue(self.cliente.leeTag(self.p + "Azul_RGB"))
                self.sb_R.setValue(self.cliente.leeTag(self.p + "Rojo_RGB"))
                self.sb_G.setValue(self.cliente.leeTag(self.p + "Verde_RGB"))
                self.h_slider.setValue(self.cliente.leeTag(self.p + "Intensidad_RGB"))
                self.timer.start(250)
                self.pb_led_rojo.setEnabled(True)
                self.pb_desconectar.setEnabled(True)
                self.pb_rgb.setEnabled(True)
        except Exception as e:
            self.error(e)

    def desconectar(self):
        if self.cliente is not None and not isinstance(self.cliente, str):
            self.cliente.desconecta()
            self.prompt.setText("Desconectado")
            self.cliente = None
            self.pb_conectar.setEnabled(True)
            self.pb_led_rojo.setEnabled(False)
            self.pb_desconectar.setEnabled(False)
            self.pb_rgb.setEnabled(False)
            self.finalizar()

    def chequear_led_rojo(self):
        try:
            estado = bool(self.cliente.leeTag(self.p + "LED_rojo"))
            if estado:
                self.pb_led_rojo.setText("Apagar LED")
                self.led_rojo.setPixmap(self.pix_led_rojo)
            else:
                self.pb_led_rojo.setText("Encender LED")
                self.led_rojo.setPixmap(self.pix_led_gris)
        except Exception as e:
            self.error(e)

    def led_rojo_toogle(self):
        try:
            estado = self.cliente.leeTag(self.p + "LED_rojo")
            if estado:
                    self.cliente.escribeTag(self.p + "LED_rojo", False)
                    self.pb_led_rojo.setText("Encender LED")
                    self.led_rojo.setPixmap(self.pix_led_gris)
            else:

                    self.cliente.escribeTag(self.p + "LED_rojo", True)
                    self.pb_led_rojo.setText("Apagar LED")
                    self.led_rojo.setPixmap(self.pix_led_rojo)
        except Exception as e:
            self.error(e)

    def check_pulsador(self):
        try:
            self.timer.stop()
            if self.cliente is not None and not isinstance(self.cliente, str):
                self.humedad_temperatura()
                self.check_potenciometro()
                estado = self.cliente.leeTag(self.p + "Pulsador_rojo")
                self.pb_pulsador.setChecked(estado)
            self.timer.start(250)
        except Exception as e:
            self.error(e)

    def humedad_temperatura(self):
        try:
            humedad = self.cliente.leeTag(self.p + "Humedad")/100
            temperatura = self.cliente.leeTag(self.p + "Temperatura")/100
            self.lbl_humedad.setText(f"{humedad:.2f} %")
            self.lbl_temperatura.setText(f"{temperatura:.2f} ºC")
            if humedad > self.lim_humedad.value() and temperatura > self.lim_temp.value():
                self.lbl_warning.setVisible(True)
            else:
                self.lbl_warning.setVisible(False)

        except Exception as e:
            self.error(e)

    def rgb_aplicar(self):
        try:
            self.cliente.escribeTag(self.p + "Azul_RGB", self.sb_B.value())
            self.cliente.escribeTag(self.p + "Rojo_RGB", self.sb_R.value())
            self.cliente.escribeTag(self.p + "Verde_RGB", self.sb_G.value())
            self.cliente.escribeTag(self.p + "Intensidad_RGB", self.h_slider.value())
        except Exception as e:
            self.error(e)

    def error(self, e):
        QMessageBox.warning(self, "Error", str(e))
        self.prompt.setText(str(e))
        self.timer.stop()

    def check_potenciometro(self):
        try:
            resistencia = self.cliente.leeTag(self.p + "Potenciometro")
            self.progressBar.setValue(resistencia)
            porcentaje = resistencia/4095*255
            self.effect.setOpacity(porcentaje/255)
            self.lbl_azul.setGraphicsEffect(self.effect)
            self.lbl_intensidad.setText(f"{porcentaje:.0f} / 255")
            self.cliente.escribeTag(self.p + "Intensidad_azul", int(porcentaje))
        except Exception as e:
            self.error(e)

    def iniciar(self):
        if self.cliente is not None and not isinstance(self.cliente, str):
            try:
                orden = "INSERT INTO ensayos (codigo, descripcion, origen, inicio) VALUES (%s, %s, %s, NOW())"
                if self.le_codigo.text().strip() == "":
                    raise ValueError("El codigo no puede estar vacio")
                datos = (self.le_codigo.text().strip(), self.le_descripcion.text().strip(), self.canal)
                self.cursor.execute(orden, datos)
                self.conexion.commit()
                self.pb_iniciar.setEnabled(False)
                self.lbl_errordb.setText("")
                self.lbl_activo.setText(f"Ensayo en curso: {self.le_codigo.text().strip()}|{self.canal}")
                self.le_codigo.setEnabled(False)
                self.le_descripcion.setEnabled(False)
                self.lim_humedad.setEnabled(False)
                self.lim_temp.setEnabled(False)
                self.pb_finalizar.setEnabled(True)
                self.db_timer.start(1000)

                self.cursor.execute(f"SELECT id FROM ensayos WHERE codigo = '{self.le_codigo.text()}' LIMIT 1")
                self.id = self.cursor.fetchone()[0]
            except ValueError as e:
                self.error(e)
                self.lbl_errordb.setText(str(e))
            except Exception as e:
                self.conexion.rollback()
                self.lbl_errordb.setText(str(e))
                self.error(e)
        else:
            self.lbl_errordb.setText("No hay una conexión activa")

    def finalizar(self):
        try:
            self.db_timer.stop()
            orden = "UPDATE ensayos SET fin = NOW() WHERE id = %s"
            datos = (self.id,)
            self.cursor.execute(orden, datos)
            self.conexion.commit()
            self.pb_iniciar.setEnabled(True)
            self.lim_humedad.setEnabled(True)
            self.lim_temp.setEnabled(True)
            self.pb_finalizar.setEnabled(False)
            self.le_codigo.setEnabled(True)
            self.le_descripcion.setEnabled(True)
            self.lbl_errordb.setText("")
            self.lbl_activo.setText("Sin ensayo activo")
            self.le_codigo.setText("")
            self.le_descripcion.setText("")
            self.mostrar()
        except Exception as e:
            self.conexion.rollback()
            self.lbl_errordb.setText(str(e))
            self.error(e)

    def registrar(self):
        try:
            humedad = self.cliente.leeTag(self.p + "Humedad")/100
            temperatura = self.cliente.leeTag(self.p + "Temperatura")/100
            orden = "INSERT INTO muestras (idEnsayo, instante, temperatura, humedad, potenciometro, intensidad, pulsador, ledRojo, rojoRGB, verdeRGB, azulRGB, intensidadRGB) VALUES (%s, NOW(), %s, %s, %s, %s ,%s, %s, %s, %s, %s, %s)"
            datos = (self.id, temperatura, humedad, self.cliente.leeTag(self.p + "Potenciometro"), self.cliente.leeTag(self.p + "Intensidad_azul"), self.cliente.leeTag(self.p + "Pulsador_rojo"), self.cliente.leeTag(self.p + "LED_rojo"), self.cliente.leeTag(self.p + "Rojo_RGB"), self.cliente.leeTag(self.p + "Verde_RGB"), self.cliente.leeTag(self.p + "Azul_RGB"), self.cliente.leeTag(self.p + "Intensidad_RGB"))
            self.cursor.execute(orden, datos)
            self.conexion.commit()
        except Exception as e:
            self.conexion.rollback()
            self.lbl_errordb.setText(str(e))
            self.error(e)
        try:
            humedad = self.cliente.leeTag(self.p + "Humedad")/100
            temperatura = self.cliente.leeTag(self.p + "Temperatura")/100
            if humedad >= self.lim_humedad.value() and not self.alarmaHum:
                orden = "INSERT INTO alarmas (idEnsayo, instante, descripcion) VALUES (%s, NOW(), %s)"
                datos = (self.id, f"Se ha excedido la humedad máxima ({self.lim_humedad.value()}%); H={humedad}%")
                self.cursor.execute(orden, datos)
                self.alarmaHum = 1
            if temperatura >= self.lim_temp.value() and not self.alarmaTemp:
                orden = "INSERT INTO alarmas (idEnsayo, instante, descripcion) VALUES (%s, NOW(), %s)"
                datos = (self.id, f"Se ha excedido la temperatura máxima ({self.lim_temp.value()} ºC); Tº={temperatura} ºC")
                self.cursor.execute(orden, datos)
                self.alarmaTemp = 1
            if humedad < self.lim_humedad.value() and self.alarmaHum:
                self.alarmaHum = 0
            if temperatura < self.lim_temp.value() and self.alarmaTemp:
                self.alarmaTemp = 0
            self.conexion.commit()
        except Exception as e:
            self.conexion.rollback()
            self.lbl_errordb.setText(str(e))
            self.error(e)

    def mostrar(self):
        try:
            s = self.le_mostrar.text()
            orden = f"SELECT id, codigo, descripcion, origen, inicio, fin FROM ensayos WHERE id LIKE '%{s}%' OR codigo LIKE '%{s}%' OR descripcion LIKE '%{s}%' OR origen LIKE '%{s}%' OR inicio LIKE '%{s}%' OR fin LIKE '%{s}%' ORDER BY inicio"
            self.cursor.execute(orden)
            resultados = self.cursor.fetchall()
            self.listWidget.clear()
            for resultado in resultados:
                if resultado[5] is None:
                    self.listWidget.addItem(f"{resultado[0]}|{resultado[1]}|{resultado[2]}|{resultado[3]}|{resultado[4]}|EN CURSO")
                else:
                    self.listWidget.addItem(f"{resultado[0]}|{resultado[1]}|{resultado[2]}|{resultado[3]}|{resultado[4]}|{resultado[5]}|FINALIZADO")
            self.lbl_numero.setText(f"Ensayos encontrados: {len(resultados)}")
        except Exception as e:
            self.conexion.rollback()
            self.lbl_errordb.setText(str(e))
            self.error(e)

    def currentItem(self):
        self.current = self.listWidget.currentItem().text().split("|")[1]
        self.currentID = self.listWidget.currentItem().text().split("|")[0]
        self.pb_eliminar_ensayo.setEnabled(True)
        self.pb_muestras.setEnabled(True)
        self.pb_alarmas.setEnabled(True)

    def eliminar_ensayo(self):
        try:

            orden = "SELECT fin FROM ensayos WHERE id = %s"
            datos = (self.currentID,)
            self.cursor.execute(orden, datos)
            resultado = self.cursor.fetchone()
            if resultado[0] is None:
                QMessageBox.warning(self, "Ensayo en curso", "No se puede eliminar ensayo en curso")
                return

            resultado = QMessageBox.question(self, f"Quieres eliminar {self.current}?", "Se borrarán todos sus datos.",QMessageBox.Yes, QMessageBox.No)
            if resultado == QMessageBox.Yes:
                orden = "DELETE FROM ensayos WHERE codigo = %s"
                datos = (self.current, )
                self.cursor.execute(orden, datos)
                self.conexion.commit()
                self.mostrar()
                self.current = None
                self.pb_eliminar_ensayo.setEnabled(False)
                self.pb_muestras.setEnabled(False)
                self.pb_alarmas.setEnabled(False)
        except Exception as e:
            self.conexion.rollback()
            self.lbl_errordb.setText(str(e))
            self.error(e)

    def muestras(self):
        try:
            orden = "SELECT instante, temperatura, humedad, potenciometro, intensidad, pulsador, ledRojo, rojoRGB, verdeRGB, azulRGB, intensidadRGB FROM muestras WHERE idEnsayo = %s ORDER BY instante"
            datos = (self.currentID, )
            self.cursor.execute(orden, datos)
            resultados = self.cursor.fetchall()
            self.currentData = resultados
            self.modelo.muestras(self.currentData)
            self.filtrar()

            self.lbl_ensayo.setText(f"Ensayo {self.currentID}")
            self.tableView.setColumnWidth(0, 120)
        except Exception as e:
            self.conexion.rollback()
            self.lbl_errordb.setText(str(e))
            self.error(e)

    def filtrar(self):
        if self.check_cambios.isChecked() and self.currentData:
            self.modelo.check(True)
            self.lbl_muestras.setText(f"{len(self.currentData)} muestras encontradas; {self.modelo.filas()} visibles")
        elif not self.check_cambios.isChecked() and self.currentData:
            self.modelo.check(False)
            self.lbl_muestras.setText(f"{len(self.currentData)} muestras encontradas; {len(self.currentData)} visibles")

    def alarmas(self):
        orden = "SELECT instante, descripcion FROM alarmas WHERE idEnsayo = %s"
        datos = (self.currentID,)
        self.cursor.execute(orden, datos)
        resultados = self.cursor.fetchall()
        alarmas = ""
        for resultado in resultados:
            alarmas = alarmas + f"{resultado[0]} - {resultado[1]}\n"
        if alarmas == "":
            alarmas = "No hay ninguna incidencia."
        QMessageBox.information(self, f"Alarmas del ensayo {self.current}", alarmas)

app = QApplication(sys.argv)
ventana = ventanaPrincipal()
ventana.show()
salida = app.exec()
ventana.desconectar()
ventana.conexion.close()
sys.exit(salida)