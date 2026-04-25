import csv
import random
import os

random.seed(42)

PLANTILLAS = {

    "Technical issue": {
        "subjects": [
            "El dispositivo no enciende", "La aplicacion se cierra sola", "No puedo conectarme a internet",
            "Error al instalar el programa", "Pantalla azul de error", "La impresora no funciona",
            "La computadora esta muy lenta", "El wifi se desconecta solo", "No puedo iniciar sesion",
            "Error al iniciar el sistema", "La pantalla parpadea", "El teclado no responde",
            "El mouse no es detectado", "No hay audio", "La camara no funciona",
            "El sistema se congela", "La bateria se agota rapido", "El equipo se calienta mucho",
            "Fallo en la actualizacion del driver", "Error de conexion a la red",
            "Error en la aplicacion", "El programa no carga", "Problema de compatibilidad",
            "La actualizacion de firmware fallo",
        ],
        "descriptions": [
            "Mi dispositivo dejo de funcionar de repente y no enciende. Presione el boton varias veces pero nada.",
            "La aplicacion se cierra sola cada vez que intento abrirla. Aparece un mensaje de error inesperado.",
            "No puedo conectarme a internet. El wifi aparece conectado pero ninguna pagina carga.",
            "Al intentar instalar el programa me aparece un error al 75 por ciento de la instalacion.",
            "Me aparece una pantalla azul con codigo de error y la computadora se reinicia sola.",
            "Mi impresora no imprime los documentos. Aparece en linea pero los trabajos quedan en cola.",
            "La computadora esta extremadamente lenta. Abrir cualquier programa tarda varios minutos.",
            "El wifi se desconecta cada pocos minutos y tengo que reconectarlo manualmente.",
            "No puedo iniciar sesion en mi cuenta. El sistema dice que mi contrasena es incorrecta.",
            "Cada vez que enciende la computadora aparece un error que dice que falta un archivo del sistema.",
            "La pantalla parpadea y muestra lineas horizontales. Esto empezo despues de la ultima actualizacion.",
            "El teclado dejo de responder. Algunas teclas no funcionan y no puedo escribir correctamente.",
            "La computadora no detecta mi mouse externo. Ayer funcionaba bien pero hoy no lo reconoce.",
            "No sale audio por los parlantes. En la configuracion todo parece estar activo pero no hay sonido.",
            "La camara web no es reconocida por la computadora. El administrador de dispositivos muestra un error.",
            "El sistema se congela durante unos 30 segundos y luego sigue. Esto pasa varias veces al dia.",
            "La bateria de mi laptop se descarga de 100 a 0 en menos de 2 horas con uso normal.",
            "La laptop se calienta muchisimo durante el uso normal. El ventilador hace mucho ruido.",
            "Despues de actualizar el driver mi tarjeta grafica dejo de funcionar bien. Los juegos cierran solos.",
            "No puedo conectarme a la red de la empresa. Me aparece error de autenticacion al ingresar mis datos.",
            "Encontre un error en el programa donde la funcion de guardar no funciona con caracteres especiales.",
            "La aplicacion muestra una pantalla de carga pero nunca termina de abrir. Espere mas de 10 minutos.",
            "Mi nuevo dispositivo no es compatible con la version actual. Necesito ayuda con la configuracion.",
            "La actualizacion de firmware de mi dispositivo fallo a mitad del proceso. Quedo en modo recovery.",
        ],
    },

    "Billing inquiry": {
        "subjects": [
            "Me cobraron un monto incorrecto", "Me descontaron dos veces", "No recibi mi factura",
            "Mi pago no fue procesado", "Pregunta sobre mi estado de cuenta", "Cargo inesperado en mi cuenta",
            "No reconozco este cargo", "Mi cuenta mensual esta mal", "Mi pago fue rechazado",
            "Actualizar datos de facturacion", "Pregunta sobre ciclo de facturacion",
            "Me cobraron de mas en la ultima factura", "Me descontaron dos veces con la tarjeta",
            "No me acreditaron mi pago", "Necesito actualizar direccion de facturacion",
            "Pregunta sobre el impuesto cobrado", "No me aplicaron el descuento", "Cambio de precio sin aviso",
            "Pregunta sobre facturacion anual", "No recibi mi reembolso",
            "Disputa de cargo por mora", "Cargo de renovacion automatica", "Solicitar recibo de pago",
            "Pregunta sobre saldo de cuenta",
        ],
        "descriptions": [
            "Me cobraron un monto incorrecto en mi ultimo recibo. Deberian cobrarme el plan basico pero me cargaron el premium.",
            "Mi tarjeta fue cobrada dos veces este mes por la misma suscripcion. Necesito que me devuelvan uno de los cargos.",
            "No he recibido mi factura de este mes. La necesito para los registros contables de mi empresa.",
            "Mi pago no fue procesado aunque si me descontaron de la tarjeta. La cuenta todavia aparece como impaga.",
            "Tengo una pregunta sobre un concepto en mi estado de cuenta. Hay un cargo que no entiendo.",
            "Aparecio un cargo inesperado en mi cuenta este mes que antes no estaba. Nadie me informo de este cobro.",
            "Veo un cargo en mi cuenta que no reconozco. No autorice esta transaccion.",
            "Mi factura mensual esta mas alta de lo normal. El mes pasado era veinte dolares y ahora son treinta y cinco.",
            "Mi pago esta siendo rechazado aunque tengo fondos suficientes. Mi tarjeta esta vigente y no esta vencida.",
            "Necesito actualizar mis datos de facturacion. Mi tarjeta de credito vencio y tengo un numero nuevo.",
            "Necesito que me expliquen mi ciclo de facturacion. Me cobraron el dia 15 pero creia que era el primero.",
            "Me cobraron de mas en mi ultima factura. El monto no coincide con el precio acordado en mi contrato.",
            "Me descontaron dos veces el mismo cargo. Por favor anulen el cobro duplicado lo antes posible.",
            "Realize un pago hace dos semanas pero no fue acreditado a mi cuenta. El dinero ya salio de mi banco.",
            "Me mude y necesito actualizar mi direccion de facturacion. Por favor cambien mis datos en el sistema.",
            "Tengo una duda sobre el impuesto que aparece en mi factura. El porcentaje parece mas alto de lo que deberia.",
            "Me registre con un descuento promocional pero no me lo aplicaron en mi primera factura.",
            "El precio de mi suscripcion cambio sin ninguna notificacion. Subio diez dolares este mes.",
            "Tengo un plan de facturacion anual y necesito saber cuando es mi proximo pago.",
            "Me prometieron un reembolso hace dos semanas pero el dinero no ha aparecido en mi cuenta.",
            "Recibi un cargo por mora pero mi pago fue enviado a tiempo. Por favor eliminen ese cargo.",
            "Me cobraron una renovacion automatica que habia cancelado. Solicito la devolucion de ese dinero.",
            "Necesito un recibo de mi ultimo pago para incluirlo en mi informe de gastos.",
            "Necesito una aclaracion sobre mi saldo actual. El monto que aparece no me parece correcto.",
        ],
    },

    "Product inquiry": {
        "subjects": [
            "Pregunta sobre las funciones del producto", "Como usar el producto", "Compatibilidad del producto",
            "Informacion de garantia", "Especificaciones tecnicas", "Como funciona esta opcion",
            "Colores disponibles", "Opciones de actualizacion", "Comparacion de productos",
            "Accesorios disponibles", "Disponibilidad del producto", "Solicitar manual de usuario",
            "Guia de configuracion", "Pregunta sobre integraciones", "Opciones de plan disponibles",
            "Disponibilidad de funcion", "Capacidad de almacenamiento", "Soporte de idiomas",
            "Dimensiones del producto", "Compatibilidad con sistemas operativos",
            "Compra por volumen", "Pregunta sobre version de prueba", "Informacion de actualizacion",
            "Cobertura del servicio",
        ],
        "descriptions": [
            "Me gustaria saber mas sobre las funciones incluidas en el plan premium. Que beneficios adicionales ofrece comparado con el basico.",
            "No se como usar la nueva funcion que agregaron en la ultima actualizacion. Me pueden explicar como funciona.",
            "Quiero saber si este producto es compatible con mi sistema operativo actual. Estoy usando Windows 11.",
            "Necesito informacion sobre la garantia de mi producto. Cuanto tiempo dura y que cubre.",
            "Necesito las especificaciones tecnicas completas del producto que me interesa comprar.",
            "No entiendo como funciona la copia de seguridad automatica. Se ejecuta sola en segundo plano.",
            "Que opciones de color estan disponibles para este producto. En la pagina solo veo dos colores.",
            "Quiero saber que opciones de actualizacion hay para mi plan actual. Necesito mas almacenamiento.",
            "Me pueden ayudar a comparar dos de sus productos. Estoy decidiendo entre la version estandar y la profesional.",
            "Que accesorios son compatibles con mi dispositivo. Busco una funda y cables adicionales.",
            "Este producto esta en stock y disponible para entrega inmediata. Lo necesito en los proximos tres dias.",
            "Necesito una copia del manual de usuario de mi producto. No lo encuentro en la pagina web.",
            "Necesito una guia paso a paso para configurar el producto por primera vez.",
            "Este producto se puede integrar con aplicaciones de terceros. Necesito que funcione con Slack y Google Drive.",
            "Que opciones de plan hay disponibles. Necesito algo para un equipo pequeno de cinco personas.",
            "El modo sin conexion esta disponible en la version movil de la aplicacion.",
            "Necesito saber las opciones de capacidad de almacenamiento disponibles. Viene en 128GB y 256GB.",
            "La aplicacion tiene soporte para varios idiomas. La necesito en espanol y portugues.",
            "Cuales son las dimensiones exactas y el peso del producto. Necesito verificar si cabe en un espacio especifico.",
            "El software es compatible con Mac y Windows al mismo tiempo.",
            "Me interesa comprar el producto en cantidad para mi empresa. Que descuentos hay para pedidos grandes.",
            "Hay una version de prueba gratuita disponible. Quiero probar el software antes de comprarlo.",
            "Que funciones nuevas se agregaron en la ultima actualizacion del producto.",
            "Necesito saber si su servicio esta disponible en mi pais. Estoy ubicado en Guatemala.",
        ],
    },

    "Refund request": {
        "subjects": [
            "Muy decepcionada con el servicio", "La calidad del producto es pesima", "Atencion al cliente horrible",
            "El servicio no es lo que dijeron", "Muy insatisfecha con mi compra", "El personal fue muy grosero",
            "Espere demasiado para que me atendieran", "Publicidad enganosa", "El producto se rompio en una semana",
            "El servicio empeoro mucho", "Ignoraron mi queja", "La funcion prometida nunca llego",
            "El paquete llego danado", "Me enviaron el producto equivocado", "La entrega llego muy tarde",
            "El producto no funciona como anunciaron", "El equipo de soporte fue inutil",
            "Problema grave de calidad", "Descripcion del producto enganosa", "Muy mala experiencia en general",
            "La suscripcion no vale lo que pague", "Queja por caida del servicio", "Problemas repetidos sin solucion",
            "El peor servicio que he recibido",
        ],
        "descriptions": [
            "Estoy muy decepcionada con la calidad del servicio que recibi. El producto no funciona como anunciaron y me siento enganada.",
            "El producto que recibi es de pesima calidad. Dejo de funcionar despues de solo una semana de uso normal.",
            "Tuve una experiencia muy desagradable con su equipo de atencion al cliente. El agente fue grosero y no ayudo en nada.",
            "El servicio al que me suscribi es completamente diferente a lo que describen en su pagina web. Me siento enganada.",
            "Estoy muy insatisfecha con mi compra reciente. El producto llego roto y no sirve.",
            "La persona con la que hable fue muy irrespetuosa y desinteresada. Ese trato no es aceptable.",
            "Estuve esperando mas de dos horas para hablar con un agente de soporte. Ese tiempo de espera es inaceptable.",
            "Su publicidad dice que el producto puede hacer cosas que simplemente no puede. Eso es publicidad enganosa.",
            "Mi producto se rompio despues de solo una semana de uso normal. La calidad es muy mala para el precio que pague.",
            "La calidad de su servicio ha caido mucho en los ultimos meses. Estoy muy decepcionada.",
            "Envie una queja hace tres semanas y no he recibido ninguna respuesta. Ignoraron completamente mi problema.",
            "Me prometieron que una funcion estaria disponible el mes pasado pero sigue sin aparecer. Eso es inaceptable.",
            "Mi paquete llego con danos significativos. La caja estaba aplastada y el producto adentro estaba roto.",
            "Recibi el producto equivocado en mi pedido. Pedi el modelo azul pero me enviaron el rojo.",
            "Mi entrega llego tres semanas tarde. Necesitaba el producto para un evento importante que ya paso.",
            "El producto no funciona como anunciaron para nada. El rendimiento no se parece en nada a lo prometido.",
            "Su equipo de soporte no sirvio de nada. Me siguieron transfiriendo sin resolver nada.",
            "Hay un problema grave de calidad con este producto. Tiene varios defectos visibles.",
            "La descripcion del producto en su pagina es muy enganosa. El producto real es bastante diferente.",
            "Esta ha sido mi peor experiencia con cualquier empresa. Varios problemas quedaron sin resolver durante semanas.",
            "Mi suscripcion premium no ha entregado ninguno de los beneficios prometidos. Quiero dejar una queja formal.",
            "Su servicio ha estado caido por 12 horas afectando mis operaciones. Eso es completamente inaceptable.",
            "He reportado el mismo problema cinco veces y nunca ha sido resuelto correctamente. Estoy muy frustrada.",
            "Esta es la peor experiencia de atencion al cliente que he tenido. Voy a compartir esta experiencia publicamente.",
        ],
    },

    "Cancellation request": {
        "subjects": [
            "Cancelar mi suscripcion", "Cerrar mi cuenta", "Darme de baja del servicio",
            "Cancelar renovacion automatica", "Detener mi membresia", "Terminar contrato anticipadamente",
            "Cancelar pedido pendiente", "Terminar acuerdo de servicio", "Eliminar mi perfil",
            "Cancelar todos los cargos futuros", "Desactivar mi cuenta", "Cancelar suscripcion de prueba",
            "Salir del servicio", "Cancelar antes de la fecha de renovacion", "Detener todos los servicios",
            "Eliminar mi cuenta permanentemente", "Cancelar solicitud de actualizacion",
            "Retirarme del plan", "Cancelar servicio de inmediato", "Terminar suscripcion hoy",
            "Cancelar y solicitar reembolso", "Pausar o cancelar suscripcion",
            "Cancelar cuenta empresarial", "Detener pago recurrente",
        ],
        "descriptions": [
            "Quisiera cancelar mi suscripcion de inmediato. Por favor procesen la cancelacion y no me cobren mas.",
            "Quiero cerrar mi cuenta completamente. Por favor eliminen toda mi informacion personal y detengan todos los servicios.",
            "Quiero darme de baja de su servicio. Ya no lo necesito y deseo cancelar mi membresia.",
            "Por favor cancelen la renovacion automatica de mi suscripcion. No quiero que me cobren el proximo mes.",
            "Quiero detener mi membresia con efecto inmediato. Por favor confirmenme cuando la cancelacion este lista.",
            "Necesito terminar mi contrato antes de tiempo. Entiendo que puede haber un cargo pero necesito cancelar.",
            "Quiero cancelar el pedido que hice ayer. Todavia no ha sido enviado asi que por favor cancélenlo.",
            "Deseo dar por terminado mi acuerdo de servicio. Por favor envienme una confirmacion por escrito.",
            "Quiero que eliminen mi perfil de su plataforma. Por favor borren mi cuenta y todos mis datos.",
            "Por favor cancelen todos los cargos futuros a mi cuenta. Estoy cancelando el servicio y no autorizo mas pagos.",
            "Necesito desactivar mi cuenta. Encontre un servicio alternativo que se adapta mejor a mis necesidades.",
            "Me registre en la prueba gratuita pero no quiero continuar. Por favor cancelen antes de que termine el periodo.",
            "Quiero salir de su servicio. Por favor eliminen mi informacion del sistema y detengan toda comunicacion.",
            "Mi suscripcion se renueva en cinco dias y quiero cancelar antes para que no me cobren.",
            "Quiero detener todos los servicios asociados a mi cuenta. Por favor cancelen todo con efecto inmediato.",
            "Por favor eliminen mi cuenta permanentemente y todos mis datos. Ya no quiero usar este servicio.",
            "Quiero cancelar la actualizacion que solicite la semana pasada. Por favor regresen mi cuenta al plan basico.",
            "Necesito retirarme de mi plan actual. Por favor bajen mi cuenta y cancelen el servicio premium.",
            "Por favor cancelen mi servicio de inmediato. Necesito que esto se haga hoy sin demoras.",
            "Quiero terminar mi suscripcion hoy. Por favor confirmen la cancelacion y detengan el cobro.",
            "Quiero cancelar y recibir un reembolso por el periodo actual ya que no he usado el servicio.",
            "Necesito pausar o cancelar mi suscripcion. Voy a viajar y no necesitare el servicio por 3 meses.",
            "Necesito cancelar mi cuenta empresarial. La empresa decidio cambiar a otro proveedor.",
            "Por favor detengan el pago recurrente en mi cuenta. Estoy cancelando el servicio.",
        ],
    },
}

