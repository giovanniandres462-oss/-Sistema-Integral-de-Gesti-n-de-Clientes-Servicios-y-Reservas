#sistema integral de gestion de clientes, servicios y reservas 
#Software FJ
# sin uso de bases de datos,reservas de salas, alquiler de equipos y asesorías especializadas

#se crean librerias con ABC abstractmethod para crear clases abstractas, datetime para poner hora y fecha en el log , re expresiones regulares
from abc import ABC, abstractmethod 
from datetime import datetime
import re

#este programa no usa base de datos todo que da en lista  de memoria en el archivo log
class Logger:
    ARCHIVO = "errores_y_eventos.log"

# para definir un método estático dentro de una clase 
    @staticmethod
    def registrar(mensaje, nivel="INFORMCION"):
        # se muestra la hora y la fecha exacta donde se registra el cliente

        linea = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [{nivel}] {mensaje}\n"

        #abrir un archivo de texto y escribir una línea de información
        try:
            with open(Logger.ARCHIVO, "a", encoding="utf-8") as f:
                f.write(linea)
        # si el sistema operativo falla al escribir, atrapa el error aqui
        except OSError as e:
            print(f"No se pudo escribir log: {e}")
        # asi haiga errores o no que no me deje caer el programa y la linea siga limpia 
        finally:
            print(linea.strip())

#Excepciones personalizados los errores por nombre
class ErrorsistemaFJ(Exception):
    pass

class datosInvalidosError(ErrorsistemaFJ):
    pass

class ParametrofaltanteError(ErrorsistemaFJ):
    pass
class servicioNoDisponibleError(ErrorsistemaFJ):
    pass
class ReservaIncorrectaError(ErrorsistemaFJ):
    pass
class OperacionNoPermitidaError(ErrorsistemaFJ):
    pass
class CalculoIncosistenteError(ErrorsistemaFJ):
    pass

#clase de entidad el padre de todo abstraccion
class Entidad(ABC):
    #donde  se guarda el numero de identidad recibido como un atriuto al objeto
    def __init__(self, identidad: int):
        if not isinstance(identidad, int) or identidad <= 0:
            raise datosInvalidosError(f"ID invalido: {identidad}")
        self._id = identidad
        self._fecha_creacion = datetime.now()

# este metodo me permite leer el valor
    @property
    def id(self):
        return self._id

    # nos sirve para las clases hijas hereden la del padre
    @abstractmethod
    def describir(self):
        pass
    @abstractmethod
    def validar(self):
        pass
    def __str__(self):
        return self.describir()

#herencia 
# 1 clase cliente encapulacion con @property 
class Cliente(Entidad):
    def __init__(self, id_cliente, nombre, correo, telefono, documento):
        super().__init__(id_cliente)
        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono
        self.documento = documento
        self.validar()

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        if not valor or len(str(valor).strip()) < 3:
            raise datosInvalidosError("El nombre debe tener minimo 3 caracteres")
        self._nombre = str(valor).strip().title()

    @property
    def correo(self):
        return self._correo

    @correo.setter
    def correo(self, valor):
        if not valor or "@" not in str(valor) or "." not in str(valor):
            raise datosInvalidosError("Correo invalido:" + str(valor))
        self._correo = str(valor).strip().lower()

    @property
    def telefono(self):
        return self._telefono

    @telefono.setter
    def telefono(self, valor):
        if not re.match(r"^\d{10,10}$", str(valor)):
            raise datosInvalidosError("telefono debe tener de 10 digitos ")
        self._telefono = str(valor)

    @property
    def documento(self):
        return self._documento

    @documento.setter
    def documento(self, valor):
        if not re.match(r"^\d{8,12}$", str(valor)):
            raise datosInvalidosError("Documentos debe tener de 8 a 12 digitos")
        self._documento = str(valor)

    def validar(self):
        return True

    def describir(self):
        return "Cliente #" + str(self.id) + " | " + self.nombre + " | CC " + self.documento + " | " + self.correo + " | Tel " + self.telefono

