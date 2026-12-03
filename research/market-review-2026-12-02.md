# Revisión de mercado — 2 de diciembre de 2026

## Conclusión ejecutiva

No se ha encontrado aún una oportunidad que supere la puerta comercial. La hipótesis de inteligencia de adjudicaciones corporativas del World Bank tiene datos reales, permiso de reutilización y una necesidad operativa plausible, pero carece de compradores identificados con intención de pago y enfrenta fuentes gratuitas y competidores directos. Decisión automática: **mantener en investigación; no producir en masa ni publicar para la venta**.

## Evidencia técnica, no económica

- El catálogo original de World Bank Group identifica **4.799 filas, 13 columnas**, cobertura mundial y actualización trimestral. Publica acceso por API y descarga por lote.
- La ficha del mismo editor declara **Creative Commons Attribution 4.0**. La licencia fue comprobada directamente en esa ficha el 2 de diciembre de 2026. Se recuperaron las 4.799 filas por su API y se registró el hash SHA-256 en el manifiesto local.
- Inspección de la copia descargada: 3.021 proveedores distintos, 46 categorías, 170 países y 500 importes vacíos. La serie va de 2013-07-15 a 2026-06-30. La ficha advierte que no incluye todos los contratos, los IDIQ son estimaciones y el registro del país del proveedor puede reflejar el lugar de inscripción, no su origen real.
- La telemetría pública de la página fuente mostraba 114.748 vistas y 20.181 descargas. Es uso del dataset por personas no identificadas, **no** clientes, ventas ni prueba de que quieran pagar por un producto derivado.

## Señales de problema y competencia

- Un participante de una comunidad de compras públicas describe los agregadores de licitaciones como caros para pequeñas empresas. Otro desarrollador publicó un buscador de compras uruguayas y explicó que el dato oficial era difícil de usar. Son testimonios aislados; no se contactó a nadie y no hay prueba de compra.
- En búsqueda pública de GitHub (2/12/2026), `tender dataset in:title is:issue` devolvió 3 resultados: uno abierto sin comentarios y dos cerrados. `synthetic procurement data in:title is:issue` devolvió un issue cerrado sin comentarios, asociado a fixtures de desarrollo.
- Competidores y sustitutos observables: TenderInfo comercializa conjuntos de licitaciones; TenderScope AI agrega fuentes y oportunidades; el OCP Data Registry/OpenTender ofrece datos y descargas gratuitas de numerosas jurisdicciones; World Bank ofrece el dataset que este prototipo procesó.
- Esto no respalda la hipótesis de “poca competencia” para una base global de licitaciones. Una especialización concreta podría ser distinta, pero aún no hay evidencia de una brecha defendible ni de disposición a pagar.

## Canales de cobro desde Uruguay

| Canal | Tarifa pública | Situación de cobro / decisión |
|---|---|---|
| Payhip Free | USD 0 mensuales + 5% por venta; aparte cobra el procesador | PayPal Uruguay publica 5,40% + comisión fija para recibir una transacción comercial internacional, más potencial conversión/retiro. Así, una venta cobrada por PayPal costaría al menos 10,40% + la comisión fija antes de FX y retiro. Payhip exige conectar un procesador; PayPal dice que recibir fondos requiere un socio local licenciado. La cuenta no se inspeccionó ni probó. |
| Gumroad | 10% + USD 0,50 + procesamiento en venta directa; 30% en ventas originadas por Discover | Gumroad paga por PayPal en países sin pago bancario local; PayPal Uruguay publica retiro local sujeto a elegibilidad. No se comprobó el payout real. La tarifa de Discover hace débil la economía de productos baratos. |
| Lemon Squeezy | No se considera | Cerró nuevas altas el 16/11/2026 y dejará de procesar el 31/03/2027; no sirve para una cuenta nueva al 02/12/2026. |

No se creó ninguna cuenta ni se aceptaron condiciones. La tasa comercial reducida de PayPal requiere aprobación y volumen mensual; no se modeló como disponible. También falta confirmar el régimen laboral de dedicación exclusiva antes de cualquier operación comercial.

## Experimento mínimo permitido

Mantener un resumen estático de categorías del dataset, como prototipo técnico, y correr el monitor diario. Los umbrales para pasar a revisión comercial son: al menos un piloto pagado verificable, margen neto unitario positivo con fees/tipo de cambio/reembolsos reales, licencia comprobada en la fuente y revisión del régimen laboral. Hasta entonces, el filtro devuelve “hold/reject” y el ingreso verificado permanece en UYU 0.

## Fuentes primarias y fuentes de señal

- [Metadatos y licencia del dataset del World Bank](https://datacatalog.worldbank.org/search/dataset/0037582/corporate-procurement-contract-awards)
- [Dataset/API del World Bank Finances One](https://financesone.worldbank.org/d/DS00028)
- [API Explorer y guía de extracción](https://financesone.worldbank.org/api-explorer?id=DS00028)
- [Gumroad: tarifas](https://gumroad.com/help/article/66-gumroads-fees)
- [Gumroad: cómo funciona el payout](https://gumroad.com/help/article/64-is-gumroad-for-me)
- [Payhip: precios](https://payhip.com/pricing)
- [Payhip: métodos de cobro](https://help.payhip.com/article/173-how-do-i-get-paid)
- [PayPal Uruguay: retiro bancario](https://www.paypal.com/uy/cshelp/article/how-do-i-withdraw-money-to-my-bank-account-help394?locale.x=en_UY)
- [PayPal Uruguay: comisiones para vendedores](https://www.paypal.com/uy/business/paypal-business-fees?locale.x=es_UY)
- [Lemon Squeezy: migración/cierre](https://docs.lemonsqueezy.com/migration)
- [Open Contracting Data Registry](https://data.open-contracting.org/en/search/)
- [TenderInfo: datasets comerciales](https://www.tenderinfo.org/datasets)
- [TenderScope AI](https://tender-scope.sensifai.com/)
- [Señal sobre costo de bases de licitaciones](https://www.reddit.com/r/procurement/comments/1qtyc84/anyone_else_constantly_pitched_expensive_tender/)
- [Buscador comunitario de compras públicas de Uruguay](https://www.reddit.com/r/uruguay/comments/1vhzgib/hice_un_buscador_de_las_compras_del_estado/)
- [Ejemplo de fixtures sintéticos públicos en procurement](https://github.com/AliSaeed090/procureops-ai/issues/6)
