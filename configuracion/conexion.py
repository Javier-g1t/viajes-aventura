import pymysql

class Conexion:
    def __init__(self):
        self.host = "127.0.0.1"
        self.usuario = "root"
        self.password = ""
        self.db = "Viajes_Aventura_db"
        self.port = 3306


    def conectar(self):
        conexion = pymysql.connect(
            host = self.host,
            user = self.usuario,
            password = self.password,
            database = self.db,
            port = self.port
        )

        return conexion
