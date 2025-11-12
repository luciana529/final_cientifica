import sys
from PyQt6.QtWidgets import QApplication, QDialog
from database_manager import DatabaseManager
from diseño_ui import VentanaPrincipal,VentanaLogin

def main():
   
    db_manager = DatabaseManager()
    db_manager.configurar_e_cargar_datos_iniciales()

  
    app = QApplication(sys.argv)
    
   
    login_dialog = VentanaLogin()
    
    if login_dialog.exec() == QDialog.DialogCode.Accepted:
        main_window = VentanaPrincipal()
        main_window.show()
        sys.exit(app.exec())
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()