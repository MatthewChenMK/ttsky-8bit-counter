import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, RisingEdge


@cocotb.test()
async def test_8bit_counter(dut):
    """Test reset, counting, enable hold and 8-bit overflow."""

    # 10 MHz clock:
    # Period = 100 ns
    cocotb.start_soon(
        Clock(dut.clk, 100, units="ns").start()
    )

    # Initialize all inputs.
    dut.ena.value = 0
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0

    # Hold reset active for several clock cycles.
    await ClockCycles(dut.clk, 5)

    # Counter must be zero during reset.
    assert int(dut.uo_out.value) == 0, (
        f"Counter was not reset: "
        f"uo_out={int(dut.uo_out.value)}"
    )

    # Release reset.
    dut.rst_n.value = 1

    # Keep ena low and verify that the counter holds zero.
    await ClockCycles(dut.clk, 3)

    assert int(dut.uo_out.value) == 0, (
        "Counter changed while ena was low"
    )

    # Enable counting.
    dut.ena.value = 1

    # Check the first 20 count values.
    for expected in range(1, 21):
        await RisingEdge(dut.clk)

        # Wait briefly so nonblocking assignments settle.
        await cocotb.triggers.Timer(1, units="ns")

        actual = int(dut.uo_out.value)

        assert actual == expected, (
            f"Counter mismatch: expected {expected}, "
            f"got {actual}"
        )

    # Disable the design and verify that the count is held.
    dut.ena.value = 0
    held_value = int(dut.uo_out.value)

    await ClockCycles(dut.clk, 5)

    assert int(dut.uo_out.value) == held_value, (
        "Counter did not hold its value while ena was low"
    )

    # Re-enable counting.
    dut.ena.value = 1

    # Run until the counter reaches 255.
    remaining_cycles = 255 - held_value

    await ClockCycles(dut.clk, remaining_cycles)

    assert int(dut.uo_out.value) == 255, (
        f"Expected 255 before overflow, "
        f"got {int(dut.uo_out.value)}"
    )

    # One more clock must wrap the 8-bit counter to zero.
    await RisingEdge(dut.clk)
    await cocotb.triggers.Timer(1, units="ns")

    assert int(dut.uo_out.value) == 0, (
        f"Counter did not overflow to zero: "
        f"got {int(dut.uo_out.value)}"
    )

    dut._log.info("8-bit counter test passed")
