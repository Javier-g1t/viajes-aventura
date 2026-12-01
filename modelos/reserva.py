from repositorios.reserva_repositorio import ReservaRepositorio
from datetime import date

class Reserva:
    def __init__(
            self, 
            _id_reserva, 
            _fecha_reserva,
            _usuario,
            _paquete,
            _estado_reserva = 'Activo', 
            _cantidad_personas = None, 
            _monto_total = None,
            db = None
        ):
        
        self._id_reserva = _id_reserva
        self._fecha_reserva = _fecha_reserva
        self._usuario = _usuario        #objeto usuario
        self._paquete = _paquete        #objeto paqueteturistico
        self._estado_reserva = _estado_reserva
        # ESTADOS = 'ACTIVO' , 'CONFIRMADA' , 'CANCELADA' , 'COMPLETADA'
        self._cantidad_personas = _cantidad_personas
        self._monto_total = _monto_total


        self._repositorio = ReservaRepositorio(db)

    # --------- CREAR RESERVA 

    def crear_reserva(self):
        #metodo por si quedo abieto el programa (cambiar la disponibilidad de paquete)
        paquete = self._paquete

        if not paquete._disponibilidad or (
            paquete._fecha_fin and paquete._fecha_fin < date.today()
        ):
            raise ValueError('El paquete ya no está disponible.')

        if self._monto_total is None:
            self.calcular_monto()
        return self._repositorio.guardar_reserva(
            self, self._usuario, self._paquete
            )
        
        
    # --------- CANCELAR RESERVA 

    def cancelar_reserva(self):
        if self._estado_reserva in ('Cancelada', 'Completada'):
            return False
        
        estado_anterior = self._estado_reserva
        self._estado_reserva = 'Cancelada'

        if self._repositorio.cancelar_reserva(self._id_reserva):   #(self._id_reserva)
            return True

        self._estado_reserva = estado_anterior
        return False

    # --------- CALCULAR MONTO FINAL

    def calcular_monto(self):
        if not self._cantidad_personas or self._cantidad_personas <= 0:
            raise ValueError('La canridad de personas debe ser mayor a cero.')

        if not self._paquete._destinos:
            self._paquete.buscar_destinos_por_id_paquete()

        costo_por_persona = sum(
            destino._costo_destino for destino in self._paquete._destinos
        )

        self._monto_total = costo_por_persona * self._cantidad_personas
        return self._monto_total

    # --------- BUSCAR RESERVAS POR USUAARIO

    @staticmethod
    def buscar_reservas(id_usuario, estado_reserva = None):
        return ReservaRepositorio().buscar_reservas_por_usuario(
            id_usuario, estado_reserva
        )

    # --------- ACTUALIZA ESTADO RESERVA

    def actualizar_estado(self):
        return self._repositorio.actualizar_estado_reserva(self)