APERTURAS = [
    "", "Hola, ", "Buenos dias, ", "Buenas tardes, ", "A quien corresponda, ",
    "Les escribo porque ", "Necesito ayuda porque ", "Me comunico con ustedes porque ",
    "Espero que puedan ayudarme. ", "Los contacto porque ", "Tengo un problema urgente. ",
    "Necesito ayuda con lo siguiente. ",
]

CIERRES = [
    "", " Por favor ayudenme a resolver esto.", " Necesito que lo solucionen lo antes posible.",
    " Gracias por su ayuda.", " Agradezco su pronta respuesta.",
    " Por favor revisen esto con urgencia.", " Espero su respuesta.",
    " Por favor solucionen este problema rapido.", " Estoy esperando una respuesta.",
    " Gracias de antemano.", " Por favor comuniquense conmigo pronto.",
]

DETALLES = [
    "", " Soy cliente desde hace mas de dos anos.",
    " Es la primera vez que tengo este problema.",
    " Lo he intentado varias veces sin exito.",
    " Esto esta afectando mi trabajo bastante.",
    " Ya reinicie el dispositivo.",
    " Revise todas las configuraciones pero no encuentro solucion.",
    " Esto empezo despues de la ultima actualizacion.",
    " Otras personas en mi equipo tienen el mismo problema.",
    " Necesito que esto se resuelva antes de fin de semana.",
    " Adjunto capturas de pantalla para que puedan ver el problema.",
    " Es la tercera vez que contacto por esto.",
    " El problema ocurre en varios dispositivos.",
    " Ya intente los pasos de solucion de su pagina web.",
    " Este problema inicio el lunes pasado.",
]


