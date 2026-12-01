import pymysql
from configuracion.conexion import Conexion


class DestinoRepositorio:
    def __init__(self, db=None):
        self.db = Conexion()


#------- Guardar Destino --------

    def guardar_destino(self, destino):
        if not destino._nombre_destino:
            raise ValueError("El nombre del destino es obligatorio.")
        Conexion = None

        try:
            Conexion = self.db.conectar()
            cursor = Conexion.cursor()
    
            sql = '''
                INSERT INTO destinos(
                nombre_destino,
                costo_destino,
                pais_destino,
                ciudad_destino,
                descripcion_destino,
                estado_destino
                )
                VALUES (%s, %s, %s, %s, %s, %s)
            '''
    
            cursor.execute(
                sql, (
                    destino._nombre_destino,   
                    destino._costo_destino,
                    destino._pais_destino,
                    destino._ciudad_destino,
                    destino._descripcion_destino,
                    destino._estado_destino
                    )
                )
    
            destino._id_destino = cursor.lastrowid
            Conexion.commit()
            return True
    
        except pymysql.Error as error:
            print(f'Error al guardar el destino: {error}')
            return False
    
        finally:
            if Conexion:
                Conexion.close()   

#--------- Eliminar Destino --------

    def remover_destino(self, _id_destino):
    #Se añade por si se llega a agregar un permiso sin querer
            Conexion = None
    
            try:
                Conexion = self.db.conectar()
                cursor = Conexion.cursor()
    
                sql = ''' 
                    DELETE FROM destinos 
                    WHERE id_destino = %s
                '''
    
                resultado = cursor.execute(
                    sql, 
                    (_id_destino,)
                )
                Conexion.commit()
                return resultado
            
            except pymysql.Error as error:
                print(f'Error al eliminar el destino: {error}')
                return None
            
            finally:
                if Conexion:
                    Conexion.close()

    #---------- Actualizar Costo --------------

    def actualizar_costo(self, destino):
        Conexion = None
            
        try:
            Conexion = self.db.conectar()
            cursor = Conexion.cursor()
            
            sql = ''' 
                UPDATE destinos 
                SET costo_destino = %s
                WHERE id_destino = %s
            '''
            
            resultado = cursor.execute(
                    sql, (
                    destino._costo_destino, 
                    destino._id_destino,
                    )
                )
            Conexion.commit()
            return resultado
                    
        except pymysql.Error as error:
            print(f'Error al modificar el destino: {error}')
            return None
                    
        finally:
            if Conexion:
                Conexion.close()

    #---------- Actualizar Estado a Falso --------------

    def actualizar_estado(self, destino):
        Conexion = None
            
        try:
            Conexion = self.db.conectar()
            cursor = Conexion.cursor()
            
            sql = ''' 
                UPDATE destinos 
                SET estado_destino = %s
                WHERE id_destino = %s
            '''
            
            resultado = cursor.execute(
                    sql, (
                    destino._estado_destino,
                    destino._id_destino,
                    )
                )
            Conexion.commit()
            return resultado
                    
        except pymysql.Error as error:
            print(f'Error al modificar el destino: {error}')
            return None
                    
        finally:
            if Conexion:
                Conexion.close()

    #-------------- Listar Destinos --------------
        
    def listar_destinos (self, estado = True):
        from modelos.destino import Destino
        conexion = None
        destinos = []
        
        try:
            conexion = self.db.conectar()
            cursor = conexion.cursor()
        
            sql = '''
                SELECT
                id_destino,
                nombre_destino,
                costo_destino,
                pais_destino,
                ciudad_destino,
                descripcion_destino,
                estado_destino
                FROM destinos
                
            '''

            parametros = ()

            # Si se pide un estado, se filtra; si es None, se listan todos
            if estado is not None:
                sql += ' WHERE estado_destino = %s'
                parametros = (estado,)

            cursor.execute(sql, parametros)
            
        
            filas = cursor.fetchall()

            for fila in filas:
                destinos.append(Destino(_id_destino = fila[0],
                    _nombre_destino = fila [1],
                    _costo_destino = fila[2],
                    _pais_destino = fila[3], _ciudad_destino = fila[4],
                    _descripcion_destino = fila[5],
                    _estado_destino = bool(fila[6])
                )
            )
            return destinos
            
        except pymysql.Error as error:
            print(f"Error al buscar destino: {error}")
            return []
                
        finally:
            if conexion:
                conexion.close()
        

