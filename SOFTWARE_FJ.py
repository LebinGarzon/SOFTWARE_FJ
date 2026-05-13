from abc import ABC, abstractmethod
import logging

logging.basicConfig(
    filename="eventos.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


class ErrorDatos(Exception):
    pass


class ErrorReserva(Exception):
    pass


class Entidad(ABC):
    def __init__(self, codigo):
        if codigo.strip() == "":
            raise ErrorDatos("El código no puede estar vacío.")
        self.codigo = codigo

    @abstractmethod
    def info(self):
        pass


class Cliente(Entidad):
    def __init__(self, codigo, nombre, correo):
        super().__init__(codigo)

        if len(nombre.strip()) < 3:
            raise ErrorDatos("El nombre debe tener mínimo 3 letras.")

        if "@" not in correo:
            raise ErrorDatos("El correo no es válido.")

        self.__nombre = nombre
        self.__correo = correo

    @property
    def nombre(self):
        return self.__nombre

    def info(self):
        return f"{self.codigo} - Cliente: {self.__nombre} - Correo: {self.__correo}"


class Servicio(Entidad):
    def __init__(self, codigo, nombre, precio):
        super().__init__(codigo)

        if precio <= 0:
            raise ErrorDatos("El precio debe ser mayor que cero.")

        self.nombre = nombre
        self.precio = precio
        self.disponible = True

    def valor_final(self, valor, iva=0, descuento=0):
        return valor * (1 + iva) * (1 - descuento)

    @abstractmethod
    def calcular_costo(self, horas, iva=0, descuento=0):
        pass

    def info(self):
        estado = "Disponible" if self.disponible else "No disponible"
        return f"{self.codigo} - {self.nombre} - ${self.precio} - {estado}"


class ReservaSala(Servicio):
    def calcular_costo(self, horas, iva=0, descuento=0):
        if horas <= 0:
            raise ErrorReserva("Las horas deben ser mayores que cero.")

        valor = self.precio * horas
        return self.valor_final(valor, iva, descuento)


class AlquilerEquipo(Servicio):
    def calcular_costo(self, horas, iva=0, descuento=0):
        if horas <= 0:
            raise ErrorReserva("Las horas deben ser mayores que cero.")

        valor = (self.precio * horas) + 10000
        return self.valor_final(valor, iva, descuento)


class Asesoria(Servicio):
    def calcular_costo(self, horas, iva=0, descuento=0):
        if horas <= 0:
            raise ErrorReserva("Las horas deben ser mayores que cero.")

        if horas >= 3:
            descuento = descuento + 0.05

        valor = self.precio * horas
        return self.valor_final(valor, iva, descuento)


class Reserva:
    def __init__(self, cliente, servicio, horas):
        if horas <= 0:
            raise ErrorReserva("La duración de la reserva no es válida.")

        self.cliente = cliente
        self.servicio = servicio
        self.horas = horas
        self.estado = "Creada"

    def info(self):
        return f"Cliente: {self.cliente.nombre} | Servicio: {self.servicio.nombre} | Horas: {self.horas} | Estado: {self.estado}"

    def confirmar(self):
        try:
            if not self.servicio.disponible:
                raise ErrorReserva("El servicio no está disponible.")

        except Exception as error:
            logging.error(f"Error al confirmar reserva: {error}")
            raise ErrorReserva("No se pudo confirmar la reserva.") from error

        else:
            self.estado = "Confirmada"
            logging.info("Reserva confirmada correctamente.")
            return "Reserva confirmada correctamente."

        finally:
            logging.info("Intento de confirmación finalizado.")

    def procesar(self):
        try:
            if self.estado != "Confirmada":
                raise ErrorReserva("La reserva debe estar confirmada antes de procesarse.")

            total = self.servicio.calcular_costo(self.horas, iva=0.19, descuento=0.10)

        except Exception as error:
            logging.error(f"Error al procesar reserva: {error}")
            raise

        else:
            logging.info(f"Reserva procesada por valor de {total}")
            return f"Reserva procesada. Total a pagar: ${total:,.0f}"

        finally:
            logging.info("Intento de procesamiento finalizado.")

    def cancelar(self):
        self.estado = "Cancelada"
        logging.info("Reserva cancelada correctamente.")
        return "Reserva cancelada correctamente."


clientes = []
servicios = []
reservas = []


def mostrar_clientes():
    if len(clientes) == 0:
        print("No hay clientes registrados.")
    else:
        for i, cliente in enumerate(clientes):
            print(i + 1, "-", cliente.info())


def mostrar_servicios():
    if len(servicios) == 0:
        print("No hay servicios registrados.")
    else:
        for i, servicio in enumerate(servicios):
            print(i + 1, "-", servicio.info())


def mostrar_reservas():
    if len(reservas) == 0:
        print("No hay reservas registradas.")
    else:
        for i, reserva in enumerate(reservas):
            print(i + 1, "-", reserva.info())


def registrar_cliente():
    codigo = input("Código del cliente: ")
    nombre = input("Nombre del cliente: ")
    correo = input("Correo del cliente: ")

    cliente = Cliente(codigo, nombre, correo)
    clientes.append(cliente)

    logging.info("Cliente registrado correctamente.")
    print("Cliente registrado correctamente.")


def crear_servicio():
    print("\nTipos de servicio")
    print("1. Reserva de sala")
    print("2. Alquiler de equipo")
    print("3. Asesoría especializada")

    tipo = input("Seleccione el tipo de servicio: ")

    codigo = input("Código del servicio: ")
    nombre = input("Nombre del servicio: ")
    precio = float(input("Precio base del servicio: "))

    if tipo == "1":
        servicio = ReservaSala(codigo, nombre, precio)
    elif tipo == "2":
        servicio = AlquilerEquipo(codigo, nombre, precio)
    elif tipo == "3":
        servicio = Asesoria(codigo, nombre, precio)
    else:
        raise ErrorDatos("Tipo de servicio no válido.")

    servicios.append(servicio)

    logging.info("Servicio creado correctamente.")
    print("Servicio creado correctamente.")


def crear_reserva():
    if len(clientes) == 0:
        raise ErrorReserva("Primero debe registrar un cliente.")

    if len(servicios) == 0:
        raise ErrorReserva("Primero debe crear un servicio.")

    print("\nSeleccione un cliente:")
    mostrar_clientes()
    pos_cliente = int(input("Número del cliente: ")) - 1

    print("\nSeleccione un servicio:")
    mostrar_servicios()
    pos_servicio = int(input("Número del servicio: ")) - 1

    horas = float(input("Cantidad de horas: "))

    cliente = clientes[pos_cliente]
    servicio = servicios[pos_servicio]

    reserva = Reserva(cliente, servicio, horas)
    reservas.append(reserva)

    logging.info("Reserva creada correctamente.")
    print("Reserva creada correctamente.")


def confirmar_reserva():
    if len(reservas) == 0:
        raise ErrorReserva("No hay reservas registradas.")

    mostrar_reservas()
    pos = int(input("Número de la reserva a confirmar: ")) - 1

    print(reservas[pos].confirmar())


def procesar_reserva():
    if len(reservas) == 0:
        raise ErrorReserva("No hay reservas registradas.")

    mostrar_reservas()
    pos = int(input("Número de la reserva a procesar: ")) - 1

    print(reservas[pos].procesar())


def cancelar_reserva():
    if len(reservas) == 0:
        raise ErrorReserva("No hay reservas registradas.")

    mostrar_reservas()
    pos = int(input("Número de la reserva a cancelar: ")) - 1

    print(reservas[pos].cancelar())


def cambiar_disponibilidad():
    if len(servicios) == 0:
        raise ErrorDatos("No hay servicios registrados.")

    mostrar_servicios()
    pos = int(input("Número del servicio: ")) - 1

    servicios[pos].disponible = False

    logging.info("Servicio marcado como no disponible.")
    print("Servicio marcado como no disponible.")


def ejecutar_seguro(funcion):
    try:
        funcion()

    except Exception as error:
        print("Error controlado:", error)
        logging.exception(error)

    finally:
        input("\nPresione ENTER para continuar...")


def menu():
    while True:
        print("\n===== SOFTWARE FJ =====")
        print("1. Registrar cliente")
        print("2. Crear servicio")
        print("3. Crear reserva")
        print("4. Confirmar reserva")
        print("5. Procesar reserva")
        print("6. Cancelar reserva")
        print("7. Ver clientes")
        print("8. Ver servicios")
        print("9. Ver reservas")
        print("10. Marcar servicio como no disponible")
        print("0. Salir")

        opcion = input("Seleccione una opción: ")

        if opcion == "1":
            ejecutar_seguro(registrar_cliente)

        elif opcion == "2":
            ejecutar_seguro(crear_servicio)

        elif opcion == "3":
            ejecutar_seguro(crear_reserva)

        elif opcion == "4":
            ejecutar_seguro(confirmar_reserva)

        elif opcion == "5":
            ejecutar_seguro(procesar_reserva)

        elif opcion == "6":
            ejecutar_seguro(cancelar_reserva)

        elif opcion == "7":
            ejecutar_seguro(mostrar_clientes)

        elif opcion == "8":
            ejecutar_seguro(mostrar_servicios)

        elif opcion == "9":
            ejecutar_seguro(mostrar_reservas)

        elif opcion == "10":
            ejecutar_seguro(cambiar_disponibilidad)

        elif opcion == "0":
            print("Programa finalizado.")
            break

        else:
            print("Opción no válida.")


menu()