class Boleto:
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

    def comprar(self, horario_id, forma_pago, usuario_id):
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

        if forma_pago == "Transferencia bancaria":
            estado = "pendiente"
        else:
            estado = "comprado"

        sql_boleto = """
        INSERT INTO boletos (usuario_id, horario_id, forma_pago, estado)
        VALUES (%s, %s, %s, %s)
        """

        datos = (usuario_id, horario_id, forma_pago, estado)

        cursor.execute(sql_boleto, datos)
        self.conexion.commit()

        boleto_id = cursor.lastrowid

        cursor.close()

        return boleto_id

    def marcar_como_pagado(self, boleto_id):
        cursor = self.conexion.cursor()

        sql = """
        UPDATE boletos
        SET estado = %s
        WHERE id = %s
        """

        datos = ("comprado", boleto_id)

        cursor.execute(sql, datos)
        self.conexion.commit()

        cursor.close()

    def obtener_por_id(self, boleto_id):
        cursor = self.conexion.cursor(dictionary=True)

        sql = """
        SELECT 
            boletos.id,
            boletos.forma_pago,
            boletos.estado,
            usuarios.nombre AS cliente,
            rutas.origen,
            rutas.destino,
            rutas.precio,
            horarios.fecha,
            horarios.hora
        FROM boletos
        INNER JOIN usuarios ON boletos.usuario_id = usuarios.id
        INNER JOIN horarios ON boletos.horario_id = horarios.id
        INNER JOIN rutas ON horarios.ruta_id = rutas.id
        WHERE boletos.id = %s
        """

        cursor.execute(sql, (boleto_id,))
        boleto = cursor.fetchone()

        cursor.close()

        return boleto

    def obtener_todos(self):
        cursor = self.conexion.cursor(dictionary=True)

        sql = """
        SELECT 
            boletos.id,
            boletos.forma_pago,
            boletos.estado,
            usuarios.nombre AS cliente,
            rutas.origen,
            rutas.destino,
            rutas.precio,
            horarios.fecha,
            horarios.hora
        FROM boletos
        INNER JOIN usuarios ON boletos.usuario_id = usuarios.id
        INNER JOIN horarios ON boletos.horario_id = horarios.id
        INNER JOIN rutas ON horarios.ruta_id = rutas.id
        ORDER BY boletos.id DESC
        """

        cursor.execute(sql)
        boletos = cursor.fetchall()

        cursor.close()

        return boletos

    def obtener_por_usuario(self, usuario_id):
        cursor = self.conexion.cursor(dictionary=True)

        sql = """
        SELECT 
            boletos.id,
            'Boleto' AS tipo,
            boletos.forma_pago,
            boletos.estado,
            rutas.origen,
            rutas.destino,
            rutas.precio,
            horarios.fecha,
            horarios.hora
        FROM boletos
        INNER JOIN horarios ON boletos.horario_id = horarios.id
        INNER JOIN rutas ON horarios.ruta_id = rutas.id
        WHERE boletos.usuario_id = %s
        ORDER BY boletos.id DESC
        """

        cursor.execute(sql, (usuario_id,))
        boletos = cursor.fetchall()

        cursor.close()

        return boletos