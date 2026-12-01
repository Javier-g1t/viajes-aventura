from repositorios.permiso_repositorio import PermisoRepositorio


class Permiso:
    def __init__(
            self,
            _id_permiso,
            _nombre_permiso,
            _descripcion_permiso,
            db = None
        ):

        self._id_permiso = _id_permiso
        self._nombre_permiso = _nombre_permiso
        self._descripcion_permiso = _descripcion_permiso

        self._repositorio = PermisoRepositorio()

    # --------- CREAR PERMISO

    def crear_permiso(self):
        return self._repositorio.guardar_permiso(self)

    # --------- ELIMINAR PERMISO

    def eliminar_permiso(self):
        return self._repositorio.eliminar_permiso(self._id_permiso)

    # --------- BUSCAR POR NOMBRE
    @staticmethod
    def buscar_por_nombre(_nombre_permiso):
        return PermisoRepositorio().buscar_permiso_por_nombre(_nombre_permiso)

    # --------- VERIFICAR ACCESO

    def verificar_acceso(self,usuario):
        for rol in usuario._roles:
            if any(p._id_permiso == self._id_permiso for p in rol._permisos):
                return True
        return False

    # --------- LISTAR TODOS LOS PERMISOS
    @staticmethod
    def listar_todos():
        return PermisoRepositorio().listar_permisos()








