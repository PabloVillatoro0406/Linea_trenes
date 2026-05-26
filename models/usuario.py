class Usuario:
    def __init__(self, conexion):
        self.conexion = conexion

    def validar_login(self, correo, password):
        cursor = self.conexion.cursor(dictionary=True)

        sql = """
        SELECT id, nombre, correo, rol
        FROM usuarios
        WHERE correo = %s AND password = %s
        """

        datos = (correo, password)

        cursor.execute(sql, datos)
        usuario = cursor.fetchone()

        cursor.close()

        return usuario

    def correo_existe(self, correo):
        cursor = self.conexion.cursor(dictionary=True)

        sql = """
        SELECT id
        FROM usuarios
        WHERE correo = %s
        """

        cursor.execute(sql, (correo,))
        usuario = cursor.fetchone()

        cursor.close()

        return usuario is not None

    def crear_cliente(self, nombre, correo, password):
        cursor = self.conexion.cursor()

        sql = """
        INSERT INTO usuarios (nombre, correo, password, rol)
        VALUES (%s, %s, %s, %s)
        """

        datos = (nombre, correo, password, "cliente")

        cursor.execute(sql, datos)
        self.conexion.commit()

        cursor.close()