import sqlite3
import os

class DatabaseManager:
    """Clase para gestionar la conexión y operaciones con la base de datos SQLite."""
    
    def __init__(self, nombre_db="gestion_academica.db"):
        self.nombre_db = nombre_db
        self.conexion = None
        self.cursor = None

    def conectar(self):
        """Establece la conexión con la base de datos."""
        try:
            self.conexion = sqlite3.connect(self.nombre_db)
            self.cursor = self.conexion.cursor()
        except sqlite3.Error as e:
            print(f"Error al conectar a la base de datos: {e}")

    def desconectar(self):
        """Cierra la conexión con la base de datos."""
        if self.conexion:
            self.conexion.close()

    def ejecutar_consulta(self, consulta, parametros=()):
        """Ejecuta una consulta SQL y retorna los resultados (si aplica)."""
        self.conectar()
        try:
            self.cursor.execute(consulta, parametros)
            self.conexion.commit()
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            # En caso de error, no hacer commit y mostrar el error
            self.conexion.rollback() 
            raise e
        finally:
            self.desconectar()
            
    def configurar_e_cargar_datos_iniciales(self):
        """Crea las tablas si no existen y carga datos de prueba."""
        
        
        consultas = [
            """
            CREATE TABLE IF NOT EXISTS Estudiantes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                apellido TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS Cursos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                codigo TEXT UNIQUE NOT NULL
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS Matriculas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                estudiante_id INTEGER NOT NULL,
                curso_id INTEGER NOT NULL,
                FOREIGN KEY (estudiante_id) REFERENCES Estudiantes(id),
                FOREIGN KEY (curso_id) REFERENCES Cursos(id),
                UNIQUE (estudiante_id, curso_id)
            );
            """
        ]

        try:
            for consulta in consultas:
                self.ejecutar_consulta(consulta)
            
            # Insertar datos de prueba si no hay
            if not self.obtener_estudiantes():
                self.agregar_nuevo_estudiante("Ana", "García", "ana@ejemplo.com")
                self.agregar_nuevo_estudiante("Juan", "Pérez", "juan@ejemplo.com")
            
            if not self.obtener_cursos():
                self.ejecutar_consulta("INSERT INTO Cursos (nombre, codigo) VALUES (?, ?)", ("Programación Inicial", "PA101"))
                self.ejecutar_consulta("INSERT INTO Cursos (nombre, codigo) VALUES (?, ?)", ("Bases de Datos", "BD202"))
            
            if not self.obtener_inscripciones():
                 # Obtener IDs de Ana y PA101/BD202
                 id_ana = self.ejecutar_consulta("SELECT id FROM Estudiantes WHERE email=?", ("ana@ejemplo.com",))[0][0]
                 id_pa101 = self.ejecutar_consulta("SELECT id FROM Cursos WHERE codigo=?", ("PA101",))[0][0]
                 id_bd202 = self.ejecutar_consulta("SELECT id FROM Cursos WHERE codigo=?", ("BD202",))[0][0]
                 
                 self.inscribir_estudiante(id_ana, id_pa101)
                 self.inscribir_estudiante(id_ana, id_bd202)
                 
        except Exception as e:
            print(f"Error al configurar o cargar datos iniciales: {e}")


    def obtener_estudiantes(self):
        """Retorna la lista de todos los estudiantes."""
        consulta = "SELECT id, nombre, apellido, email FROM Estudiantes ORDER BY apellido, nombre"
        return self.ejecutar_consulta(consulta)

    def obtener_cursos(self):
        """Retorna la lista de todos los cursos."""
        consulta = "SELECT id, nombre, codigo FROM Cursos ORDER BY nombre"
        return self.ejecutar_consulta(consulta)

    def inscribir_estudiante(self, id_estudiante, id_curso):
        """Registra una nueva matrícula o lanza error si ya existe."""
        try:
            consulta = "INSERT INTO Matriculas (estudiante_id, curso_id) VALUES (?, ?)"
            self.ejecutar_consulta(consulta, (id_estudiante, id_curso))
        except sqlite3.IntegrityError:
             raise ValueError("Matrícula duplicada. El estudiante ya está inscripto en este curso.")
    
    def agregar_nuevo_estudiante(self, nombre, apellido, email):
        """Agrega un nuevo estudiante a la base de datos."""
        try:
            consulta = "INSERT INTO Estudiantes (nombre, apellido, email) VALUES (?, ?, ?)"
            self.ejecutar_consulta(consulta, (nombre, apellido, email))
        except sqlite3.IntegrityError:
             raise ValueError("El email ya se encuentra registrado. Use uno diferente.")

    def obtener_inscripciones(self, filtro_estudiante="", filtro_curso=""):
        """
        Retorna las inscripciones, aplicando filtros por nombre/apellido de estudiante 
        o nombre/código de curso.
        """
        consulta = """
        SELECT
            M.id, 
            E.nombre, 
            E.apellido, 
            C.nombre, 
            C.codigo
        FROM Matriculas M
        JOIN Estudiantes E ON M.estudiante_id = E.id
        JOIN Cursos C ON M.curso_id = C.id
        WHERE 1=1 
        """
        parametros = []
        
        
        if filtro_estudiante:
            consulta += " AND (E.nombre LIKE ? OR E.apellido LIKE ?) "
            # Usamos %{filtro}% para que busque el texto en cualquier parte del campo.
            patron_filtro = f"%{filtro_estudiante}%"
            parametros.extend([patron_filtro, patron_filtro])

        
        if filtro_curso:
            consulta += " AND (C.nombre LIKE ? OR C.codigo LIKE ?) "
            patron_filtro = f"%{filtro_curso}%"
            parametros.extend([patron_filtro, patron_filtro])
        
        consulta += " ORDER BY M.id DESC"

        return self.ejecutar_consulta(consulta, tuple(parametros))