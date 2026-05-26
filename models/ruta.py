class Ruta:
    def __init__(self, conexion):
        self.conexion = conexion

    def crear(self, origen, destino, precio):
        cursor = self.conexion.cursor()

        sql = """
        INSERT INTO rutas (origen, destino, precio)
        VALUES (%s, %s, %s)
        """

        datos = (origen, destino, precio)

        cursor.execute(sql, datos)
        self.conexion.commit()
        cursor.close()

    def obtener_todas(self):
        cursor = self.conexion.cursor(dictionary=True)

        sql = "SELECT * FROM rutas"

        cursor.execute(sql)
        rutas = cursor.fetchall()

        cursor.close()

        return rutas

    def obtener_por_id(self, id):
        cursor = self.conexion.cursor(dictionary=True)

        sql = "SELECT * FROM rutas WHERE id = %s"
        datos = (id,)

        cursor.execute(sql, datos)
        ruta = cursor.fetchone()

        cursor.close()

        return ruta

    def actualizar(self, id, origen, destino, precio):
        cursor = self.conexion.cursor()

        sql = """
        UPDATE rutas
        SET origen = %s, destino = %s, precio = %s
        WHERE id = %s
        """

        datos = (origen, destino, precio, id)

        cursor.execute(sql, datos)
        self.conexion.commit()
        cursor.close()

    def eliminar(self, id):
        cursor = self.conexion.cursor(dictionary=True)

        cursor.execute("SELECT id FROM horarios WHERE ruta_id = %s", (id,))
        horarios = cursor.fetchall()

        for horario in horarios:
            horario_id = horario["id"]

            cursor.execute("DELETE FROM reservas WHERE horario_id = %s", (horario_id,))
            cursor.execute("DELETE FROM boletos WHERE horario_id = %s", (horario_id,))
            cursor.execute("DELETE FROM horarios WHERE id = %s", (horario_id,))

        cursor.execute("DELETE FROM rutas WHERE id = %s", (id,))

        self.conexion.commit()
        cursor.close()