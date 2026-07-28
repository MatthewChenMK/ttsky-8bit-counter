import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, RisingEdge, Timer


@cocotb.test()
async def test_8bit_counter(dut):
    """Test reset, counting, enable hold and 8-bit overflow."""

    cocotb.start_soon(
        Clock(dut.clk, 100, units="ns").start()
    )

    dut.ena.value = 0
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0

    await ClockCycles(dut.clk, 5)

    assert int(dut.uo_out.value) == 0

    dut.rst_n.value = 1

    await ClockCycles(dut.clk, 3)

    assert int(dut.uo_out.value) == 0

    dut.ena.value = 1

    for expected in range(1, 21):
        await RisingEdge(dut.clk)
        await Timer(1, units="ns")

        actual = int(dut.uo_out.value)

        assert actual == expected, (
            f"Expected {expected}, got {actual}"
        )

    dut.ena.value = 0
    held_value = int(dut.uo_out.value)

    await ClockCycles(dut.clk, 5)

    assert int(dut.uo_out.value) == held_value

    dut.ena.value = 1

    remaining_cycles = 255 - held_value
    await ClockCycles(dut.clk, remaining_cycles)

    assert int(dut.uo_out.value) == 255

    await RisingEdge(dut.clk)
    await Timer(1, units="ns")

    assert int(dut.uo_out.value) == 0

    dut._log.info("8-bit counter test passed")
