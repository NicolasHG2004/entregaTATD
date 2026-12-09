# Bug en escritura a OpenRAM de pila (`u_stack_sram`) durante `WAIT_ALU_OR_MEM`

## Problema observado
Al ejecutar [`test_stack.py`](file:///home/daniell/Desktop/TEMAS_AVANZADOS/RAM2P/tinytapeout/test_stack.py), la instrucción `sw t0, 0(sp)` no escribía en `u_stack_sram` (`sky130_sram_1kbyte_1rw1r_32x256_8`). Al ejecutar luego `lw t1, 0(sp)`, el registro `t1` (`x6`) terminaba leyendo `0x00000013` en lugar de `0x12345678`.

### Causa raíz
En [`femtorv32_quark_un_irq.v`](file:///home/daniell/Desktop/TEMAS_AVANZADOS/RAM2P/femto_UN/src/femtorv32_quark_un_irq.v):
1. Durante `EXECUTE`, `rs1` (`sp = 0x004103FC`) y `rs2` (`t0 = 0x12345678`) estaban válidos, por lo que `loadstore_addr` (`0x004103FC`) y `mem_wdata` (`0x12345678`) eran correctos, pero `mem_wmask` aún valía `0` porque se registraba de forma no bloqueante (`mem_wmask <= {4{isStore}} & STORE_wmask;`).
2. Al pasar al estado `WAIT_ALU_OR_MEM` (cuando `mem_wmask` subía a `4'b1111`), `u_regfile` dejaba de mantener `rs1`/`rs2`, haciendo que `mem_addr` y `mem_wdata` pasaran a `x` durante todo el ciclo de escritura.
3. Al volverse `mem_address` indeterminado (`x`), `sram_cs` (`mem_address[31:16] == 16'h0041`) en [`femto.v`](file:///home/daniell/Desktop/TEMAS_AVANZADOS/RAM2P/femto_UN/src/femto.v#L142-L144) también pasaba a `x`, dejando `csb0` y `web0` de `u_stack_sram` en `x` en el flanco de subida de `clk`.

## Solución aplicada
Se modificó [`femtorv32_quark_un_irq.v`](file:///home/daniell/Desktop/TEMAS_AVANZADOS/RAM2P/femto_UN/src/femtorv32_quark_un_irq.v) para registrar la dirección y el dato de escritura al salir de `EXECUTE` y mantenerlos estables durante `WAIT_ALU_OR_MEM`:

1. **Nuevos registros y multiplexación de `mem_wdata`**:
   - Se declaró `mem_wdata_comb` para la lógica combinacional de `STORE`, junto con `mem_wdata_reg` y `loadstore_addr_reg`.
   - `assign mem_wdata = (state == WAIT_ALU_OR_MEM) ? mem_wdata_reg : mem_wdata_comb;`
2. **Inicialización en reset**:
   - `mem_wdata_reg <= 32'b0;` y `loadstore_addr_reg <= 32'b0;`
3. **Captura en `EXECUTE`**:
   - `mem_wdata_reg <= mem_wdata_comb;`
   - `loadstore_addr_reg <= loadstore_addr;`
4. **Uso en `WAIT_ALU_OR_MEM`**:
   - `mem_addr = loadstore_addr_reg;`

## Verificación
- `make cocotb MODULE=test_stack`: `test_stack.test_pila_basica` **PASS** (`t1 (x6) = 0x12345678`, `60075.64 ns`).
- `make cocotb MODULE=test_tt_um_femto`: `test_tt_um_femto.execute_lui_from_cocotb_spi_flash` **PASS** (`14815.20 ns`).
