import pymysql      
from configuracion.conexion import Conexion
from repositorios.rol_repositorio import RolRepositorio


class UsuarioRepositorio:
    def __init__(self):
        from modelos.usuario import Usuario
        self.db = Conexion()
        self.rol_repositorio = RolRepositorio()

    # --------- GUARDA USUARIO

    def guardar_usuario(self, usuario):
        if not usuario._nombre_usuario:
            raise ValueError('El nombre es necesario para crear el usuario')
        
        Conexion = None

        try:
            Conexion = self.db.conectar()
            cursor = Conexion.cursor()

            sql = '''
                INSERT INTO usuarios(
                nombre_usuario,
                contrasena_hash,
                salt,
                intentos_fallidos,
                ultimo_acceso,
                bloqueado
                )
                VALUES (%s, %s, %s, %s, %s, %s)
            '''

            cursor.execute(
                sql, (
                    usuario._nombre_usuario,
                    usuario._contrasena_hash,
                    usuario._salt,
                    usuario._intentos_fallidos,
                    usuario._ultimo_acceso,
                    usuario._bloqueado
                )
            )

            usuario._id_usuario = cursor.lastrowid
            Conexion.commit()
            return True

        except pymysql.Error as error:
            print(f'Error al guardar usuario: {error}')
            return False

        finally:
            if Conexion:
                Conexion.close()

    # --------- ARMA UN USUARIO A PARTIR DE UNA FILA

    def _fila_a_usuario(self, fila):
        from modelos.usuario import Usuario

        usuario = Usuario(
            _id_usuario = fila[0],
            _nombre_usuario = fila[1],
            _contrasena_hash = fila[2],
            _salt = fila[3],
            _intentos_fallidos = fila[4],
            _ultimo_acceso = fila[5],
            _bloqueado = bool(fila[6])
        )

        usuario._roles = self.rol_repositorio.buscar_roles_por_usuario(
            usuario._id_usuario
        )
        return usuario

    # --------- ACTUALIZAR USUARIO

    def actualizar_usuario(self, usuario):

        if not usuario._nombre_usuario:
            raise ValueError('El nombre es obligatorio')
        
        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            sql = ''' 
                UPDATE usuarios 
                SET 
                    nombre_usuario = %s, 
                    contrasena_hash = %s,
                    salt = %s,
                    intentos_fallidos = %s,
                    ultimo_acceso = %s,
                    bloqueado = %s
                WHERE id_usuario = %s
            '''
    
            cursor.execute(
                sql, 
                (
                    usuario._nombre_usuario,
                    usuario._contrasena_hash,
                    usuario._salt,
                    usuario._intentos_fallidos,
                    usuario._ultimo_acceso,
                    usuario._bloqueado,
                    usuario._id_usuario
                )
            )
            
            conexion.commit()

            return True
        
        except pymysql.Error as error:
            print(f'Error al actualizar el usuario: {error}')
            return False
        
        finally:
            if conexion:
                conexion.close()

    # --------- BUSCAR POR ID

    def buscar_usuario_por_id(self, _id_usuario):
        from modelos.usuario import Usuario
        Conexion = None

        try:
            Conexion = self.db.conectar()
            cursor = Conexion.cursor()

            sql = '''
                SELECT
                id_usuario,
                nombre_usuario,
                contrasena_hash,
                salt,
                intentos_fallidos,
                ultimo_acceso,
                bloqueado
                FROM usuarios
                WHERE id_usuario = %s
            '''

            cursor.execute(
                sql,
                (_id_usuario,)
            )

            fila = cursor.fetchone()

            if fila is None:
                return None

            usuario = Usuario(
                _id_usuario = fila[0],
                _nombre_usuario = fila[1],
                _contrasena_hash = fila[2],
                _salt = fila[3],
                _intentos_fallidos = fila[4],
                _ultimo_acceso = fila[5],
                _bloqueado = fila[6]
            )

            usuario._roles = self.rol_repositorio.buscar_roles_por_usuario(usuario._id_usuario)

            return usuario

        except pymysql.Error as error:
            print(f'Error al buscar el usuario: {error}')
            return None

        finally:
            if Conexion:
                Conexion.close()

    # --------- BUSCAR POR NOMBRE

    def buscar_usuario_por_nombre(self, _nombre_usuario):
        from modelos.usuario import Usuario
        Conexion = None
        
        try:
            Conexion = self.db.conectar()
            cursor = Conexion.cursor()
            sql = '''
                SELECT
                id_usuario,
                nombre_usuario,
                contrasena_hash,
                salt,
                intentos_fallidos,
                ultimo_acceso,
                bloqueado
                FROM usuarios
                WHERE nombre_usuario = %s
            '''

            cursor.execute(
                sql,
                (_nombre_usuario,)
            )
            
            fila = cursor.fetchone()
            
            if fila is None:
                return None
            
            usuario = Usuario(
                _id_usuario = fila[0],
                _nombre_usuario = fila[1],
                _contrasena_hash = fila[2],
                _salt = fila[3],
                _intentos_fallidos = fila[4],
                _ultimo_acceso = fila[5],
                _bloqueado = fila[6]
            )
            
            usuario._roles = self.rol_repositorio.buscar_roles_por_usuario(usuario._id_usuario)
            
            return usuario
        
        except pymysql.Error as error:
            print(f'Error al buscar el usuario: {error}')
            return None

        finally:
            if Conexion:
                Conexion.close()

    # --------- LISTAR TODOS LOS USUARIOS

    def listar_usuarios(self):
        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            sql = '''
                SELECT
                    id_usuario,
                    nombre_usuario,
                    contrasena_hash,
                    salt,
                    intentos_fallidos,
                    ultimo_acceso,
                    bloqueado
                FROM usuarios
                ORDER BY nombre_usuario
            '''

            cursor.execute(sql)
            filas = cursor.fetchall()

            return [self._fila_a_usuario(fila) for fila in filas]

        except pymysql.Error as error:
            print(f'Error al listar usuarios: {error}')
            return []

        finally:
            if conexion:
                conexion.close()

    # --------- ACTUALIZA CONTRASENA EN DB 

    def actualizar_contrasena(self,Usuario):
        
        Conexion = None
            
        try:
            Conexion = self.db.conectar()
            cursor = Conexion.cursor()
            sql = '''
                UPDATE usuarios
                SET contrasena_hash = %s,
                    salt = %s,
                    intentos_fallidos = %s
                WHERE id_usuario = %s
            '''
            cursor.execute(
                sql, (
                    Usuario._contrasena_hash,
                    Usuario._salt,
                    Usuario._intentos_fallidos,
                    Usuario._id_usuario
                )
            )
            Conexion.commit()
            return cursor.rowcount > 0  #entrega true si se actualizo realmente
            
        except pymysql.Error as error:
            print(f'Error al buscar el usuario: {error}')
            return None

        finally:
            if Conexion:
                Conexion.close()

    # --------- ASIGNA ROL 

    def asignar_rol_a_usuario(self, _id_usuario, _id_rol):
        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()
            sql = '''
                INSERT INTO usuario_rol (
                    id_usuario,
                    id_rol
                )
                VALUES (%s, %s)
            '''

            resultado = cursor.execute(
                sql,
                (
                    _id_usuario,
                    _id_rol
                )
            )

            conexion.commit()
            return resultado

        except pymysql.Error as error:
            print(
                f'Error al asignar rol al usuario: {error}'
            )
            return None

        finally:
            if conexion:
                conexion.close()

    # --------- REVOCA ROL
    
    def revocar_rol_de_usuario(self, _id_usuario, _id_rol):
        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            sql = '''
                DELETE FROM usuario_rol
                WHERE id_usuario = %s
                AND id_rol = %s
            '''

            resultado = cursor.execute(
                sql,
                (
                    _id_usuario,
                    _id_rol
                )
            )

            conexion.commit()
            return resultado

        except pymysql.Error as error:
            print(
                f'Error al revocar rol del usuario: {error}'
            )
            return None

        finally:
            if conexion:
                conexion.close()