import pymysql
from configuracion.conexion import Conexion



class PaqueteTuristicoRepositorio:
    def __init__(self, db=None):
        self.db = Conexion()


    #-----Guarda paquete------

    def guardar_paquete_turistico(self, paquete):
        if not paquete._nombre_paquete: 
            raise ValueError("El nombre es obligatorio para ingresar un paquete turístico.")
        if not paquete._fecha_inicio or not paquete._fecha_fin:
            raise ValueError("Las fechas de inicio y fin son obligatorias.")
        if paquete._fecha_fin < paquete._fecha_inicio:
            raise ValueError("La fecha de fin no puede ser anterior a la de inicio.")
        Conexion = None

        try: 
            Conexion = self.db.conectar()
            cursor = Conexion.cursor()

            sql = '''
                INSERT INTO paquetes_turisticos(
                nombre_paquete,
                fecha_inicio,
                fecha_fin,
                disponibilidad
                )
                VALUES (%s,%s,%s,%s)
            '''
            cursor.execute(
                sql, (
                    paquete._nombre_paquete,
                    paquete._fecha_inicio,
                    paquete._fecha_fin,
                    paquete._disponibilidad
                    )
                )
            paquete._id_paquete = cursor.lastrowid
            Conexion.commit()
            return paquete
        except pymysql.Error as error:
            print(f'Error al guardar paquete turistico:{error}')
            return None

        finally:
            if Conexion:
                Conexion.close()


    #------- Elimina paquetes---------
    
    def eliminar_paquete_turistico(self, _id_paquete):

        Conexion = None

        try:
            Conexion = self.db.conectar()
            cursor = Conexion.cursor()

            sql = '''
                DELETE FROM paquetes_turisticos
                WHERE id_paquete = %s
            '''
            resultado = cursor.execute(
                sql,(_id_paquete,)
            )
            Conexion.commit()
            return resultado
        except pymysql.Error as error:
            print(f'Error al eliminar el paquete {error}')
            return None
        finally:
            if Conexion:
                Conexion.close()

    #-----Buscar paquete por disponibilidad------
    
    def consultar_disponibilidad(self, _disponibilidad):
        from modelos.paquete_turistico import PaqueteTuristico
        Conexion = None
        

        try:
            Conexion = self.db.conectar()
            cursor = Conexion.cursor()

            sql = '''
                SELECT
                id_paquete,
                nombre_paquete,
                fecha_inicio,
                fecha_fin,
                disponibilidad
                FROM paquetes_turisticos
                WHERE disponibilidad = %s
            '''
            cursor.execute (sql,(_disponibilidad,))
            filas = cursor.fetchall()        
            Conexion.commit()
            return [
                PaqueteTuristico(
                    _id_paquete=fila[0],
                    _nombre_paquete=fila[1],
                    _fecha_inicio=fila[2],
                    _fecha_fin=fila[3],
                    _disponibilidad=bool(fila[4]),
                    db=self.db
                )
                for fila in filas
            ]

        
        except pymysql.Error as error:
            print(f'Error al consultar disponibilidad:{error}')
            return None
        finally:
            if Conexion:
                Conexion.close()

    # --------- DESACTIVA DISPONIBILIDAD

    def desactivar_paquetes_vencidos(self):
        conexion = None
    
        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()
    
            # un paquete sigue vigente durante todo su día de fecha_fin;
            # se desactiva a partir del día siguiente
            sql = '''
                UPDATE paquetes_turisticos
                SET disponibilidad = FALSE
                WHERE fecha_fin < CURDATE()
                AND disponibilidad = TRUE
            '''
    
            cursor.execute(sql)
            conexion.commit()
            return cursor.rowcount   # cantidad de paquetes desactivados
    
        except pymysql.Error as error:
            print(f'Error al desactivar paquetes vencidos: {error}')
            return 0
    
        finally:
            if conexion:
                conexion.close()

    #------ Actualizar fecha fin (y reactivar disponibilidad) -----

    def actualizar_fecha_fin(self, paquete):
        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            sql = '''
                UPDATE paquetes_turisticos
                SET fecha_fin = %s,
                    disponibilidad = TRUE
                WHERE id_paquete = %s
            '''
            resultado = cursor.execute(
                sql, (
                    paquete._fecha_fin,
                    paquete._id_paquete
                )
            )
            conexion.commit()
            return resultado

        except pymysql.Error as error:
            print(f'Error al actualizar fecha fin: {error}')
            return None

        finally:
            if conexion:
                conexion.close()

    #--------- Asignar destino al paquete-----

    def asignar_destino_a_paquete(self, destino, paquete):
        conexion = None

        _destino = destino._id_destino
        _paquete = paquete._id_paquete
        
        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()
        
            sql = """
            INSERT INTO paquete_destino (
                id_destino,
                id_paquete
            )
                
            VALUES (%s,%s)
        
            """
            resultado = cursor.execute(
                sql,
                (
                    _destino,
                    _paquete
                )
            )
            conexion.commit()
            return resultado

        except pymysql.Error as error:
            print(f"Error al asignar destino al paquete: {error}")
            return None
                
        finally:
            if conexion:
                conexion.close()

    #-------- Eliminar destino al paquete------
        
    def eliminar_destino_de_paquete(self, destino, paquete):        
        conexion = None

        _destino = destino._id_destino
        _paquete = paquete._id_paquete

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            sql = """
                DELETE FROM paquete_destino
                WHERE id_paquete = %s
                AND id_destino = %s
            """

            resultado = cursor.execute(
                sql,
                (
                    _paquete,
                    _destino

                )
            )

            conexion.commit()
            return resultado
    
        except pymysql.Error as error:
            print(f"Error al eliminar destino del paquete: {error}")
            return None
                        
        finally:
            if conexion:
                conexion.close()

    #----------- Listar paquetes -----------

    def buscar_destinos_por_id_paquete(self, paquete):
        from modelos.paquete_turistico import PaqueteTuristico
        from modelos.destino import Destino
        conexion = None

        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()

            sql = '''
                SELECT
                    pt.id_paquete,
                    pt.nombre_paquete,
                    pt.fecha_inicio,
                    pt.fecha_fin,
                    pt.disponibilidad,
                    d.id_destino,
                    d.nombre_destino,
                    d.costo_destino,
                    d.descripcion_destino,
                    d.ciudad_destino,
                    d.pais_destino    
                FROM  paquetes_turisticos pt
                INNER JOIN paquete_destino pd ON pt.id_paquete = pd.id_paquete
                INNER JOIN destinos d ON pd.id_destino = d.id_destino
                WHERE pt.id_paquete = %s
                ORDER BY pt.fecha_inicio
            '''

            cursor.execute(
                sql,
                (paquete._id_paquete,)
            )

            filas = cursor.fetchall()
            
            if not filas:
                return None

            _destino =[]
            for fila in filas:
                _destino.append( 
                        Destino(_id_destino = fila[5],
                        _nombre_destino = fila[6],
                        _costo_destino = fila[7],
                        _descripcion_destino = fila [8],
                        _ciudad_destino = fila[9],
                        _pais_destino = fila[10],
                        db = self.db))

            _paquete = PaqueteTuristico(
                _id_paquete = fila[0],
                _nombre_paquete = fila[1],
                _fecha_inicio = fila[2],
                _fecha_fin = fila[3],
                _disponibilidad = fila[4],
                _destinos = _destino 
                )

            return _paquete

        except pymysql.Error as error:
            print(
                f"Error al buscar destino por id de paquete: {error}"
            )
            return None

        finally:
            if conexion:
                conexion.close()       




