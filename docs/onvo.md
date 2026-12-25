# ONVO en Odoo 20

## Módulos y alcance

| Módulo | Responsabilidad | Instalación |
| --- | --- | --- |
| `payment_onvo_pay_api` | Llamadas HTTPS, importes en unidades menores y verificación de firmas | Dependencia de tarjetas |
| `payment_onvo_pay_card` | Proveedor existente `onvopaycard`, checkout alojado, conciliación y soporte de tokens anteriores | Instalar para cobrar con tarjetas |
| `payment_onvo_pay_sinpe` | Método independiente SINPE Móvil en el mismo proveedor | Opcional, solo CRC |

El conector de tarjetas es un fork de FacturaOdooCR.com mantenido por mangrovex bajo la licencia OPL-1. Los dos componentes nuevos son de mangrovex. Se comprobaron los nombres en el proyecto y en los árboles locales de Community y Enterprise. La búsqueda pública de nombres equivalentes no garantiza su disponibilidad en todos los repositorios de terceros.

La [ficha de Odoo 20](https://apps.odoo.com/apps/modules/20.0/payment_onvo) sirvió de referencia para delegar la captura de datos a ONVO. Las siete fichas de Odoo 19 y la portada del proveedor solicitaron verificación de navegador. El contrato técnico procede de la [documentación de Checkout](https://docs.onvopay.com/checkout/one-time-links), el [esquema OpenAPI](https://docs.onvopay.com/openapi.yaml), los [eventos](https://docs.onvopay.com/webhooks/events) y la [verificación de firmas](https://docs.onvopay.com/webhooks/verify-signatures).

## Dónde encontrar cada función

La API aporta el modelo abstracto `onvo.checkout.mixin` en `models/`. Las transacciones y el asistente de prueba lo usan para crear y consultar sesiones. El cliente HTTP se trasladó a `payment_onvo_pay_api.services.client`. Actualiza las importaciones externas que usaban `payment_onvo_pay_api.client`. Instalarlo solo requiere el módulo base de Odoo y la biblioteca Python `requests`. No crea un menú ni un proveedor de pago. Tarjetas añade el proveedor y utiliza el cliente para crear sesiones, comprobar intenciones y verificar notificaciones.

En **Proveedores de pago → ONVO → Métodos de pago**, la extensión de SINPE añade una fila llamada **SINPE Móvil**. Se crea desactivada en cada proveedor de ONVO, incluso si ya existían copias antes de instalar la extensión. La actualización respeta las activaciones existentes. Para verla al pagar, activa la fila y usa una operación en CRC. En USD se oculta la opción directa de SINPE Móvil. Si el proveedor se archiva, revisa los métodos al reactivarlo.

En esa misma lista, **ONVO Checkout** viene desactivado. Actívalo si quieres que ONVO elija los métodos que muestra según la cuenta, moneda y dispositivo. Esta opción omite `paymentMethodTypes`. ONVO podría mostrar SINPE aunque hayas desactivado su botón en Odoo. Si necesitas limitar el cobro a tarjeta, deja desactivado el método general y usa el de tarjeta.

Para probar el checkout como administrador, activa el proveedor en modo de prueba con su clave de prueba y un sitio HTTPS en el puerto 443. En **ONVO Checkout → Probar ONVO Checkout**, elige CRC 1.000 o USD 1, crea el enlace, completa la simulación y vuelve al asistente para **Consultar resultado**. La prueba no genera facturas, transacciones contables ni pedidos.

En **Configuración** se registran las claves. La pestaña **Cargos automáticos** solo corresponde a las tarjetas autorizadas previamente.

## Instalación y actualización

1. Respalda la base y el filestore. Ensaya en una copia con tareas de cobro desactivadas. Si procede del antiguo nombre `payment_onvopaycard`, sigue primero [el renombrado](renombrado.md).
2. Para una base nueva instala `payment_onvo_pay_card` o directamente `payment_onvo_pay_sinpe`. Para actualizar la versión 20.0.1.0.0 ejecuta `odoo-bin -c CONFIG -d BASE -i payment_onvo_pay_api -u payment_onvo_pay_card --stop-after-init`. La migración cambia el formulario de los proveedores existentes y conserva el identificador técnico. El antiguo formulario y la ruta que recibía datos de tarjeta se retiran. Adapta cualquier cliente externo que usara esa ruta.
   Si ya están instalados los tres módulos, actualízalos juntos con `odoo-bin -c CONFIG -d BASE -u payment_onvo_pay_api,payment_onvo_pay_card,payment_onvo_pay_sinpe --stop-after-init`. Si no usas SINPE, omite el último nombre. Revisa las vistas personalizadas que aún usen los campos retirados `save_token` u `onvopaycard_public_key`.
3. Configura el dominio HTTPS de cada sitio. En el proveedor ONVO usa el entorno de prueba y la clave secreta correspondiente. Copia la URL del webhook de cada proveedor. Registra en ONVO el evento firmado `checkout_session.succeeded` y guarda en Odoo el secreto de firma de ese entorno. Sin este secreto el checkout queda bloqueado. Sincroniza la hora del servidor y prueba la conexión desde ONVO.
4. Para SINPE Móvil confirma la habilitación en el comercio, instala la extensión y activa el método **SINPE Móvil** en el proveedor. El método solicita `mobile_number` en CRC. Tarjetas usa `card` en USD y CRC. Verifica las monedas disponibles también en proveedores ya instalados.
5. Antes de publicar, ensaya con claves de prueba una compra, un rechazo, el abandono, la expiración y la recepción de eventos repetidos. Verifica el asiento y la conciliación. Para producción cambia las dos claves y el modo conjuntamente. Revisa las sesiones pendientes antes de cambiar de entorno.

## Operación

Odoo envía la referencia, el importe, la moneda, el método cuando se elige uno específico y las URL de retorno. ONVO recoge los datos del comprador. El regreso a `/payment/status` no acredita el pago. El servidor coteja sesión, modo, intención, importe y moneda con ONVO antes de enviar el resultado a la cola de Odoo. Los eventos repetidos no deben crear dos pagos. La tarea de consulta revisa hasta 20 operaciones por lote cada cinco minutos. Una sesión abandonada permanece abierta hasta que ONVO confirme que expiró sin pago.

La tarea de cargos automáticos se entrega desactivada. Solo se deben usar tokens anteriores con autorización vigente. Una confirmación incierta queda pendiente de consulta. Revisa en ONVO cualquier operación sin resolver antes de reintentar. El checkout nuevo no registra tarjetas para futuros cargos.

Para el punto de venta usa `pos_online_payment` de Odoo. Publica el proveedor ONVO y selecciónalo en el método de pago en línea del punto de venta. La prueba automatizada comprueba la disponibilidad del proveedor y del método. Antes de operar, valida un pedido completo en tu caja.

El alcance no incluye terminales físicos, reembolsos, suscripciones nuevas en ONVO ni botones propios de Apple Pay o Google Pay. Las pruebas locales simulan la API y no certifican la habilitación comercial, el dispositivo ni el flujo bancario real.

Las plantillas de correo de instalaciones nuevas usan QWeb. Al actualizar se conservan las plantillas existentes para proteger personalizaciones. Antes de activar avisos, revisa las plantillas de reintento, fallo y recibo. Si contienen expresiones antiguas como `${object.number}`, guarda tus cambios y restablece las plantillas predeterminadas de Odoo 20.
