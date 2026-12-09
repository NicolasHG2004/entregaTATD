# Verificación de la RAM SPI por Simulación

Para probar la lectura y escritura en la memoria externa (`FRAM_SPI`) usando el FemtoRV32, se modificó el testbench (`tt_um_femto_TB.v`) y se compiló el firmware de prueba de RAM.

### 1. Señales SPI en el Testbench
Al cambiar el modelo de memoria por `FRAM_SPI`, en GTKWave al principio solo salían los registros internos (`mem[][]`). Para poder ver las señales físicas del bus SPI, se agregaron los pines de `flashram0` dentro del `$dumpvars` de `tt_um_femto_TB.v`:

```verilog
$dumpvars(0, tt_um_femto_TB.flashram0.CSB,
             tt_um_femto_TB.flashram0.SCK,
             tt_um_femto_TB.flashram0.SI,
             tt_um_femto_TB.flashram0.SO);
```

Con esto ya se pudo ver en GTKWave que `CSB` bajaba durante las transacciones y que había datos moviéndose por `SI` y `SO`.

![Señales SPI en GTKWave](../img/senales_spi.png)

### 2. Compilación del firmware (`test_ram_load.S`)
En `femtoRV/firmware/asm/Makefile` estaba activo el demo de UART y comentado el test de RAM. Se cambió para compilar `test_ram_load.o`:

```makefile
#OBJECTS = uart_full_demo.o
OBJECTS = test_ram_load.o
```

![Makefile actualizado](../img/makefile_ram.png)

Después se recompiló y se copió el `.hex` a la carpeta de simulación de Tiny Tapeout:

```bash
make clean && make
cp firmware_flash.hex ~/Escritorio/VLSI/tinytapeout/firmware_flash.hex
```

### 3. Revisión de datos en memoria (`mem[0..11]`)
Revisando `test_ram_load.S`, el programa escribe 3 palabras de 32 bits (12 bytes en *little-endian*) desde la dirección base `0x00010000` que forman `"Hello World\0"`:
- `0x6C6C6548` -> `"Hell"`
- `0x6F57206F` -> `"o Wo"`
- `0x00646C72` -> `"rld\0"`

![Código ensamblador test_ram_load.S](../img/codigo_asm.png)

El problema era que el testbench solo guardaba desde `mem[16]` hasta `mem[65]`, entonces no se veía nada escrito. Se cambió el `for` dentro de `ifdef SIM` en `tt_um_femto_TB.v` para mirar las primeras 16 posiciones:

```verilog
for(idx = 0; idx < 16; idx = idx + 1) $dumpvars(0, tt_um_femto_TB.flashram0.mem[idx]);
```

Al correr `make sim` otra vez, en GTKWave aparecieron exactamente los bytes de `"Hello World\0"` en `mem[0]` a `mem[11]` (`48 65 6C 6C 6F 20 57 6F 72 6C 64 00`), comprobando que la escritura y lectura en la RAM externa funcionan bien.

![Contenido de memoria mem[0..11] en GTKWave](../img/memoria_gtkwave.png)


# Implementación de Memoria OpenRAM de Dos Puertos en FemtoRV32 (`Temas_avanzados`)

Este repositorio contiene el diseño, integración y verificación de una memoria **OpenRAM de 2 puertos (`sky130_sram_1kbyte_1rw1r_32x256_8`)** en tecnología **SkyWater 130nm (Sky130A)** sobre el SoC **FemtoRV32 Quark (`femto_UN`)** para **Tiny Tapeout**.

---

## 1. Macro OpenRAM (`sky130_sram_1kbyte_1rw1r_32x256_8`)

| Parámetro | Valor |
| :--- | :--- |
| **Módulo** | `sky130_sram_1kbyte_1rw1r_32x256_8` |
| **Capacidad** | **1,024 bytes (1 KB)** — 256 palabras de 32 bits |
| **Puertos** | **1RW + 1R** (Puerto 0 lectura/escritura, Puerto 1 lectura) |
| **Ancho de dirección** | 8 bits (`addr0[7:0]`, `addr1[7:0]`) |
| **Máscara de escritura** | 4 bits (`wmask0[3:0]`, granularidad por byte) |
| **Dimensiones físicas (LEF)** | $479.78\ \mu\text{m} \times 397.50\ \mu\text{m}$ ($190,712.55\ \mu\text{m}^2$) |

Los archivos generados (`.gds`, `.lef`, `.lib`, `.v`) se encuentran en [`macros/`](macros/).

![Layout OpenRAM](Docs/img/development/ram/ram.png)

---

## 2. Integración en el SoC y Pila (`femto_UN/src/femto.v`)

La memoria se instancia como `u_stack_sram` en el rango de memoria **`0x00410000` – `0x004103FF`** (`cs[4] = 7'b0010000`), con puntero de pila inicial `sp = 0x00410400`:

* **Puerto 0 (`RW`):** Conectado al bus principal del procesador (`addr0 = mem_address[9:2]`, `wmask0 = mem_wmask`, `din0 = mem_wdata`, `dout0 = sram_dout`).
* **Puerto 1 (`R`):** Conectado en reposo (`csb1 = 1'b1`) para lecturas paralelas.

---

## 3. Simulación y Verificación (`tinytapeout/`)

Para ejecutar la simulación funcional con **Cocotb** e **Icarus Verilog** y generar las trazas para **GTKWave**:

```bash
cd tinytapeout
source ~/Desktop/TEMAS_AVANZADOS/cocotb/venv/bin/activate
make cocotb MODULE=test_tt_um_femto
gtkwave tt_um_femto_cocotb.vcd &
```

---

## 4. Resultados Físicos (OpenLane 2D / 3D)

![Vista 2D del layout](Docs/img/openlane/Vista2d.png)

![Vista 3D del chip](Docs/img/openlane/vista3d.png)

---

## 5. Documentación Completa (`Docs/ram/`)

> **Documentación web (MkDocs):** [https://exteruz.github.io/VLSI_documentacion/](https://exteruz.github.io/VLSI_documentacion/)

* [Entorno y Simulación en TinyTapeout](Docs/ram/tinytapeout_env.md)
* [Despliegue en GitHub & OpenLane](Docs/ram/tinytapeout_github.md)
* [Creación de la memoria con OpenRAM](Docs/ram/ram_implementation.md)
* [Integración con el ASIC](Docs/ram/integration.md)
* [Implementación de la Pila (Stack)](Docs/ram/stack_implementation.md)
* [Simulación Gate-Level (`GL_TEST`) con Cocotb](Docs/ram/simulation.md)
