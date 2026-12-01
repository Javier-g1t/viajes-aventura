import pymysql
from configuracion.conexion import Conexion



class PermisoRepositorio:
    def __init__(self, db=None):
        self.db = Conexion()

    # --------- GUARDA PERMISO

    def guardar_permiso(self, permiso):
        if not permiso._nombre_permiso:
            raise ValueError('El nombre es necesario para crear un permiso.')

        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            sql = '''
                INSERT INTO permisos (
                    nombre_permiso,
                    descripcion_permiso
                )
                VALUES (%s, %s)
            '''

            cursor.execute(
                sql,
                (
                    permiso._nombre_permiso,
                    permiso._descripcion_permiso
                )
            )

            permiso._id_permiso = cursor.lastrowid
            conexion.commit()
            return permiso

        except pymysql.Error as error:
            print(f'Error al guardar permiso: {error}')
            return None

        finally:
            if conexion:
                conexion.close()

    # --------- ELIMINA PERMISO

    def eliminar_permiso(self, _id_permiso):
        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            sql = '''
                DELETE FROM permisos
                WHERE id_permiso = %s
            '''

            resultado = cursor.execute(sql, (_id_permiso,))
            conexion.commit()
            return resultado

        except pymysql.Error as error:
            print(f'Error al eliminar el permiso: {error}')
            return None

        finally:
            if conexion:
                conexion.close()

    # --------- BUSCA PERMISOS POR ROL

    def buscar_permisos_por_rol(self, _id_rol):
        from modelos.permiso import Permiso
        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            sql = '''
                SELECT
                    p.id_permiso,
                    p.nombre_permiso,
                    p.descripcion_permiso
                FROM permisos p
                INNER JOIN rol_permiso rp
                    ON p.id_permiso = rp.id_permiso
                WHERE rp.id_rol = %s
            '''

            cursor.execute(sql, (_id_rol,))
            filas = cursor.fetchall()

            return [
                Permiso(
                    _id_permiso=fila[0],
                    _nombre_permiso=fila[1],
                    _descripcion_permiso=fila[2]
                )
                for fila in filas
            ]

        except pymysql.Error as error:
            print(f'Error al buscar permisos: {error}')
            return []

        finally:
            if conexion:
                conexion.close()

    # --------- BUSCA PERMISO POR NOMBRE

    def buscar_permiso_por_nombre(self, _nombre_permiso):
        from modelos.permiso import Permiso
        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            sql = '''
                SELECT id_permiso, nombre_permiso, descripcion_permiso
                FROM permisos
                WHERE nombre_permiso = %s
            '''
            cursor.execute(sql, (_nombre_permiso,))
            fila = cursor.fetchone()

            if fila is None:
                return None

            return Permiso(
                _id_permiso=fila[0],
                _nombre_permiso=fila[1],
                _descripcion_permiso=fila[2]
            )

        except pymysql.Error as error:
            print(f'Error al buscar permiso: {error}')
            return None

        finally:
            if conexion:
                conexion.close()

    # --------- LISTAR TODOS LOS PERMISOS

    def listar_permisos(self):
        from modelos.permiso import Permiso
        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            sql = '''
                SELECT id_permiso, 
                nombre_permiso, 
                descripcion_permiso
                FROM permisos
                ORDER BY nombre_permiso
            '''
            cursor.execute(sql)
            filas = cursor.fetchall()

            return [
                Permiso(
                    _id_permiso=fila[0],
                    _nombre_permiso=fila[1],
                    _descripcion_permiso=fila[2]
                )
                for fila in filas
            ]

        except pymysql.Error as error:
            print(f'Error al listar permisos: {error}')
            return []

        finally:
            if conexion:
                conexion.close()