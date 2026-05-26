class Reserva:
    def __init__(self, conexion):
        self.conexion = conexion

    def obtener_horarios_disponibles(self):
        cursor = self.conexion.cursor(dictionary=True)

        sql = """
        SELECT 
            horarios.id,
            horarios.fecha,
            horarios.hora,
            horarios.asientos_disponibles,
            rutas.origen,
            rutas.destino,
            rutas.precio
        FROM horarios
        INNER JOIN rutas ON horarios.ruta_id = rutas.id
        WHERE horarios.asientos_disponibles > 0
        ORDER BY horarios.fecha, horarios.hora
        """

        cursor.execute(sql)
        horarios = cursor.fetchall()

        cursor.close()

        return horarios

    def crear(self, horario_id, forma_pago, usuario_id):
        cursor = self.conexion.cursor()

        sql_actualizar = """
        UPDATE horarios
        SET asientos_disponibles = asientos_disponibles - 1
        WHERE id = %s AND asientos_disponibles > 0
        """

        cursor.execute(sql_actualizar, (horario_id,))

        if cursor.rowcount == 0:
            self.conexion.rollback()
            cursor.close()
            return None

        sql_reserva = """
        INSERT INTO reservas (usuario_id, horario_id, forma_pago, estado)
        VALUES (%s, %s, %s, %s)
        """

        datos = (usuario_id, horario_id, forma_pago, "reservado")

        cursor.execute(sql_reserva, datos)
        self.conexion.commit()

        reserva_id = cursor.lastrowid

        cursor.close()

        return reserva_id

    def obtener_todas(self):
        cursor = self.conexion.cursor(dictionary=True)

        sql = """
        SELECT 
            reservas.id,
            reservas.forma_pago,
            reservas.estado,
            usuarios.nombre AS cliente,
            rutas.origen,
            rutas.destino,
            rutas.precio,
            horarios.id AS horario_id,
            horarios.fecha,
            horarios.hora
        FROM reservas
        INNER JOIN usuarios ON reservas.usuario_id = usuarios.id
        INNER JOIN horarios ON reservas.horario_id = horarios.id
        INNER JOIN rutas ON horarios.ruta_id = rutas.id
        ORDER BY reservas.id DESC
        """

        cursor.execute(sql)
        reservas = cursor.fetchall()

        cursor.close()

        return reservas

    def cancelar(self, reserva_id):
        cursor = self.conexion.cursor(dictionary=True)

        sql_buscar = """
        SELECT horario_id, estado
        FROM reservas
        WHERE id = %s
        """

        cursor.execute(sql_buscar, (reserva_id,))
        reserva = cursor.fetchone()

        if not reserva:
            cursor.close()
            return False

        if reserva["estado"] == "cancelada":
            cursor.close()
            return False

        sql_cancelar = """
        UPDATE reservas
        SET estado = %s
        WHERE id = %s
        """

        cursor.execute(sql_cancelar, ("cancelada", reserva_id))

        sql_liberar_asiento = """
        UPDATE horarios
        SET asientos_disponibles = asientos_disponibles + 1
        WHERE id = %s
        """

        cursor.execute(sql_liberar_asiento, (reserva["horario_id"],))

        self.conexion.commit()

        cursor.close()

        return True

    def cancelar_por_usuario(self, reserva_id, usuario_id):
        cursor = self.conexion.cursor(dictionary=True)

        sql_buscar = """
        SELECT horario_id, estado
        FROM reservas
        WHERE id = %s AND usuario_id = %s
        """

        cursor.execute(sql_buscar, (reserva_id, usuario_id))
        reserva = cursor.fetchone()

        if not reserva:
            cursor.close()
            return False

        if reserva["estado"] == "cancelada":
            cursor.close()
            return False

        cursor.execute(
            "UPDATE reservas SET estado = %s WHERE id = %s AND usuario_id = %s",
            ("cancelada", reserva_id, usuario_id)
        )

        cursor.execute(
            "UPDATE horarios SET asientos_disponibles = asientos_disponibles + 1 WHERE id = %s",
            (reserva["horario_id"],)
        )

        self.conexion.commit()
        cursor.close()

        return True

    def obtener_por_usuario(self, usuario_id):
        cursor = self.conexion.cursor(dictionary=True)

        sql = """
        SELECT 
            reservas.id,
            'Reserva' AS tipo,
            reservas.forma_pago,
            reservas.estado,
            rutas.origen,
            rutas.destino,
            rutas.precio,
            horarios.fecha,
            horarios.hora
        FROM reservas
        INNER JOIN horarios ON reservas.horario_id = horarios.id
        INNER JOIN rutas ON horarios.ruta_id = rutas.id
        WHERE reservas.usuario_id = %s
        ORDER BY reservas.id DESC
        """

        cursor.execute(sql, (usuario_id,))
        reservas = cursor.fetchall()

        cursor.close()

        return reservas