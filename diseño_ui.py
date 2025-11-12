
import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QDialog, QMessageBox, QTableWidgetItem, QHeaderView,
    QLineEdit 
)
from PyQt6 import uic
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont 
from database_manager import DatabaseManager 


RUTA_UI_PRINCIPAL = "Qt_designer/main_window.ui"
RUTA_UI_LOGIN = "Qt_designer/login_dialog.ui"
RUTA_UI_NUEVO_ALUMNO = "Qt_designer/nuevo_estudiante.ui" 



class DialogoNuevoAlumno(QDialog):
    """Diálogo para agregar un nuevo estudiante (nombre, apellido, email)."""
    def __init__(self, gestor_db, parent=None):
        super().__init__(parent)
        self.db = gestor_db # Instancia de GestorBaseDatos
        
        try:
            uic.loadUi(RUTA_UI_NUEVO_ALUMNO, self)
        except FileNotFoundError:
            QMessageBox.critical(None, "Error UI", f"No se encontró el archivo de UI: {RUTA_UI_NUEVO_ALUMNO}")
            self.close()
            return

        self.setWindowTitle("Inscribir Nuevo Alumno")
        self.aplicar_estilos_dialogo()

        # Verificar existencia de objetos
        objetos_requeridos = ['txt_nombre', 'txt_apellido', 'txt_email', 'btn_save_student']
        if not all(hasattr(self, name) for name in objetos_requeridos):
            QMessageBox.critical(self, "Error UI", "Faltan objetos clave en new_student_dialog.ui. Revise los objectName.")
            self.close()
            return
            
        self.btn_save_student.clicked.connect(self.guardar_alumno)

    def aplicar_estilos_dialogo(self):
        """Aplica estilos CSS al diálogo de nuevo alumno."""
        self.setStyleSheet("""
            QDialog {
                background-color: #f0f4f7;
            }
            QLabel {
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 13pt;
                color: #2c3e50;
            }
            QLabel#label_dialog_title { 
                font-size: 20pt;
                font-weight: bold;
                color: #1f3a93; 
                padding-bottom: 15px;
            }
            QLineEdit {
                padding: 10px;
                border: 1px solid #d1d9e6;
                border-radius: 8px;
                font-size: 11pt;
                background-color: #ffffff;
                color: #333333;
            }
            QPushButton#btn_save_student {
                background-color: #3498db; 
                color: white;
                padding: 12px;
                border: none;
                border-radius: 8px;
                font-size: 13pt;
                font-weight: bold;
                margin-top: 20px;
            }
            QPushButton#btn_save_student:hover {
                background-color: #2980b9;
            }
        """)

    def guardar_alumno(self):
        """Recoge los datos e intenta guardar el nuevo estudiante."""
        nombre = self.txt_nombre.text().strip()
        apellido = self.txt_apellido.text().strip()
        email = self.txt_email.text().strip()

        if not nombre or not apellido or not email:
            QMessageBox.warning(self, "Advertencia", "Todos los campos son obligatorios.")
            return

        try:
            
            self.db.agregar_nuevo_estudiante(nombre, apellido, email)
            QMessageBox.information(self, "Éxito", f"¡Alumno {nombre} {apellido} guardado con éxito!")
            self.accept() 
        except ValueError as e:
            QMessageBox.critical(self, "Error de Duplicado", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error de Base de Datos", f"No se pudo guardar el estudiante: {e}")



class VentanaLogin(QDialog):
    """Ventana de inicio de sesión."""
    def __init__(self, parent=None):
        super().__init__(parent)
        try:
            uic.loadUi(RUTA_UI_LOGIN, self)
        except FileNotFoundError:
            QMessageBox.critical(None, "Error UI", f"No se encontró el archivo de UI: {RUTA_UI_LOGIN}")
            sys.exit(1)

        self.setWindowTitle("Sistema Académico - Iniciar Sesión")
        self.aplicar_estilos_login()

        objetos_requeridos = ['txt_username', 'txt_password', 'btn_login', 'label_title']
        if not all(hasattr(self, name) for name in objetos_requeridos):
            QMessageBox.critical(self, "Error UI", "Faltan objetos clave en login_dialog.ui.")
            sys.exit(1)
        
        self.txt_username.setText("admin") 
        self.txt_password.setText("1234") 
        self.txt_password.setEchoMode(QLineEdit.EchoMode.Password) 
        self.btn_login.clicked.connect(self.verificar_login)

    def aplicar_estilos_login(self):
        """Aplica estilos CSS modernos a la ventana de login."""
        self.setStyleSheet("""
            /* Fondo principal de la ventana */
            QDialog {
                background-color: #e9eff6; 
            }
            
            /* Títulos y Etiquetas */
            QLabel {
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 13pt;
                color: #2c3e50; 
            }
            
            /* Título principal del Login */
            QLabel#label_title { 
                font-size: 24pt;
                font-weight: bold;
                color: #1f3a93; 
                padding-bottom: 20px;
            }
            
            /* Campos de Texto (LineEdit) y ComboBox */
            QLineEdit {
                padding: 10px;
                border: 1px solid #c0c0c0;
                border-radius: 8px; 
                font-size: 11pt;
                background-color: #ffffff; 
                color: #333333; 
            }
            
            /* Botón de Login (Estilo moderno y redondeado) */
            QPushButton#btn_login {
                background-color: #2ecc71; 
                color: white;
                padding: 12px;
                border: none;
                border-radius: 8px; 
                font-size: 13pt;
                font-weight: bold;
                margin-top: 20px;
                transition: background-color 0.3s;
            }
            QPushButton#btn_login:hover {
                background-color: #27ae60; 
            }
        """)
        if hasattr(self, 'label_title'):
             self.label_title.setFont(QFont('Segoe UI', 24, QFont.Weight.Bold))


    def verificar_login(self):
        """Verifica las credenciales de inicio de sesión."""
        usuario = self.txt_username.text()
        clave = self.txt_password.text()

        if usuario == "admin" and clave == "1234":
            self.accept()
        else:
            QMessageBox.critical(self, "Error de Ingreso", "Usuario o contraseña incorrectos.")

class VentanaPrincipal(QMainWindow):
    
    def __init__(self):
        super().__init__()
        
        self.db = DatabaseManager() 
        
        try:
            uic.loadUi(RUTA_UI_PRINCIPAL, self)
        except FileNotFoundError:
            QMessageBox.critical(None, "Error UI", f"No se encontró el archivo de UI: {RUTA_UI_PRINCIPAL}")
            sys.exit(1)
            
        self.setWindowTitle("Sistema de Inscripción Académica")
        self.setMinimumSize(1000, 700) 

        objetos_requeridos = [
            'table_enrollments', 'btn_enroll', 'btn_clear_filters', 
            'combo_student', 'combo_course', 'txt_filter_student', 
            'txt_filter_course', 'control_panel', 'data_view_widget', 
            'btn_new_student' 
        ]
        if not all(hasattr(self, name) for name in objetos_requeridos):
             missing = ", ".join([name for name in objetos_requeridos if not hasattr(self, name)])
             QMessageBox.critical(self, "Error UI", 
                 f"Faltan uno o más objetos clave en main_window.ui. Faltan: {missing}"
             )
             sys.exit(1)
             
        self.aplicar_estilos_principal()
        self.configurar_tabla()
        self.configurar_conexiones()
        
        try:
            self.cargar_alumnos_y_cursos()
            self.cargar_datos()
        except Exception as e:
            QMessageBox.critical(self, "Error de DB al Iniciar", f"Fallo al cargar datos iniciales. Error: {e}")
            sys.exit(1) 


    def aplicar_estilos_principal(self):
        """Aplica estilos CSS modernos a la ventana principal."""
        self.setStyleSheet("""
            /* Estilos de la versión anterior (corregidos y modernizados) */
            QMainWindow {
                background-color: #f0f4f7; 
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 10pt;
                color: #2c3e50;
            }
            QWidget#control_panel {
                background-color: #ffffff; 
                border-radius: 12px;
                box-shadow: 4px 0px 8px rgba(0,0,0,0.05); 
                padding: 15px;
            }
            QLabel { color: #2c3e50; margin-bottom: 2px; }
            QLabel#label_panel_title { 
                font-size: 18pt; font-weight: bold; color: #1f3a93; padding-bottom: 10px;
                border-bottom: 2px solid #e0e0e0; margin-bottom: 20px;
            }
            QLabel#label_assign_title, QLabel#label_filter_title { 
                font-size: 14pt; font-weight: bold; color: #5d75a8; margin-top: 15px; margin-bottom: 10px;
            }

            QLineEdit, QComboBox {
                padding: 10px; border: 1px solid #d1d9e6; border-radius: 8px; font-size: 10pt;
                background-color: #ffffff; color: #333333;
            }
            QComboBox::drop-down { border: 0px; }

            QPushButton#btn_enroll {
                background-color: #2ecc71; color: white; padding: 12px; border: none; border-radius: 8px; 
                font-size: 11pt; font-weight: bold; margin-top: 15px;
            }
            QPushButton#btn_enroll:hover { background-color: #27ae60; }
            
            QPushButton#btn_clear_filters { 
                background-color: #e74c3c; color: white; padding: 12px; border: none; border-radius: 8px; 
                font-size: 11pt; font-weight: bold; margin-top: 10px;
            }
            QPushButton#btn_clear_filters:hover { background-color: #c0392b; }

            /* Botón Nuevo Alumno */
            QPushButton#btn_new_student { 
                background-color: #3498db; color: white; padding: 12px; border: none; border-radius: 8px; 
                font-size: 11pt; font-weight: bold; margin-top: 10px;
            }
            QPushButton#btn_new_student:hover { background-color: #2980b9; }

            /* Tabla de Inscripciones */
            QTableWidget {
                background-color: #ffffff; border: 1px solid #d1d9e6; border-radius: 12px; 
                gridline-color: #e0e0e0; selection-background-color: #b0c4de; selection-color: #333;
                font-size: 10pt; color: #333333; 
            }
            QTableWidget::item {
                padding: 8px; text-align: center; border-bottom: 1px solid #f0f0f0; color: #333333; 
            }
            
            /* Encabezado de la Tabla */
            QHeaderView::section {
                background-color: #34495e; color: white; padding: 10px; border: none;
                border-bottom: 3px solid #1f3a93; font-weight: bold; font-size: 10pt; text-align: center;
            }
            QHeaderView { border-radius: 12px 12px 0 0; }
            
            QLabel#label_table_title { 
                font-size: 18pt; font-weight: bold; color: #2c3e50; margin-bottom: 15px; padding-left: 10px;
            }
        """)

    def configurar_tabla(self):
        """Configura las propiedades iniciales de la tabla."""
        self.table_enrollments.setColumnCount(5)
        self.table_enrollments.setHorizontalHeaderLabels(["ID Insc.", "Nombre Estudiante", "Apellido", "Curso", "Código"])
        self.table_enrollments.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        for i in range(self.table_enrollments.columnCount()):
            self.table_enrollments.horizontalHeaderItem(i).setTextAlignment(Qt.AlignmentFlag.AlignCenter)

    def configurar_conexiones(self):
        """Conecta los botones y campos de entrada a sus métodos."""
       
        self.btn_enroll.clicked.connect(self.asignar_curso)
        self.btn_clear_filters.clicked.connect(self.limpiar_filtros)
        
        self.txt_filter_student.textChanged.connect(self.aplicar_filtro)
        self.txt_filter_course.textChanged.connect(self.aplicar_filtro)
        
        self.btn_new_student.clicked.connect(self.mostrar_dialogo_nuevo_alumno)
        
    def mostrar_dialogo_nuevo_alumno(self):
        """Muestra el diálogo para agregar un nuevo estudiante."""
        # Clase renombrada: DialogoNuevoAlumno
        dialogo = DialogoNuevoAlumno(self.db, self)
        
        if dialogo.exec() == QDialog.DialogCode.Accepted:
            self.cargar_alumnos_y_cursos()
            QMessageBox.information(self, "Refrescado", "Lista de estudiantes actualizada.")


    def cargar_alumnos_y_cursos(self):
        """Carga los datos de estudiantes y cursos desde la DB para los ComboBox."""
        
        self.combo_student.clear()
        self.combo_course.clear()
        
        
        estudiantes = self.db.obtener_estudiantes()
        self.datos_estudiantes = {f"{s[1]} {s[2]}": s[0] for s in estudiantes}
        self.combo_student.addItems(self.datos_estudiantes.keys())

      
        cursos = self.db.obtener_cursos()
        self.datos_cursos = {f"{c[1]} ({c[2]})": c[0] for c in cursos}
        self.combo_course.addItems(self.datos_cursos.keys())


    def cargar_datos(self, filtro_estudiante="", filtro_curso=""):
        """Carga y muestra todas las inscripciones en la tabla, aplicando filtros."""
        self.table_enrollments.setRowCount(0)
        
        try:
            
            resultados = self.db.obtener_inscripciones(filtro_estudiante, filtro_curso)

            self.table_enrollments.setRowCount(len(resultados))
            for fila_idx, datos_fila in enumerate(resultados):
                for col_idx, item in enumerate(datos_fila):
                    celda = QTableWidgetItem(str(item))
                    celda.setTextAlignment(Qt.AlignmentFlag.AlignCenter) 
                    self.table_enrollments.setItem(fila_idx, col_idx, celda)

        except Exception as e:
            QMessageBox.critical(self, "Error de Base de Datos", f"No se pudo cargar la información: {e}")

    def aplicar_filtro(self):
        """Recoge los valores de los campos de filtro y actualiza la tabla."""
        filtro_e = self.txt_filter_student.text().strip()
        filtro_c = self.txt_filter_course.text().strip()
        self.cargar_datos(filtro_e, filtro_c)

    def limpiar_filtros(self):
        """Limpia los campos de filtro y recarga todos los datos."""
        self.txt_filter_student.clear()
        self.txt_filter_course.clear()
        self.cargar_datos()

    def asignar_curso(self):
        """Asigna el curso seleccionado al estudiante seleccionado."""
        nombre_estudiante_sel = self.combo_student.currentText()
        clave_curso_sel = self.combo_course.currentText()
        
        if not nombre_estudiante_sel or not clave_curso_sel:
            QMessageBox.warning(self, "Advertencia", "Debe seleccionar un estudiante y un curso.")
            return

        id_estudiante = self.datos_estudiantes.get(nombre_estudiante_sel)
        id_curso = self.datos_cursos.get(clave_curso_sel)
        
        if id_estudiante is None or id_curso is None:
             QMessageBox.critical(self, "Error Interno", "No se encontró el ID del estudiante o curso. Recargue la aplicación.")
             return

        try:
           
            self.db.inscribir_estudiante(id_estudiante, id_curso)
            
            QMessageBox.information(self, "Éxito", 
                f"El estudiante {nombre_estudiante_sel} ha sido inscripto en {clave_curso_sel}."
            )
            
            self.cargar_datos() 
            
        except ValueError as e: 
            QMessageBox.warning(self, "Advertencia", 
                f"El estudiante ya está inscripto en el curso seleccionado. ({e})"
            )
        except Exception as e:
            QMessageBox.critical(self, "Error de Base de Datos", f"Error al inscribir: {e}")