def generar_ticket(categoria, plantillas):
    asunto   = random.choice(plantillas["subjects"])
    desc_base = random.choice(plantillas["descriptions"])
    apertura = random.choice(APERTURAS)
    cierre   = random.choice(CIERRES)
    detalle  = random.choice(DETALLES)
    descripcion = apertura + desc_base + detalle + cierre
    return asunto, descripcion, categoria


def generar_dataset(n_por_clase=1800):
    filas = []
    ticket_id = 1
    for cat_key, plantillas in PLANTILLAS.items():
        for _ in range(n_por_clase):
            asunto, descripcion, _ = generar_ticket(cat_key, plantillas)
            filas.append({
                "Ticket ID":          ticket_id,
                "Ticket Type":        cat_key,
                "Ticket Subject":     asunto,
                "Ticket Description": descripcion,
            })
            ticket_id += 1
    random.shuffle(filas)
    return filas


def main():
    ruta = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "data", "customer_support_tickets.csv"
    )
    filas = generar_dataset(n_por_clase=1800)

    campos = ["Ticket ID", "Ticket Type", "Ticket Subject", "Ticket Description"]
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()
        writer.writerows(filas)

    print(f"Dataset generado: {len(filas)} instancias en {ruta}")
    from collections import Counter
    conteo = Counter(r["Ticket Type"] for r in filas)
    for cat, n in sorted(conteo.items()):
        print(f"  {cat}: {n}")


if __name__ == "__main__":
    main()
