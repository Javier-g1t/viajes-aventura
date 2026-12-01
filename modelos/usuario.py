from repositorios.usuario_repositorio import UsuarioRepositorio
from repositorios.rol_repositorio import RolRepositorio

from modelos.rol import Rol

import hashlib      #ocupado en generar_hash()
import hmac         #ocupado en autenticar_contrasena()
import os           #se importa para crear el random del salt
from datetime import datetime 

#ahora si reescrito con los atributos 'ocultos'
class Usuario:
    def __init__(
            self,
            _id_usuario,
            _nombre_usuario,
            _contrasena = None,
            _contrasena_hash = None,
            _salt = None,
            _bloqueado = False,
            _intentos_fallidos = 0,
            _ultimo_acceso = None,
            db = None
        ):
        
        self._id_usuario = _id_usuario
        self._nombre_usuario = _nombre_usuario

        #contrasena normal, nuevo usuario
        if _contrasena is not None:
            self._salt = os.urandom(16).hex()
            self._contrasena_hash = self.generar_hash(
                        _contrasena, self._salt
                        #se genera el hash agregando la contrasena y el salt.
                        #usando el metodo generar_hash()
                    ) 

        #se recibe el hash y salt, se reconstruye el usario existente del db.
        elif _contrasena_hash is not None and _salt is not None:
            self._contrasena_hash = _contrasena_hash
            self._salt = _salt

        #no se reciben los datos correctamente
        else:
            raise ValueError(
                'Se requiere una contraseña o un hash y salt existentes'
            )

        self._bloqueado = _bloqueado
        self._intentos_fallidos = _intentos_fallidos
        self._ultimo_acceso = _ultimo_acceso
        self._roles = []

        self._repositorio = UsuarioRepositorio()


    
    # --------- CREAR USUARIO

    def crear_usuario(self):
        return self._repositorio.guardar_usuario(self)

    # --------- GENERA HASH 

    def generar_hash(self, _contrasena, _salt ):
        salt_bytes = bytes.fromhex(_salt)

        hash_bytes = hashlib.pbkdf2_hmac(
            'SHA256', #algoritmo
            _contrasena.encode('utf-8'), #contaseña en bytes
            salt_bytes, #salt
            600_000 #numero de iteraciones
        )
        return hash_bytes.hex()

    # --------- AUTENTICAMOS CONTRASENA

    def autenticar_contrasena(self, _contrasena):
        if self._bloqueado:
            return False

        hash_intento = self.generar_hash(_contrasena, self._salt)

        if hmac.compare_digest(hash_intento, self._contrasena_hash):
            self._intentos_fallidos = 0
            self._ultimo_acceso = datetime.now()
            self.guardar_cambios()
            return True

        self._intentos_fallidos += 1

        if self._intentos_fallidos >= 3:
            self.bloquear_cuenta()   # esta ya guarda en la BD
        else:
            self.guardar_cambios()

        return False
        
    # --------- CAMBIAR CONTRASENA

    def cambiar_contrasena(self, nueva_contrasena):
        if not nueva_contrasena:
            return False

        salt_anterior = self._salt
        hash_anterior = self._contrasena_hash
        intentos_anteriores = self._intentos_fallidos

        self._salt = os.urandom(16).hex()
        self._contrasena_hash = self.generar_hash(nueva_contrasena, self._salt)
        self._intentos_fallidos = 0

        if self._repositorio.actualizar_contrasena(self):
            return True

        # si la BD falla, el objeto vuelve a como estaba
        self._salt = salt_anterior
        self._contrasena_hash = hash_anterior
        self._intentos_fallidos = intentos_anteriores
        return False

    # --------- BUSCAR POR ID

    @staticmethod
    def buscar_por_id(id_usuario):
        return UsuarioRepositorio().buscar_usuario_por_id(id_usuario)

    # --------- BUSCAR POR NOMBRE

    @staticmethod
    def buscar_por_nombre(nombre_usuario):
        return UsuarioRepositorio().buscar_usuario_por_nombre(nombre_usuario)

    # --------- GUARDAR CAMBIOS

    def guardar_cambios(self):
        return self._repositorio.actualizar_usuario(self)


    # --------- ASIGNAR ROLES

    def asignar_rol(self, rol):
        # si ya lo tiene, no se repite (la PK de usuario_rol lo rechazaría igual)
        if any(r._id_rol == rol._id_rol for r in self._roles):
            return False

        if self._repositorio.asignar_rol_a_usuario(self._id_usuario, rol._id_rol):
            self._roles.append(rol)
            return True
        return False

    # --------- ASIGNAR ROL POR NOMBRE

    def asignar_rol_por_nombre(self, _nombre_rol):
        rol = Rol.buscar_por_nombre(_nombre_rol)

        if rol is None:
            return False    # el rol no existe en la BD

        return self.asignar_rol(rol)

    # --------- REVOCAR ROLES

    def revocar_rol(self,rol):
        if self._repositorio.revocar_rol_de_usuario(self._id_usuario, rol._id_rol):
            self._roles = [r for r in self._roles if r._id_rol != rol._id_rol]
            return True
        return False

    # --------- REVOCAR ROL POR NOMBRE

    def revocar_rol_por_nombre(self, nombre_rol):
        rol = next(
            (r for r in self._roles if r._nombre_rol == nombre_rol),
            None
        )

        if rol is None:
            return False    # el usuario no tiene ese rol

        return self.revocar_rol(rol)

    # --------- TIENE PERMISO

    def tiene_permiso(self, _nombre_permiso):
        for rol in self._roles:
            for permiso in rol._permisos:
                if permiso._nombre_permiso == _nombre_permiso:
                    return True
        return False

    # --------- LISTAR TODOS LOS USUARIOS (para gestión de administrador)

    @staticmethod
    def listar_todos():
        return UsuarioRepositorio().listar_usuarios()

    # --------- BLOQUEAR CUENTA

    def bloquear_cuenta(self):
        self._bloqueado = True
        return self.guardar_cambios()

    # --------- DESBLOQUEAR CUENTA

    def desbloquear_cuenta(self):
        self._bloqueado = False
        self._intentos_fallidos = 0
        return self.guardar_cambios()