# 2 clase  servicio
class Servicio(Entidad):
    def __init__(self, id_servicio, nombre, precio_base, disponible=True):
        super().__init__(id_servicio)
        if precio_base is None:
            raise ParametrofaltanteError("falta de precio base del servicio")
        if precio_base < 0:
            raise datosInvalidosError("El precio no puede ser negativo")
        self._nombre = nombre 
        self._precio_base = float(precio_base)
        self._disponible = bool(disponible)

    @property
    def nombre(self):
        return self._nombre

    @property
    def precio_base(self):
        return self._precio_base

    @property
    def disponible(self):
        return self._disponible

    @disponible.setter
    def disponible(self, valor):
        self._disponible = bool(valor)

    @abstractmethod
    def calcular_costo(self, *args, **kwargs):
        pass

    @abstractmethod
    def validar_parametros(self, *args, **kwargs):
        pass
    def validar(self):
        return self._precio_base >= 0 and bool(self._nombre)
    def describir(self):
        if self._disponible:
            estado = "Disponible"
        else:
            estado = "No disponible"
        return "Servicio #" + str(self.id) + " | " + self._nombre + " | Base $" + format(self._precio_base, ",.0f") + " | " + estado

#aqui se empiza el poliformismo de los tres servicios 
# A Reserva de sala

class reservaSala(Servicio):
    def __init__(self, id_servicio, capacidad, precio_hora=60000):
        super().__init__(id_servicio, "sala capacidad " + str(capacidad) + " personas", precio_hora)
        self.capacidad = capacidad
#verificar o validar los  valores del los metodos de horas y las personas
    def validar_parametros(self, horas=1, personas=1):
        if horas is None or personas is None:
            raise ParametrofaltanteError("Faltan horas o personas para la reservar la sala")
        if horas <= 0 or horas > 12:
            raise datosInvalidosError("Horas debe ser 1 a 12")
        if personas <= 0 or personas > self.capacidad:
            raise datosInvalidosError("Personas excede capacidad " + str(self.capacidad))
        return True
# define el método encargado de realizar algún cálculo financiero o de costos y **kwargs para adicionar argumentos adicionales
    def calcular_costo(self, horas=1, descuento=0.0, impuesto=0.20, **kwargs):
        try:
            self.validar_parametros(horas, kwargs.get("personas", 1))
            if not (0 <= descuento < 1):
                raise datosInvalidosError("Descuento debe ser 0 a 0.99")
            subtotal = self._precio_base * horas
            total = subtotal * (1 - descuento) * (1 + impuesto)
            if total < 0 or total > 100000000:
                raise CalculoIncosistenteError("Calculo inconsistente:" + str(total))
            return round(total, 2)
        except (datosInvalidosError, CalculoIncosistenteError) as e:
            raise ReservaIncorrectaError("Error al calculo costo sala:" + str(e)) from e

    def describir(self):
        return super().describir() + " | Sala capacidad " + str(self.capacidad)
#B alquiler de equipos 
class AlquilerEquipo(Servicio):
    def __init__(self, id_servicio, tipo_equipo, precio_dia=70000):
        super().__init__(id_servicio, "Alquiler " + tipo_equipo, precio_dia)
        self.tipo_equipo = tipo_equipo

    def validar_parametros(self, dias=1, cantidad=1):
        if dias is None or cantidad is None:
            raise ParametrofaltanteError("Faltan dias o cantidad")
        if dias <= 0 or dias > 30:
            raise datosInvalidosError("Dias debe ser 1 a 30")
        if cantidad <= 0 or cantidad > 20:
            raise datosInvalidosError("La cantidad debe ser 1 a 20")
        return True

    def calcular_costo(self, dias=1, cantidad=1, descuento=0.0, impuesto=0.19, **kwargs):
        try:
            self.validar_parametros(dias, cantidad)
            subtotal = self._precio_base * dias * cantidad
            if cantidad >= 5:
                if descuento < 0.10:
                    descuento = 0.10
            total = subtotal * (1 - descuento) * (1 + impuesto)
            return round(total, 2)
        except Exception as e:
            raise ReservaIncorrectaError("Error al calcular el costo del equipo :" + str(e)) from e

    def describir(self):
        return super().describir() + " | Equipo " + self.tipo_equipo
    
