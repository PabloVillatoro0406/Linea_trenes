class Horario:
    def __init__(self, conexion):
        self.conexion = conexion

    def crear(self, ruta_id, fecha, hora, asientos_disponibles):
        cursor = self.conexion.cursor()

        sql = """
        INSERT INTO horarios (ruta_id, fecha, hora, asientos_disponibles)
        VALUES (%s, %s, %s, %s)
        """

        datos = (ruta_id, fecha, hora, asientos_disponibles)

        cursor.execute(sql, datos)
        self.conexion.commit()
        cursor.close()

    def obtener_todos(self):
        cursor = self.conexion.cursor(dictionary=True)

        sql = """
        SELECT 
            horarios.id,
            horarios.fecha,
            horarios.hora,
            horarios.asientos_disponibles,
            rutas.origen,
            rutas.destino
        FROM horarios
        INNER JOIN rutas ON horarios.ruta_id = rutas.id
        """

        cursor.execute(sql)
        horarios = cursor.fetchall()

        cursor.close()

        return horarios

    def obtener_por_id(self, id):
        cursor = self.conexion.cursor(dictionary=True)

        sql = "SELECT * FROM horarios WHERE id = %s"
        datos = (id,)

        cursor.execute(sql, datos)
        horario = cursor.fetchone()

        cursor.close()

        return horario

    def actualizar(self, id, ruta_id, fecha, hora, asientos_disponibles):
        cursor = self.conexion.cursor()

        sql = """
        UPDATE horarios
        SET ruta_id = %s, fecha = %s, hora = %s, asientos_disponibles = %s
        WHERE id = %s
        """

        datos = (ruta_id, fecha, hora, asientos_disponibles, id)

        cursor.execute(sql, datos)
        self.conexion.commit()
        cursor.close()

    def eliminar(self, id):
        cursor = self.conexion.cursor()

        cursor.execute("DELETE FROM reservas WHERE horario_id = %s", (id,))
        cursor.execute("DELETE FROM boletos WHERE horario_id = %s", (id,))
        cursor.execute("DELETE FROM horarios WHERE id = %s", (id,))

        self.conexion.commit()
        cursor.close()