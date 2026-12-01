import pymysql
from configuracion.conexion import Conexion
from repositorios.permiso_repositorio import PermisoRepositorio


class RolRepositorio:
    def __init__(self):
        self.db = Conexion()
        self.permiso_repositorio = PermisoRepositorio()

    # --------- ARMA UN ROL A PARTIR DE UNA FILA

    def _fila_a_rol(self, fila):
        from modelos.rol import Rol
        rol = Rol(
            _id_rol=fila[0],
            _nombre_rol=fila[1],
            _descripcion_rol=fila[2]
        )

        rol._permisos = self.permiso_repositorio.buscar_permisos_por_rol(
            rol._id_rol
        )
        return rol

    # --------- GUARDA ROL

    def guardar_rol(self, rol):
        if not rol._nombre_rol:
            raise ValueError('El nombre es necesario para crear un rol')
        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()
            sql = '''INSERT INTO roles(
                        nombre_rol,
                        descripcion_rol
                    )
                    VALUES (%s,%s)
            '''
            cursor.execute(
                sql, 
                (
                    rol._nombre_rol, 
                    rol._descripcion_rol
                )
            )

            rol._id_rol = cursor.lastrowid
            conexion.commit()
            return rol
        
        except pymysql.Error as error:
            print(f'Error al guardar rol: {error}')
            return None
        
        finally:
            if conexion:
                conexion.close()

    # --------- ELIMINA ROL

    def eliminar_rol(self,_id_rol):
        #Solo ocupado si se realiza un insert por equivocacion
        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            sql = ''' 
                DELETE FROM roles 
                WHERE id_rol = %s
            '''
            resultado = cursor.execute(
                sql, 
                (_id_rol,)
            )

            conexion.commit()
            return resultado
        
        except pymysql.Error as error:
            print(f'Error al eliminar el rol: {error}')
            return None
        
        finally:
            if conexion:
                conexion.close()

    # --------- BUSCAR ROL POR USUARIO

    def buscar_roles_por_usuario(self, _id_usuario):
        from modelos.rol import Rol
        Conexion = None

        try:
            Conexion = self.db.conectar()
            cursor = Conexion.cursor()

            sql = """
            SELECT
                r.id_rol,
                r.nombre_rol,
                r.descripcion_rol
            FROM roles r
            INNER JOIN usuario_rol ur
                ON r.id_rol = ur.id_rol
            WHERE ur.id_usuario = %s

                """
            cursor.execute(
                sql,
                (_id_usuario,)
            )

            filas = cursor.fetchall()
            _roles = []

            for fila in filas:
                rol = Rol(
                    _id_rol=fila[0],
                    _nombre_rol=fila[1],
                    _descripcion_rol=fila[2]
                )

                rol._permisos = self.permiso_repositorio.buscar_permisos_por_rol(rol._id_rol)
                _roles.append(rol)
            return _roles

        except pymysql.Error as error:
            print(f"Error al buscar roles: {error}")
            return []
        
        finally:
            if Conexion:
                Conexion.close()

    # --------- BUSCAR ROL POR NOMBRE

    def buscar_rol_por_nombre(self, _nombre_rol):
        from modelos.rol import Rol
        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            sql = '''
                SELECT
                    id_rol,
                    nombre_rol,
                    descripcion_rol
                FROM roles
                WHERE nombre_rol = %s
            '''

            cursor.execute(
                sql,
                (_nombre_rol,)
            )

            fila = cursor.fetchone()

            if fila is None:
                return None

            rol = Rol(
                _id_rol=fila[0],
                _nombre_rol=fila[1],
                _descripcion_rol=fila[2]
            )

            rol._permisos = (
                self.permiso_repositorio.buscar_permisos_por_rol(
                    rol._id_rol
                )
            )
            return rol

        except pymysql.Error as error:
            print(
                f"Error al buscar rol por nombre: {error}"
            )
            return None

        finally:
            if conexion:
                conexion.close()

    # --------- LISTAR TODOS LOS ROLES

    def listar_roles(self):
        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            sql = '''
                SELECT id_rol, nombre_rol, descripcion_rol
                FROM roles
                ORDER BY nombre_rol
            '''
            cursor.execute(sql)
            filas = cursor.fetchall()

            return [self._fila_a_rol(fila) for fila in filas]

        except pymysql.Error as error:
            print(f'Error al listar roles: {error}')
            return []

        finally:
            if conexion:
                conexion.close()

    # --------- ASIGNAR PERMISO

    def asignar_permiso_a_rol(self, _id_rol, _id_permiso):
        conexion = None
        
        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()
        
            sql = """
            INSERT INTO rol_permiso (
                id_rol,
                id_permiso
            )
                
            VALUES (%s,%s)
        
            """
            resultado = cursor.execute(
                sql,
                (
                    _id_rol,
                    _id_permiso 
                )
            )

            conexion.commit()
            return resultado

        except pymysql.Error as error:
            print(f"Error al asignar permisos al rol: {error}")
            return None
                
        finally:
            if conexion:
                conexion.close()

    # --------- REVOCA PERMISO
    
    def revocar_permiso_de_rol(self, _id_rol, _id_permiso):
        # revocar_permiso_de_rol() se usa para quitarle un permiso especifico a un rol,
        # sin borrar ni el rol ni el permiso del sistema.
        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            sql = """
                DELETE FROM rol_permiso
                WHERE id_rol = %s
                AND id_permiso = %s
            """

            resultado = cursor.execute(
                sql,
                (
                    _id_rol,
                    _id_permiso

                )
            )

            conexion.commit()
            return resultado
    
        except pymysql.Error as error:
            print(f"Error al revocar permisos al rol: {error}")
            return None
                        
        finally:
            if conexion:
                conexion.close()


       