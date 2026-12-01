import pymysql
from configuracion.conexion import Conexion
from modelos.paquete_turistico import PaqueteTuristico
from modelos.usuario import Usuario


class ReservaRepositorio:
    def __init__(self, db=None):
        self.db = Conexion()

    # -----GUARDAR RESERVA--------

    def guardar_reserva(self, reserva, _usuario, _paquete):
            if not reserva._paquete:
                raise ValueError('El destino es necesario para crear una reserva.')
            Conexion = None
    
            try:
                Conexion = self.db.conectar()
                cursor = Conexion.cursor()
                sql = '''
                    INSERT INTO reservas (
                        id_usuario,
                        id_paquete,
                        fecha_reserva,
                        estado_reserva,
                        cantidad_personas,
                        monto_total
                    )
                    VALUES (%s,%s,%s,%s,%s,%s)
                '''
    
                cursor.execute(
                    sql, ( 
                        reserva._usuario._id_usuario,
                        reserva._paquete._id_paquete,
                        reserva._fecha_reserva,
                        reserva._estado_reserva,
                        reserva._cantidad_personas,
                        reserva._monto_total
                    )
                )
    
                reserva._id_reserva = cursor.lastrowid
                Conexion.commit()
                return reserva
            
            except pymysql.Error as error:
                print(f'Error al guardar la reserva: {error}')
                return None
            
            finally:
                if Conexion:
                    Conexion.close()
    
    # --------- ELIMINA PERMISO
    
    def cancelar_reserva(self, _id_reserva):
        #No se elimina sino que se actualiza el estado de la reserva
        Conexion = None
        
    
        try:
            Conexion = self.db.conectar()
            cursor = Conexion.cursor()
    
            sql = ''' 
                UPDATE reservas
                SET estado_reserva = 'CANCELADA'
                WHERE id_reserva = %s
            '''
    
            resultado = cursor.execute(
                    sql, (
                    _id_reserva,)
                )
            Conexion.commit()
            return resultado
            
        except pymysql.Error as error:
            print(f'Error al eliminar la reserva: {error}')
            return None
            
        finally:
            if Conexion:
                Conexion.close()
    
    # --------- BUSCA RESERVAS POR USUARIO    
    
    def buscar_reservas_por_usuario(self, _id_usuario, estado_reserva=None):
        from modelos.reserva import Reserva
        Conexion = None
        reservas = []

        sql = '''
            SELECT
            id_reserva,
            id_usuario,
            id_paquete,
            fecha_reserva,
            estado_reserva,
            cantidad_personas,
            monto_total
            FROM reservas
            WHERE id_usuario = %s
        '''

        params = [_id_usuario,]

        if estado_reserva:
            sql += ' AND estado_reserva = %s'
            params.append(estado_reserva)

        sql += ' ORDER BY fecha_reserva DESC'

    
        try:
            Conexion = self.db.conectar()
            cursor = Conexion.cursor()
                
            cursor.execute(
                sql, tuple(params))       
    
            filas = cursor.fetchall()
            usuario = Usuario.buscar_por_id(_id_usuario)
            
            for fila in filas:
                paquete = PaqueteTuristico(
                    _id_paquete = fila[2],
                    _nombre_paquete = None
                )

                reservas.append(
                    Reserva(
                        _id_reserva = fila[0],
                        _fecha_reserva = fila[3],
                        _estado_reserva = fila[4],
                        _cantidad_personas = fila[5],
                        _monto_total = fila[6],
                        _usuario = usuario,
                        _paquete = paquete,
                )
            )
            return reservas
    
        except pymysql.Error as error:
            print(f"Error al buscar reservas: {error}")
            return []
    
        finally:
            if Conexion:
                Conexion.close()


    # ------ Actualizar Estado de Reserva--------

    def actualizar_estado_reserva(self, reserva):
        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()
            cursor.execute(
                "UPDATE reservas SET estado_reserva = %s WHERE id_reserva = %s",
                (reserva._estado_reserva, reserva._id_reserva)
            )
            conexion.commit()
            return True

        except pymysql.Error as error:
            print(f'Error al actualizar el estado de la reserva: {error}')
            return False

        finally:
            if conexion:
                conexion.close()
