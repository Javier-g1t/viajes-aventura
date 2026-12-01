from repositorios.paquete_turistico_repositorio import PaqueteTuristicoRepositorio
from datetime import date

class PaqueteTuristico:
    def __init__(
            self, 
            _id_paquete,
            _nombre_paquete,
            _fecha_inicio = None,
            _fecha_fin = None,
            _disponibilidad = True,
            _destinos = None,
            db = None
        ):
        self._id_paquete = _id_paquete
        self._nombre_paquete = _nombre_paquete
        self._fecha_inicio = _fecha_inicio
        self._fecha_fin = _fecha_fin
        self._disponibilidad = _disponibilidad
        self._destinos = _destinos if _destinos is not None else[]

        self._repositorio = PaqueteTuristicoRepositorio(db)

    # --------- CREAR PAQUETE 
    
    def crear_paquete(self):
        return self._repositorio.guardar_paquete_turistico(self)

    # --------- ELIMINAR PAQUETE

    def eliminar_paquete_turistico(self):
        return self._repositorio.eliminar_paquete_turistico(self._id_paquete)

    # --------- ASIGNAR DESTINO

    def asignar_destino_a_paquete(self, destino):
        if self._repositorio.asignar_destino_a_paquete(destino, self):
            self._destinos.append(destino)
            return True
        return False

    # --------- ELIMINA DESTINO 

    def eliminar_destino_de_paquete(self, destino):
        if self._repositorio.eliminar_destino_de_paquete(destino, self):
            self._destinos = [
                d for d in self._destinos
                if d._id_destino != destino._id_destino
            ]
            return True
        return False

    # --------- CONSULTA DISPONIBILIDAD

    @staticmethod
    def listar_disponibles(db = None):
        return PaqueteTuristicoRepositorio(db).consultar_disponibilidad(True)

    # --------- DESACTIVA VENCIDOS

    @staticmethod
    def desactivar_vencidos(db = None):
        return PaqueteTuristicoRepositorio(db).desactivar_paquetes_vencidos()

    # --------- ACTUALIZAR FECHA FIN Y DISPONIBILIDAD
    
    def actualizar_fecha_fin(self, nueva_fecha_fin):

        if nueva_fecha_fin < date.today():
            raise ValueError('La nueva fecha de fin ya pasó.')

        fecha_anterior = self._fecha_fin
        self._fecha_fin = nueva_fecha_fin

        if self._repositorio.actualizar_fecha_fin(self):
            self._disponibilidad = True
            return True
        
        

        self._fecha_fin = fecha_anterior  # revierte si falló
        return False

    # --------- BUSCA DESTINOS POR PAQUETE
    
    def buscar_destinos_por_id_paquete(self):
        paquete = self._repositorio.buscar_destinos_por_id_paquete(self)
        if paquete is None:
            return []
        
        self._destinos = paquete._destinos
        return self._destinos

    # --------- CALCULAR COSTO TOTAL DEL PAQUETE

    def calcular_costo_total(self):
        if not self._destinos:
            self.buscar_destinos_por_id_paquete()

        return sum(destino._costo_destino for destino in self._destinos)

    # --------- LISTAR TODOS LOS PAQUETES (NO IMPORTA DISPONIBILIDAD)

    @staticmethod
    def listar_todos(db = None):
        repo = PaqueteTuristicoRepositorio(db)
        paquetes = (repo.consultar_disponibilidad(True) or []) + \
                (repo.consultar_disponibilidad(False) or [])
        return sorted(paquetes, key=lambda p: p._id_paquete)

