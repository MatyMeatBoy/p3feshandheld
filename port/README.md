# P3FES Handheld

Port nativo de Persona 3 FES (USA, SLUS-21621) para R36S y GA36 (ARMv7 hard-float), construido
desde la decompilación de este repositorio. Inglés y español (traducción de TraduSquare v1.1b)
con el mismo nivel de soporte.

- `tools/vcdiff.py`: aplica el parche `.xdelta` de la traducción (VCDIFF, comprueba Adler-32 por ventana).
- `tools/census.py`: compila cada unidad de `src/` para ARMv7 y resume qué falla.

La ISO requerida es NTSC-U, MD5 `4b16317a11f3089090748b7eca2acbaf`. Con el parche
`p3fespusa.xdelta` resulta la ISO en español, MD5 `5f045361d394575915a443944a8699ef`.
