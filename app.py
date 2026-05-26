from flask import Flask, render_template, request, redirect, session
from database.conexion import obtener_conexion
from models.ruta import Ruta
from models.horario import Horario
from models.boleto import Boleto
from models.reserva import Reserva
from models.usuario import Usuario

app = Flask(__name__)
app.secret_key = "clave_secreta_trenes"


def es_admin():
    return "usuario_rol" in session and session["usuario_rol"] == "admin"


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/admin")
def admin():
    if not es_admin():
        return redirect("/login")

    return render_template("admin.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        correo = request.form["correo"]
        password = request.form["password"]

        conexion = obtener_conexion()
        usuario_obj = Usuario(conexion)

        usuario = usuario_obj.validar_login(correo, password)

        conexion.close()

        if usuario:
            session["usuario_id"] = usuario["id"]
            session["usuario_nombre"] = usuario["nombre"]
            session["usuario_rol"] = usuario["rol"]

            return redirect("/")

        return render_template("login.html", mensaje="Correo o contraseña incorrectos")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        nombre = request.form["nombre"]
        correo = request.form["correo"]
        password = request.form["password"]

        conexion = obtener_conexion()
        usuario_obj = Usuario(conexion)

        if usuario_obj.correo_existe(correo):
            conexion.close()
            return render_template("registro.html", mensaje="Este correo ya está registrado.")

        usuario_obj.crear_cliente(nombre, correo, password)

        conexion.close()

        return redirect("/login")

    return render_template("registro.html")


@app.route("/rutas", methods=["GET", "POST"])
def rutas():
    if not es_admin():
        return redirect("/login")

    conexion = obtener_conexion()
    ruta_obj = Ruta(conexion)

    if request.method == "POST":
        origen = request.form["origen"]
        destino = request.form["destino"]
        precio = request.form["precio"]

        ruta_obj.crear(origen, destino, precio)

        conexion.close()
        return redirect("/rutas")

    rutas = ruta_obj.obtener_todas()

    conexion.close()

    return render_template("rutas.html", rutas=rutas)


@app.route("/rutas/editar/<int:id>", methods=["GET", "POST"])
def editar_ruta(id):
    if not es_admin():
        return redirect("/login")

    conexion = obtener_conexion()
    ruta_obj = Ruta(conexion)

    if request.method == "POST":
        origen = request.form["origen"]
        destino = request.form["destino"]
        precio = request.form["precio"]

        ruta_obj.actualizar(id, origen, destino, precio)

        conexion.close()
        return redirect("/rutas")

    ruta = ruta_obj.obtener_por_id(id)

    conexion.close()

    return render_template("editar_ruta.html", ruta=ruta)


@app.route("/rutas/eliminar/<int:id>")
def eliminar_ruta(id):
    if not es_admin():
        return redirect("/login")

    conexion = obtener_conexion()
    ruta_obj = Ruta(conexion)

    ruta_obj.eliminar(id)

    conexion.close()

    return redirect("/rutas")


@app.route("/horarios", methods=["GET", "POST"])
def horarios():
    if not es_admin():
        return redirect("/login")

    conexion = obtener_conexion()

    ruta_obj = Ruta(conexion)
    horario_obj = Horario(conexion)

    if request.method == "POST":
        ruta_id = request.form["ruta_id"]
        fecha = request.form["fecha"]
        hora = request.form["hora"]
        asientos_disponibles = request.form["asientos_disponibles"]

        horario_obj.crear(ruta_id, fecha, hora, asientos_disponibles)

        conexion.close()
        return redirect("/horarios")

    rutas = ruta_obj.obtener_todas()
    horarios = horario_obj.obtener_todos()

    conexion.close()

    return render_template("horarios.html", rutas=rutas, horarios=horarios)


@app.route("/horarios/editar/<int:id>", methods=["GET", "POST"])
def editar_horario(id):
    if not es_admin():
        return redirect("/login")

    conexion = obtener_conexion()

    ruta_obj = Ruta(conexion)
    horario_obj = Horario(conexion)

    if request.method == "POST":
        ruta_id = request.form["ruta_id"]
        fecha = request.form["fecha"]
        hora = request.form["hora"]
        asientos_disponibles = request.form["asientos_disponibles"]

        horario_obj.actualizar(id, ruta_id, fecha, hora, asientos_disponibles)

        conexion.close()
        return redirect("/horarios")

    rutas = ruta_obj.obtener_todas()
    horario = horario_obj.obtener_por_id(id)

    conexion.close()

    return render_template("editar_horario.html", rutas=rutas, horario=horario)


@app.route("/horarios/eliminar/<int:id>")
def eliminar_horario(id):
    if not es_admin():
        return redirect("/login")

    conexion = obtener_conexion()

    horario_obj = Horario(conexion)
    horario_obj.eliminar(id)

    conexion.close()

    return redirect("/horarios")


@app.route("/comprar", methods=["GET", "POST"])
def comprar():
    if "usuario_id" not in session:
        return redirect("/login")

    conexion = obtener_conexion()
    boleto_obj = Boleto(conexion)

    if request.method == "POST":
        if "acepta_no_reintegro" not in request.form:
            conexion.close()
            return "Debes aceptar que no habrá reintegro del boleto para continuar."

        horario_id = request.form["horario_id"]
        forma_pago = request.form["forma_pago"]
        usuario_id = session["usuario_id"]

        boleto_id = boleto_obj.comprar(horario_id, forma_pago, usuario_id)

        if boleto_id:
            boleto = boleto_obj.obtener_por_id(boleto_id)
            conexion.close()

            if forma_pago == "Transferencia bancaria":
                return render_template("pago_transferencia.html", boleto=boleto)

            return redirect(f"/comprobante/{boleto_id}")

        conexion.close()
        return "No hay asientos disponibles para este horario."

    horarios = boleto_obj.obtener_horarios_disponibles()

    conexion.close()

    return render_template("comprar.html", horarios=horarios)


@app.route("/confirmar-pago/<int:boleto_id>", methods=["POST"])
def confirmar_pago(boleto_id):
    conexion = obtener_conexion()
    boleto_obj = Boleto(conexion)

    boleto_obj.marcar_como_pagado(boleto_id)

    conexion.close()

    return redirect(f"/comprobante/{boleto_id}")


@app.route("/comprobante/<int:boleto_id>")
def comprobante(boleto_id):
    conexion = obtener_conexion()
    boleto_obj = Boleto(conexion)

    boleto = boleto_obj.obtener_por_id(boleto_id)

    conexion.close()

    return render_template("comprobante.html", boleto=boleto)


@app.route("/boletos")
def boletos():
    if not es_admin():
        return redirect("/login")

    conexion = obtener_conexion()
    boleto_obj = Boleto(conexion)

    boletos = boleto_obj.obtener_todos()

    conexion.close()

    return render_template("boletos.html", boletos=boletos)


@app.route("/reservar", methods=["GET", "POST"])
def reservar():
    if "usuario_id" not in session:
        return redirect("/login")

    conexion = obtener_conexion()
    reserva_obj = Reserva(conexion)

    if request.method == "POST":
        horario_id = request.form["horario_id"]
        forma_pago = "Pago pendiente en caja"
        usuario_id = session["usuario_id"]

        reserva_id = reserva_obj.crear(horario_id, forma_pago, usuario_id)

        conexion.close()

        if reserva_id:
            return render_template("reserva_confirmada.html")
        else:
            return "No hay asientos disponibles para este horario."

    horarios = reserva_obj.obtener_horarios_disponibles()

    conexion.close()

    return render_template("reservar.html", horarios=horarios)


@app.route("/reservas")
def reservas():
    if not es_admin():
        return redirect("/login")

    conexion = obtener_conexion()
    reserva_obj = Reserva(conexion)

    reservas = reserva_obj.obtener_todas()

    conexion.close()

    return render_template("reservas.html", reservas=reservas)


@app.route("/reservas/cancelar/<int:id>")
def cancelar_reserva(id):
    if not es_admin():
        return redirect("/login")

    conexion = obtener_conexion()
    reserva_obj = Reserva(conexion)

    reserva_obj.cancelar(id)

    conexion.close()

    return redirect("/reservas")


@app.route("/mis-ordenes")
def mis_ordenes():
    if "usuario_id" not in session:
        return redirect("/login")

    conexion = obtener_conexion()

    boleto_obj = Boleto(conexion)
    reserva_obj = Reserva(conexion)

    usuario_id = session["usuario_id"]

    boletos = boleto_obj.obtener_por_usuario(usuario_id)
    reservas = reserva_obj.obtener_por_usuario(usuario_id)

    ordenes = boletos + reservas

    conexion.close()

    return render_template("mis_ordenes.html", ordenes=ordenes)


@app.route("/mis-ordenes/cancelar-reserva/<int:id>")
def cancelar_mi_reserva(id):
    if "usuario_id" not in session:
        return redirect("/login")

    conexion = obtener_conexion()
    reserva_obj = Reserva(conexion)

    reserva_obj.cancelar_por_usuario(id, session["usuario_id"])

    conexion.close()

    return redirect("/mis-ordenes")


if __name__ == "__main__":
    app.run(debug=True)