#C asesorias especializadas 
class AsesoriasEspecializada(Servicio):
    def __init__(self, id_servicio, tema, precio_hora=100000):
        super().__init__(id_servicio, "Asesoria " + tema, precio_hora)
        self.tema = tema

    def validar_parametros(self, horas=1, nivel="basico"):
        if horas is None or nivel is None:
            raise ParametrofaltanteError("faltan horas o nivel")
        if horas <= 0 or horas > 8:
            raise datosInvalidosError("Horas de asesoria 1 a 8")
        if nivel not in ["basico", "intermedio", "avanzado"]:
            raise datosInvalidosError("El nivel debe ser basico,intermedio,avanzado")
        return True

    def calcular_costo(self, horas=1, nivel="basico", descuento=0.0, impuesto=0.19, **kwargs):
        try:
            self.validar_parametros(horas, nivel)
            if nivel == "basico":
                multiplicador = 1.0
            elif nivel == "intermedio":
                multiplicador = 1.5
            else:
                multiplicador = 2.0
            subtotal = self._precio_base * horas * multiplicador
            total = subtotal * (1 - descuento) * (1 + impuesto)
            return round(total, 2)
        except Exception as e:
            raise ReservaIncorrectaError("Error al calcular costo de asesoria:" + str(e)) from e 

    def describir(self):
        return super().describir() + " | tema:" + self.tema

# clase de reserva que une el cliente con el servicio 
class Reserva(Entidad):
    ESTADOS = ["PENDIENTE", "CONFIRMADA", "CANCELADA", "COMPLETADA"]

    def __init__(self, id_reserva, cliente, servicio, duracion, **parametros):
        super().__init__(id_reserva)
        if not isinstance(cliente, Cliente):
            raise datosInvalidosError("cliente debe ser objeto cliente")
        if not isinstance(servicio, Servicio):
            raise datosInvalidosError("servicio debe ser objeto servicio")
        if duracion is None or duracion <= 0:
            raise datosInvalidosError("duracion debe ser >0")
        self.cliente = cliente
        self.servicio = servicio
        self.duracion = duracion
        self.parametros = parametros
        self.estado = "PENDIENTE"
        self.costo_total = 0.0
        self.fecha = datetime.now()

    def validar(self):
        if not self.servicio.disponible:
            raise servicioNoDisponibleError("servicio " + self.servicio.nombre + " no disponible")
        return True 

    def procesar(self):
        try:
            self.validar()
            self.costo_total = self.servicio.calcular_costo(**self.parametros)
        except servicioNoDisponibleError:
            raise
        except Exception as e:
            raise ReservaIncorrectaError("no se pudo procesar # reserva " + str(self.id)) from e
        else:
            Logger.registrar("Reserva #" + str(self.id) + " procesada. costo $" + format(self.costo_total, ",.2f"))
            return self.costo_total
        finally:
            Logger.registrar("intento de procesamiento reserva #" + str(self.id) + " Estado " + self.estado, "DEBUG")

    def confirmar(self):
        try:
            if self.estado != "PENDIENTE":
                raise OperacionNoPermitidaError("no se puede confirmar reserva en estado " + self.estado)
            self.procesar()
            self.estado = "CONFIRMADA"
        except Exception as e:
            Logger.registrar("Error al confirmar # de reserva " + str(self.id) + ":" + str(e), "ERROR")
            raise
        else:
            Logger.registrar("Reserva #" + str(self.id) + " CONFIRMADA PARA " + self.cliente.nombre)
            return True

    def cancelar(self):
        try:
            if self.estado == "CANCELADA":
                raise OperacionNoPermitidaError("la reserva ya esta cancelada")
            if self.estado == "COMPLETADA":
                raise OperacionNoPermitidaError("no se puede cancelar reserva completada")
            self.estado = "CANCELADA"
        except OperacionNoPermitidaError as e:
            Logger.registrar("error al cancelar:" + str(e), "ERROR")
            raise
        else:
            Logger.registrar("Reserva #" + str(self.id) + " CANCELADA")
            return True
    def describir(self):
        return "Reserva #" + str(self.id) + " | Cliente: " + self.cliente.nombre + " | Servicio: " + self.servicio.nombre + " | Duracion: " + str(self.duracion) + " | Costo: $" + format(self.costo_total, ",.2f") + " | Estado: " + self.estado

