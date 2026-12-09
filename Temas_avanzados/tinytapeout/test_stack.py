import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge, First, RisingEdge

# Programa de prueba para la pila (u_stack_sram en 0x00410000 - 0x004103FF):
# 0x00: nop
# 0x04: lui  sp, 0x00410       (sp = 0x00410000)
# 0x08: addi sp, sp, 0x400     (sp = 0x00410400, tope de pila 1KB)
# 0x0C: addi sp, sp, -4        (sp = 0x004103FC)
# 0x10: lui  t0, 0x12345       (t0 = 0x12345000)
# 0x14: addi t0, t0, 0x678     (t0 = 0x12345678)
# 0x18: sw   t0, 0(sp)         (PUSH: escribe 0x12345678 en u_stack_sram[0xFF])
# 0x1C: lw   t1, 0(sp)         (POP: lee 0x12345678 hacia t1 / x6)
# 0x20: j    loop
STACK_PROGRAM = bytes([
    0x13, 0x00, 0x00, 0x00,  # 0x00: nop
    0x37, 0x01, 0x41, 0x00,  # 0x04: lui  sp, 0x00410
    0x13, 0x01, 0x01, 0x40,  # 0x08: addi sp, sp, 0x400
    0x13, 0x01, 0xC1, 0xFF,  # 0x0C: addi sp, sp, -4
    0xB7, 0x52, 0x34, 0x12,  # 0x10: lui  t0, 0x12345
    0x93, 0x82, 0x82, 0x67,  # 0x14: addi t0, t0, 0x678
    0x23, 0x20, 0x51, 0x00,  # 0x18: sw   t0, 0(sp)
    0x03, 0x23, 0x01, 0x00,  # 0x1C: lw   t1, 0(sp)
    0x6F, 0x00, 0x00, 0x00,  # 0x20: j    0x20
])


class SpiFlash:
    def __init__(self, dut, contents):
        self.dut = dut
        self.contents = contents

    def read_byte(self, address):
        if address < len(self.contents):
            return self.contents[address]
        return 0

    async def run(self):
        self.dut.flash_miso.value = 0

        while True:
            await FallingEdge(self.dut.flash_cs_n)
            request = 0

            for _ in range(32):
                await RisingEdge(self.dut.flash_clk)
                bit_mosi = int(self.dut.flash_mosi.value) if self.dut.flash_mosi.value.is_resolvable else 0
                request = (request << 1) | bit_mosi

            command = (request >> 24) & 0xFF
            address = request & 0xFFFFFF
            assert command == 0x03, f"Comando SPI inesperado: 0x{command:02x}"

            while not int(self.dut.flash_cs_n.value):
                value = self.read_byte(address)
                address += 1

                for bit in range(7, -1, -1):
                    await First(
                        FallingEdge(self.dut.flash_clk),
                        RisingEdge(self.dut.flash_cs_n),
                    )
                    if int(self.dut.flash_cs_n.value):
                        self.dut.flash_miso.value = 0
                        break
                    self.dut.flash_miso.value = (value >> bit) & 1
                else:
                    continue
                break


@cocotb.test()
async def test_pila_basica(dut):
    """Prueba de escritura (sw) y lectura (lw) en la pila u_stack_sram."""
    dut.rst_n.value = 0
    dut.uart_rx.value = 1
    dut.ram_miso.value = 0
    dut.flash_miso.value = 0

    try:
        clock = Clock(dut.clk, 37038, units="ps")
    except TypeError:
        clock = Clock(dut.clk, 37038, unit="ps")
    cocotb.start_soon(clock.start())

    flash = SpiFlash(dut, STACK_PROGRAM)
    cocotb.start_soon(flash.run())

    await ClockCycles(dut.clk, 8)
    dut.rst_n.value = 1

    for _ in range(5000):
        await RisingEdge(dut.clk)
        if dut.debug_x6.value.is_resolvable and int(dut.debug_x6.value) == 0x12345678:
            break
    else:
        raise AssertionError(
            f"t1 (x6) no recibió 0x12345678 desde la pila; valor={dut.debug_x6.value}, PC={dut.debug_pc.value}"
        )

    # Ciclos extra para observar claramente en GTKWave
    await ClockCycles(dut.clk, 50)
    dut._log.info("Prueba de pila exitosa: t1 (x6) = 0x12345678.")
