from repositorios.destino_repositorio import DestinoRepositorio


class Destino:
    def __init__(
            self, 
            _id_destino,
            _nombre_destino,   
            _costo_destino,
            _pais_destino,
            _ciudad_destino,
            _descripcion_destino,
            _estado_destino = True,
            db = None
        ):
        self._id_destino = _id_destino
        self._nombre_destino = _nombre_destino  
        self._costo_destino = _costo_destino
        self._pais_destino = _pais_destino
        self._ciudad_destino = _ciudad_destino
        self._descripcion_destino = _descripcion_destino
        self._estado_destino = _estado_destino

        self._repositorio = DestinoRepositorio(db)

    #--------- Registrar Destino --------
    
    def registrar_destino(self):
        return self._repositorio.guardar_destino(self)

    #---------- Eliminar Destino ----------

    def remover_destino(self):
        return self._repositorio.remover_destino(self._id_destino)

    #--------- Modificar Costo Destino ------------

    def modificar_costo_destino(self, nuevo_costo = None):
        # se toma lo unico que se puede modificar 
        # coherentemente es el costo del destino
        if nuevo_costo is None:
            raise ValueError('Se requiere un nuevo costo para modificar el destino.')

        costo_anterior = self._costo_destino
        self._costo_destino = nuevo_costo

        if self._repositorio.actualizar_costo(self):
            return True
        
        self._costo_destino = costo_anterior
        return False

    #---------- Actualizar Estado --------------

    def modificar_estado_destino(self, nuevo_estado = None):
        if nuevo_estado is None:
            raise ValueError('Se requiere un nuevo estado para modificar el destino.')

        estado_anterior = self._estado_destino
        self._estado_destino = nuevo_estado

        if self._repositorio.actualizar_estado(self):
            return True
        
        self._estado_destino = estado_anterior
        return False
    
    #--------- Listar Destinos ------------

    @staticmethod
    def listar_destinos(db = None, estado = True):
        # estado=True: solo activos | estado=None: todos (activos e inactivos)
        return DestinoRepositorio(db).listar_destinos(estado)

    
