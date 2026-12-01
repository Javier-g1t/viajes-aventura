from repositorios.rol_repositorio import RolRepositorio


class Rol:
    def __init__(
            self,
            _id_rol,
            _nombre_rol,
            _descripcion_rol,
            db = None
        ):

        self._id_rol = _id_rol
        self._nombre_rol = _nombre_rol
        self._descripcion_rol = _descripcion_rol
        self._permisos = []

        self._repositorio = RolRepositorio()

    # --------- CREAR ROL 

    def crear_rol(self):
        return self._repositorio.guardar_rol(self)

    # --------- ELIMINAR ROL

    def eliminar_rol(self):
        return self._repositorio.eliminar_rol(self._id_rol)

    # --------- BUSCAR POR NOMBRE

    @staticmethod
    def buscar_por_nombre(_nombre_rol):
        return RolRepositorio().buscar_rol_por_nombre(_nombre_rol)

    # --------- BUSCAR ROLES DE UN USUARIO

    @staticmethod
    def buscar_por_usuario(_id_usuario):
        return RolRepositorio().buscar_roles_por_usuario(_id_usuario)

    # --------- LISTAR TODOS LOS ROLES
    @staticmethod
    def listar_todos():
        return RolRepositorio().listar_roles()

    # --------- ASIGNAR PERMISO

    def asignar_permiso(self, permiso):
        if any(p._id_permiso == permiso._id_permiso for p in self._permisos):
            return False   #ya tiene el permiso

        if self._repositorio.asignar_permiso_a_rol(
            self._id_rol, permiso._id_permiso
        ):
            self._permisos.append(permiso)
            return True
        return False

    # --------- REVOCAR PERMISO

    def revocar_permiso(self, permiso):
        if self._repositorio.revocar_permiso_de_rol(
            self._id_rol, permiso._id_permiso
        ):
            self._permisos = [
                p for p in self._permisos
                if p._id_permiso != permiso._id_permiso
            ]
            return True
        return False