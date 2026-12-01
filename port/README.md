# P3FES Handheld

Port nativo de Persona 3 FES (USA, SLUS-21621) para R36S y GA36 (ARMv7 hard-float), construido
desde la decompilación de este repositorio. Inglés y español (traducción de TraduSquare v1.1b)
con el mismo nivel de soporte.

## Estado

| Etapa | Estado |
|---|---|
| Código del juego compila para ARMv7 | 179/179 unidades |
| Ensamblador VU0/EE en línea traducido a C | automático (`tools/asm2c.py`) |
| Enlace del ejecutable ARM | sí; 7.928 funciones con trampolín en su dirección retail |
| Arranque en qemu-arm | llega a `main`, IOP y CD; ahora en `RwEngineInit` |
| Funciones del juego aún en ensamblador | 27 (completar en la decomp) |
| RenderWare (91 API + internas) | por implementar sobre GLES2 |
| CRI ADX/Sofdec, CVM | por implementar (lector CVM y zstd de P4GA36) |
| Español: 467 instrucciones en 96 funciones | mapeadas en `docs/es-code-diff.md` |

## Cómo funciona

- `tools/transform.py` copia `src/` e `include/` a `build/port` con reescrituras mecánicas:
  parches exactos (`tools/port_patches.py`), pragmas de MWCC, prototipos `(...)`, etiquetas de
  struct y el ensamblador en línea, que `tools/asm2c.py` convierte en llamadas a un modelo de
  registros EE/VU0 por software (`include/ps2_vu0.h`).
- `tools/symbols.py` compila cada unidad y clasifica los símbolos que faltan.
- `tools/link.py` enlaza: los datos del juego viven en la imagen retail cargada en sus
  direcciones EE (0x00100000-0x02000000, con alias uncached en 0x20000000 y 0x30000000);
  los datos definidos en C se redirigen allí; los nombres `FUN_`/`func_` se resuelven por
  dirección; lo que falta queda como stub que se registra al usarse.
- `runtime/` carga el ELF del idioma elegido desde la ISO, instala trampolines ARM en cada
  dirección de función retail (los punteros a función de los datos retail llaman al C) y
  arranca el `main` del juego. El ejecutable ARM se enlaza en 0x48000000.

## Herramientas

- `tools/vcdiff.py`: aplica el `.xdelta` de la traducción (comprueba Adler-32 por ventana).
- `tools/iso9660.py`: lista y extrae archivos de la ISO.
- `tools/es_diff.py`: cambios de código del ejecutable español.
- `tools/census.py`: compila cada unidad para ARMv7 y resume errores.

ISO NTSC-U requerida: MD5 `4b16317a11f3089090748b7eca2acbaf`. Con `p3fespusa.xdelta`:
MD5 `5f045361d394575915a443944a8699ef` (español).
