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