#sistema principal 
class SistemaFJ:
    def __init__(self):
        self.clientes = []
        self.servicios = []
        self.reservas = []
# donde se agregan los datos del cliente
    def agregar_cliente(self, cliente=None, nombre=None, correo=None, telefono=None, documento=None, id_cliente=None):
        try:
            if cliente is not None:
                nuevo = cliente
            else:
                if None in (nombre, correo, telefono, documento, id_cliente):
                    raise ParametrofaltanteError("faltan datos para crear cliente")
                nuevo = Cliente(id_cliente, nombre, correo, telefono, documento)
            for c in self.clientes:
                if c.documento == nuevo.documento:
                    raise OperacionNoPermitidaError("Documento " + nuevo.documento + " ya registrado")
            self.clientes.append(nuevo)
            Logger.registrar("Cliente registrado:" + nuevo.describir())
            return nuevo
        except ErrorsistemaFJ as e:
            Logger.registrar("Error registro cliente:" + str(e), "ERROR")
            raise
# los tipos de servicio que desea el cliente
    def agregar_servicio(self, servicio):
        try:
            if not isinstance(servicio, Servicio):
                raise datosInvalidosError("Debe ser un Servicio")
            self.servicios.append(servicio)
            Logger.registrar("Servicio agregado:" + servicio.describir())
            return servicio
        except Exception as e:
            Logger.registrar("Error agregar servicio:" + str(e), "ERROR")
            raise 

    def crear_reserva(self, id_reserva, cliente_id, servicio_id, duracion, **params):
        try:
            cliente = None
            for c in self.clientes:
                if c.id == cliente_id:
                    cliente = c
                    break
            if cliente is None:
                raise datosInvalidosError("Cliente ID " + str(cliente_id) + " no existe")
            servicio = None
            for s in self.servicios:
                if s.id == servicio_id:
                    servicio = s
                    break
            if servicio is None:
                raise datosInvalidosError("Servicio ID " + str(servicio_id) + " no existe")
            reserva = Reserva(id_reserva, cliente, servicio, duracion, **params)
            self.reservas.append(reserva)
            Logger.registrar("Reserva creada:" + reserva.describir())
            return reserva 
        except Exception as e:
            Logger.registrar("Error crear reserva: " + str(e), "ERROR")
            raise
    def listar_todo(self):
        print("numero de CLIENTES")
        for c in self.clientes:
            print(c.describir())
        print("numero de SERVICIOS")
        for s in self.servicios:
            print(s.describir())
        print("numero de RESERVAS")
        for r in self.reservas:
            print(r.describir())

