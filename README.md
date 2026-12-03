# Fábrica de activos digitales (MVP)

Sistema autónomo de monitoreo diario, en modo no comercial. Ejecuta agentes independientes que:

1. Puntúa señales públicas de demanda con evidencia rastreable; los indicios débiles se distinguen de intención de compra.
2. Genera un dataset sintético especializado en compras públicas uruguayas. Cada fila queda marcada como sintética; no representa personas, empresas ni contratos reales.
3. Verifica la licencia en la ficha original del World Bank Group y recupera el conjunto abierto de adjudicaciones corporativas por su API pública, con atribución CC BY 4.0, límites de tamaño y registro de hash/procedencia.
4. Ejecuta un filtro económico: una señal de interés no supera la puerta comercial sin al menos una compra o piloto pagado verificable y margen unitario positivo.

No hay ingresos ni intención de compra confirmados. La nueva evidencia de mercado identifica dolor operativo y productos competidores; eso no demuestra disposición a pagar. El mercado permanece en validación, sin producción comercial.

## Uso

Requiere Python 3.11+ y no instala paquetes de terceros.

```powershell
python -m factory run --config config
python -m unittest discover -s tests -v
python -m agents.market_scout
python -m agents.public_reconstructor --max-rows 5000
python -m agents.synthetic_factory
python -m agents.software_factory
python -m agents.economic_gate
python -m agents.daily_runner
```

Los productos se guardan en `outputs/` y los informes de cada ciclo en `reports/`. Cada ejecución usa un identificador UTC y escribe un manifiesto con hashes SHA-256. `market/market_evidence.json` separa hallazgos de mercado, evidencia de compradores, competencia y condiciones del canal de cobro.

El corte público de 4.799 adjudicaciones se distribuye comprimido en `outputs/public_data/wbg_corporate_procurement_contract_awards.csv.gz`. El manifiesto adjunto registra la ficha oficial, la licencia CC BY 4.0 y el hash SHA-256 del CSV descomprimido.

## Límites y controles

- No usa credenciales ni servicios pagos. Las APIs externas públicas permitidas son GitHub Search y World Bank Finances One.
- La reconstrucción pública está permitida solo contra el endpoint oficial del World Bank registrado, con máximo de 5.000 filas y verificación de licencia anterior a la descarga.
- El detector de escasez usa evidencia investigada y no presenta impresiones, vistas o quejas como ventas.
- Las métricas de rentabilidad no extrapolan ventas: sin comprobantes, ingresos reportados = 0.
- `.github/workflows/daily.yml` ejecuta pruebas y monitoreo diariamente a las 07:23 UTC, en cada push a `main` y bajo demanda. La actualización completa del dataset solo se ejecuta manualmente.
- El chequeo diario consulta metadatos/licencia y señales públicas; la descarga completa del conjunto, que se actualiza por trimestre, queda como ejecución manual.
- Los ejemplos ficticios del detector fueron retirados; `config/signals.json` está vacío y la investigación pública está guardada por separado.
- El runner diario tiene timeout de 10 minutos, una concurrencia máxima, reintentos de red limitados, pruebas previas, límites de dominios y tamaño, y fallo cerrado ante licencia incierta. Conserva cada resumen en el historial de ejecuciones de GitHub.
- El workflow usa solo runners estándar de GitHub, sin servicios pagos, secretos, artefactos facturables ni permisos de escritura. Se configuró para un repositorio público para mantener el costo de ejecución en USD 0.

## Evolución segura

El primer experimento es un monitor de adjudicaciones de World Bank, no un producto para vender. Para publicarlo se requieren demanda pagada verificable, cálculo neto de comisiones y aprobación separada del canal de monetización y del régimen laboral aplicable. La licencia permite reutilizar datos con atribución, pero no valida ninguna oportunidad comercial.

