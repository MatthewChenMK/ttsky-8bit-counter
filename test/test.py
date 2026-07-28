import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, RisingEdge, Timer


async def wait_rising_edge(dut):
    await RisingEdge(dut.clk)
    await Timer(1, units="ns")


@cocotb.test()
async def test_8bit_counter(dut):
    """Test reset, enable, counting and overflow."""

    cocotb.start_soon(
        Clock(dut.clk, 20, units="ns").start()
    )

    dut.ena.value = 0
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0

    # 异步复位
    await Timer(5, units="ns")
    assert int(dut.uo_out.value) == 0

    # 保持复位若干周期
    await ClockCycles(dut.clk, 3)
    assert int(dut.uo_out.value) == 0

    # 释放复位，但 ena=0，应保持为 0
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 2)
    await Timer(1, units="ns")

    assert int(dut.uo_out.value) == 0

    # 开始计数
    dut.ena.value = 1

    for expected in range(1, 21):
        await wait_rising_edge(dut)

        actual = int(dut.uo_out.value)
        assert actual == expected, (
            f"Expected {expected}, got {actual}"
        )

    # 测试 ena=0 时保持
    dut.ena.value = 0
    held_value = int(dut.uo_out.value)

    for _ in range(5):
        await wait_rising_edge(dut)
        assert int(dut.uo_out.value) == held_value

    # 恢复计数，直到 FF
    dut.ena.value = 1

    expected = held_value

    while expected < 255:
        expected += 1
        await wait_rising_edge(dut)

        actual = int(dut.uo_out.value)
        assert actual == expected, (
            f"Expected {expected}, got {actual}"
        )

    # 再计一次，检查 8 位回绕
    await wait_rising_edge(dut)

    assert int(dut.uo_out.value) == 0, (
        f"Expected overflow to 0, got "
        f"{int(dut.uo_out.value)}"
    )

    dut._log.info("8-bit counter test passed")