# se hace simulacion de las operaciones creadas abstracción, herencia, polimorfismo, encapsulación y manejo avanzado de excepciones
def main():
    sistema = SistemaFJ()
    # agregar cliente valido
    try:
        sistema.agregar_cliente(id_cliente=1, nombre="Giovanni hernandez", correo="giovanni@gmail.com", telefono="3001234567", documento="1090123456")
    except ErrorsistemaFJ as e:
        print("N1 fallo:" + str(e))

    #cliente invalido correo invalido
    try:
        sistema.agregar_cliente(id_cliente=2, nombre="Anyelin xiomara laguado delgado", correo="anyelingmail.com", telefono="3204098600", documento="1009996667")
    except ErrorsistemaFJ as e:
        print("N2 fallo de datos " + str(e))

    #cliente valido
    try:
         sistema.agregar_cliente(id_cliente=3, nombre="Maria angelica cardenas gomez", correo="angelica@gmail.com", telefono="3009876543", documento="1000044487")
    except ErrorsistemaFJ as e:
        print("N3 fallo de datos"+str(e))

    #crear cliente invalido numero incorrecto
    try:
         sistema.agregar_cliente(id_cliente=4, nombre="Abby sthefany gelves castañeda", correo="abby@gamil.com",telefono="300834", documento="1007768591")
    except ErrorsistemaFJ as e:
        print("N4 fallo de datos "+str(e))
    #crear servicios correctos
    try:
        sistema.agregar_servicio(reservaSala(10, capacidad=20, precio_hora=50000))
        sistema.agregar_servicio(AlquilerEquipo(11, tipo_equipo="proyector 3D y parlantes ", precio_dia=140000))
        sistema.agregar_servicio(AsesoriasEspecializada(12, tema="Programacion componente practico, practica simuladas", precio_hora=100000))
    except ErrorsistemaFJ as e:
        print("N3 fallo:" + str(e))

    # servicios incorrecto precio por hora negativo
    try:
        sistema.agregar_servicio(reservaSala(101, capacidad=15, precio_hora=-50000))
    except ErrorsistemaFJ as e:
        print("N5 precio_hora negativo")

    #Reserva de sala correcta
    try:
        r1 = sistema.crear_reserva(150, cliente_id=1, servicio_id=10, duracion=2, horas=2, descuento=0.7)
        r1.confirmar()
        print("N5.1 OK:" + r1.describir())
    except ErrorsistemaFJ as e:
        print("N6 fallo:" + str(e))
    # Reserva incorrecta exceso de personas
    try:
        r2 = sistema.crear_reserva(151, cliente_id=2, servicio_id=10, duracion=4, horas=4, personas=30)
        r2.confirmar()
    except ErrorsistemaFJ as e:
        print("N7 exceso capacidad de personas " + str(e))

    # Reserva de equipo y cancelacion
    try:
        r3 = sistema.crear_reserva(152, cliente_id=3, servicio_id=11, duracion=4, dias=4, cantidad=2)
        r3.confirmar()
        print("N7.1 ok:" + r3.describir())
        r3.cancelar()
        print("N7.2 ok cancelado")
        r3.cancelar()
    except ErrorsistemaFJ as e:
        print("N7.3 fallo como se esperaba: " + str(e))

    #asesoria especializada servicio no disponible 
    try:
        serv = None
        for s in sistema.servicios:
            if s.id == 12:
                serv = s
                break
        serv.disponible = False
        r4 = sistema.crear_reserva(153, cliente_id=4, servicio_id=12, duracion=4, horas=4, nivel="avanzado")
        r4.confirmar()
    except ErrorsistemaFJ as e:
        print("N8.1 fallo (no disponible):" + str(e))
    finally:
        serv.disponible = True
        print("N8.2 Servicio reactivado ")

    try:
        r5 = sistema.crear_reserva(154, cliente_id=1, servicio_id=12, duracion=4, horas=4, nivel="avanzado")
        r5.confirmar()
        print("N9 OK:" + r5.describir())
    except ErrorsistemaFJ as e:
        print("N9 fallo:" + str(e))

    # total de todos los servicios de los 2 clientes
    try:
        total = 0
        for r in sistema.reservas:
            if r.estado == "CONFIRMADA":
                total = total + r.costo_total
    except Exception as e:
        print("Error sumando:" + str(e))
    else:
        print("N total de reservas confirmadas:$" + format(total, ",.2f"))
    finally:
        print("fin del calculo, sistema sigue activo")

    sistema.listar_todo()
    print("N revisar el archivo de errores y eventos.log")
    print("sistema sin caerse, manejo de excepciones ok")

if __name__ == "__main__":
    main()


