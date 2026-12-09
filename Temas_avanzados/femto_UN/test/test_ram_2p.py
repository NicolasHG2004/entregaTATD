import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge


@cocotb.test()
async def test_ram_2p_add(dut):
    """Prueba lectura simultánea en 2 puertos y escritura en u_regfile."""
    cocotb.start_soon(Clock(dut.clk, 20, unit="ns").start())

    # Programa en memoria:
    # 0x00: addi x1, x0, 5   -> 0x00500093
    # 0x04: addi x2, x0, 7   -> 0x00700113
    # 0x08: add  x3, x1, x2  -> 0x002081b3
    # 0x0C: jal  x0, 0       -> 0x0000006f (loop infinito)
    mem = {
        0x00: 0x00500093,
        0x04: 0x00700113,
        0x08: 0x002081B3,
        0x0C: 0x0000006F,
    }

    dut.reset.value = 0
    dut.interrupt_request.value = 0
    dut.mem_rbusy.value = 0
    dut.mem_wbusy.value = 0
    dut.mem_rdata.value = 0

    for _ in range(5):
        await RisingEdge(dut.clk)
    dut.reset.value = 1

    # Simula 40 ciclos atendiendo mem_rstrb
    for _ in range(40):
        await RisingEdge(dut.clk)
        if int(dut.mem_rstrb.value) == 1:
            addr = int(dut.mem_addr.value) & 0xFFFFFFFC
            dut.mem_rdata.value = mem.get(addr, 0x00000013)

    x1 = int(dut.u_regfile.mem[1].value)
    x2 = int(dut.u_regfile.mem[2].value)
    x3 = int(dut.u_regfile.mem[3].value)

    assert x1 == 5, f"Esperado x1=5, obtenido {x1}"
    assert x2 == 7, f"Esperado x2=7, obtenido {x2}"
    assert x3 == 12, f"Esperado x3=12 (x1+x2 leídos a la vez), obtenido {x3}"
