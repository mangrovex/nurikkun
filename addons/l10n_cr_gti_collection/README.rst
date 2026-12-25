API de cobros GTI
=================

Las rutas POST bajo ``/api/Conectividad/`` aceptan JSON y las cabeceras
``Usuario`` y ``Clave``. Las operaciones disponibles son ``ConsultaFactura``,
``ConsultaNombre``, ``ConsultaRubros``, ``Pagar`` y ``Reversar``.

Usa HTTPS y un usuario de integración con el grupo GTI y los permisos contables
necesarios. El diario de cobro debe tener código ``GTI``. Consulta las condiciones
de elegibilidad en ``docs/migracion-20.md``.
