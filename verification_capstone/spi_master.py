# pretends to be the microcontroller: SPI mode 0, msb first
# it runs on plain time (ns), not on the chip clock, so the two clocks are unrelated

from cocotb.triggers import Timer


class SpiMaster:
    def __init__(self, set_pins, get_miso, half_ns):
        self.set_pins = set_pins  # function(cs_n, sclk, mosi)
        self.get_miso = get_miso
        self.half_ns = half_ns  # half an sclk period

    async def wait(self, halves=1):
        await Timer(round(self.half_ns * halves * 1000), unit="ps")

    async def select(self):
        self.set_pins(0, 0, 0)
        await self.wait()

    async def deselect(self):
        self.set_pins(0, 0, 0)
        await self.wait()
        self.set_pins(1, 0, 0)
        await self.wait(2)

    async def bits(self, byte, count=8):
        """Send the top `count` bits of byte, return the bits that came back (as strings, so x is visible)."""
        received = ""
        for i in range(count):
            bit = (byte >> (7 - i)) & 1
            self.set_pins(0, 0, bit)
            await self.wait()
            received += str(self.get_miso())
            self.set_pins(0, 1, bit)
            await self.wait()
        self.set_pins(0, 0, 0)
        return received

    async def byte(self, value):
        return await self.bits(value)

    async def noise(self, pulses):
        """Clock pulses for somebody else, we are not selected."""
        for _ in range(pulses):
            self.set_pins(1, 1, 1)
            await self.wait()
            self.set_pins(1, 0, 1)
            await self.wait()
