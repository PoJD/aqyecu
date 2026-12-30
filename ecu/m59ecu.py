#!/usr/bin/env python3
"""The engine ECU at the desk: the processor and what stands round it.

Not the canfuel firmware: this is for the car's own engine ECU (Bosch
Motronic M5.9.2). Written 23/12/2026. `m96cpu.py` is the processor; `Ecu`
here is the board round it: the flash and its bank latch (0xE040), the RAM
and the part of it that outlives the ignition, the processor's own
peripherals the program uses -- both timers, the event channels (EPA), the
A/D converter, the serial port, the watchdog -- and the CAN controller, an
82527 by its registers (`README.md`, *The ECU's own figures on the bus*).
**A whole image runs on it from its reset**, the factory's program and
ours, with the interrupts coming where they come.

    e = Ecu(image)
    e.power()                       # the ignition on, the RAM new
    e.run(0.5)                      # seconds
    e.sent                          # [(time, identifier, bytes)]

Before `e.key()` on one of the owner's images comes, once, `extras(beside=ORIG)`,
ORIG the original's path: without the owner's side file injections and sparks
are left out.

**The clock**: TIMER1 is set to count every microsecond if the crystal is
16 MHz (`T1CONTROL` = C2: a quarter of the crystal, by four), the pass is
10,000 of its counts and stands 10.00 ms apart on the car, so the crystal
is 16 MHz and a state 125 ns.

**What is not the car**: the sensors' voltages are figures given
(`analog`; the supply alone is the car's unless another is given), a pin
nobody drives reads as it is pulled, what the board's own chips at
0xE010-0xE04A answer is what was last written there. The bus takes every
frame. The wait states are one figure for every byte of code (`CAR_WAIT`).
README, *The whole ECU at the desk*, keeps the list.

Reads an image the owner keeps; none is in the repository. Standard library
only.
"""
import functools
import json
import os

import m96cpu
from m96cpu import Cpu, Fault, Reset  # noqa: F401  (the callers catch them here)

WHERE, EXTRAS = "M59_DESK_EXTRAS", "desk_extras.json"   # the owner's side file (`extras`)
STATES = 8_000_000                  # a second, at 16 MHz
US = 8                              # states a microsecond: a count of TIMER1
CAR_WAIT = 0.45                     # states more for a byte of code that give the car's own pace (`pace()`)
RAM = (0xC000, 0xE000)              # the RAM beside the CAN controller and the latch
LATCH = 0xE040
CAN = 0xE800
COILS = 0xE02A                      # the two coils, bits 0 and 1: 0 while they charge
PULSE = 0xE000                      # four words, cylinders 1, 2, 3, 4: where an injector closes, in
#                                     the counts of a timer read at 0xE010 (at the desk 0)
SUPPLY = 6, 4 * 194 + 2             # the converter's channel of the ECU's supply, and the car's with the
#                                     engine running: 009C at 194, 13.6 V, the median of `120`-`132`
NEVER = 1 << 62

# the interrupts by their numbers (the manual's Table 5-3)
EPAX, EPA3, EPA2, EPA1, EPA0, AD, TI, RI, EXTINT = 0, 1, 2, 3, 4, 5, 11, 12, 14


def extras(beside=None):
    """**The desk's side file**: RAM cells that `Ecu.key()` holds or sets
    beside its own, and which of its own it leaves alone. It is the owner's,
    as the images are, and in no repository: at the path the environment's
    `M59_DESK_EXTRAS` gives, or, for one who says where the original image lies
    (`beside`), `desk_extras.json` next to it, which every ECU started from
    here on then takes. {} without one: such a desk will do for a look at the
    program, not for a verdict (`preflash.py`)."""
    if beside and not os.environ.get(WHERE):
        path = os.path.join(os.path.dirname(os.path.abspath(beside)), EXTRAS)
        if os.path.exists(path):
            os.environ[WHERE] = path
    return _extras(os.environ[WHERE]) if os.environ.get(WHERE) else {}


@functools.lru_cache
def _extras(path):
    with open(path, encoding="utf-8") as f:
        return {what: [[int(x, 16) for x in row] for row in rows] for what, rows in json.load(f).items()}


class Can:
    """The 82527's registers as this program uses them: control bits in
    pairs (01 cleared, 10 set, 11 left as it is), a frame asked for with
    TxRqst sent after its time on the wire, the lowest object first."""

    BIT_US = 2                      # 500 kbit/s

    def __init__(self, ecu):
        self.ecu = ecu
        self.r = bytearray(0x100)
        self.sending = None         # (state it is done at, object)
        self.off = False            # the bus-off state
        self.quiet = False          # nobody answers: nothing asked for is sent
        self.reset()

    def reset(self):
        # the part's RAM is what it was at power-up; the reset sets these
        self.r[0], self.r[1] = 0x01, 0x07
        self.sending = None
        self.off = False

    def read(self, a):
        v = self.r[a]
        if a == 1:
            self.r[1] = v & 0xE7                    # RxOK, TxOK: read once
            return v | (0x80 if self.off else 0)
        if a == 0 and self.off:
            return v | 0x01
        return v

    def write(self, a, v):
        r = self.r
        n, k = a >> 4, a & 0x0F
        if n and k < 2:                             # control 0 and 1: pairs of bits
            new = r[a]
            for s in (0, 2, 4, 6):
                p = v >> s & 3
                if p in (1, 2):
                    new = new & ~(3 << s) | p << s
            r[a] = new & 0xFF
            self.look()
            return
        if a == 0:
            was = r[0]
            r[0] = v
            if was & 1 and not v & 1:               # back on the bus after 128 x 11 bits
                self.off = False
                self.look()
            return
        r[a] = v if a != 1 else r[1] & 0xE0 | v & 0x1F   # the controller's own bits stay

    def look(self):
        """The next frame asked for, taken onto the wire."""
        if self.sending or self.off or self.quiet or self.r[0] & 1:
            return
        for n in range(1, 16):
            c0, c1, cfg = self.r[n << 4], self.r[n << 4 | 1], self.r[n << 4 | 6]
            if c0 >> 6 == 2 and c1 >> 4 & 3 == 2 and cfg & 8 and c1 >> 2 & 3 != 2:
                us = (47 + 8 * (cfg >> 4) + 10) * self.BIT_US
                self.sending = (self.ecu.cpu.states + us * US, n)
                self.ecu.schedule()
                return

    def done(self):
        n = self.sending[1]
        self.sending = None
        r = self.r
        o = n << 4
        r[o | 1] = r[o | 1] & 0xCF | 0x10            # TxRqst cleared
        r[1] = r[1] & 0xF8 | 0x08                    # TxOK, the last error none
        ident = (r[o | 2] << 8 | r[o | 3]) >> 5
        size = min(r[o | 6] >> 4, 8)
        self.ecu.sent.append((self.ecu.time, ident, bytes(r[o + 7:o + 7 + size])))
        self.look()

    def receive(self, ident, data):
        """A frame of another unit's: into the object that is set up for
        it, NewDat set, the length and the bytes stored. The object, or
        None where no object takes it."""
        r = self.r
        if self.off or r[0] & 1:
            return None
        for n in range(1, 16):
            o = n << 4
            if r[o] >> 6 != 2 or r[o | 6] & 8:
                continue
            mask = r[6] << 8 | r[7] if n < 15 else (r[6] & r[0x0C]) << 8 | r[7] & r[0x0D]
            want = r[o | 2] << 8 | r[o | 3]
            if (want ^ ident << 5) & mask & 0xFFE0:
                continue
            lost = r[o | 1] & 3 == 2
            r[o | 1] = r[o | 1] & 0xF0 | 0x02 | (0x08 if lost else 0x04)
            r[o | 6] = len(data) << 4 | r[o | 6] & 0x0F
            r[o + 7:o + 7 + len(data)] = data
            r[1] = r[1] & 0xF8 | 0x10                # RxOK
            return n
        return None

    def bus_off(self):
        """The controller off the bus: it stops, sets its own Init."""
        self.off = True
        self.sending = None
        self.r[0] |= 1


class Ecu:
    def __init__(self, image, ram=0x00, analog=None, company=True, wait=CAR_WAIT):
        if len(image) != 0x40000:
            raise ValueError("an image is 262,144 bytes")
        self.flash = bytes(image)
        self.m = bytearray(0x10000)
        self.slow = bytearray(256)
        self.wslow = bytearray(b"\x01" * 256)
        for p in (0x1F, 0xE0, 0xE8):
            self.slow[p] = 1
        for p in [0x00, 0x01, 0x04] + list(range(RAM[0] >> 8, RAM[1] >> 8)):
            self.wslow[p] = 0
        for p in range(0xE1, 0x100):                # answers nothing: a read of it stops
            self.slow[p] = 1
        self.fill = ram
        self.held = {}                              # cells that keep their value whatever is written
        self.low = {}                               # cells' bits that stay 0 whatever is written (`hold()`)
        self.company = company                      # the other units' frames on the bus
        self.analog = {SUPPLY[0]: SUPPLY[1], **(analog or {})}
        self.pins = {}
        self.sent = []
        self.outputs = []                           # (time, channel, level) of the EPA's pins
        self.resets = []
        self.fuel = [[], [], [], []]                # every injection's counts, cylinders 1, 2, 3, 4
        self.opened = []                            # (time, cylinder, counts, the crank's angle): each injection
        self.coils = []                             # (time, the byte, the crank's angle)
        self.serial = []                            # (time, byte) out of the serial port
        self.rpm = 0
        self.shape = None                           # a tooth's time by the half tooth, 0-239, over the mean
        self.writes = None                          # a list: every write outside the registers
        self.bank = 0
        self.inst = False
        self.at = {}                                # state: [what is to happen then]
        self.cpu = Cpu(self)
        self.pace(wait)
        self.can = Can(self)
        self.unknown = {}                           # reads of what the board does not model

    # ---- the ignition
    def power(self, kept=None):
        """The ignition on: the RAM `fill` (or `kept`, as `ram()` gives it
        from the boot before), the program from its reset."""
        m = self.m
        m[:] = bytes(0x10000)
        if isinstance(self.fill, int):
            m[RAM[0]:RAM[1]] = bytes([self.fill]) * (RAM[1] - RAM[0])
            m[0x18:0x200] = bytes([self.fill]) * 0x1E8
            m[0x400:0x500] = bytes([self.fill]) * 0x100
        else:                                       # a generator of noise
            m[RAM[0]:RAM[1]] = self.fill.randbytes(RAM[1] - RAM[0])
            m[0x18:0x200] = self.fill.randbytes(0x1E8)
            m[0x400:0x500] = self.fill.randbytes(0x100)
        if kept is not None:
            m[RAM[0]:RAM[1]] = kept
        self.can = Can(self)
        self.at.clear()
        self.held.clear()
        self.low.clear()
        self.rpm = 0
        self.reset()
        if self.company:
            self.units()

    KEPT = ("bank", "inst", "t", "epa", "full", "pend", "level", "ad_done", "tx_done", "wd", "wd_at",
            "when", "over", "rpm", "half", "turn", "tooth")

    def save(self):
        """The whole ECU as it stands between two instructions, for `back()`,
        as often as wanted."""
        c, copy = self.cpu, self._copy
        return (bytes(self.m), bytes(self.can.r), self.can.sending, self.can.off,
                {k: copy(getattr(self, k)) for k in self.KEPT if hasattr(self, k)},
                {k: list(v) for k, v in self.at.items()}, [len(f) for f in self._lists()],
                (c.pc, c.psw, c.states, c.attn, c.due, c.debt), bytes(self.slow))

    def _lists(self):
        return [self.sent, self.outputs, self.coils, self.serial, self.opened, *self.fuel]

    def _copy(self, v):
        return [self._copy(x) for x in v] if isinstance(v, list) else v

    def back(self, was):
        """The ECU as `save()` found it."""
        c = self.cpu
        self.m[:], self.can.r[:], self.can.sending, self.can.off = was[0], was[1], was[2], was[3]
        for k, v in was[4].items():
            setattr(self, k, self._copy(v))
        self.at = {k: list(v) for k, v in was[5].items()}
        for of, n in zip(self._lists(), was[6]):
            del of[n:]
        c.pc, c.psw, c.states, c.attn, c.due, c.debt = was[7]
        self.slow[:] = was[8]
        c.rekey()

    def ram(self):
        """The RAM as it stands, for the next `power()`: what the ECU keeps."""
        return bytes(self.m[RAM[0]:RAM[1]])

    def reset(self):
        m = self.m
        for a, b in ((0x200, 0x400), (0x500, 0x1F00), (0x2000, 0xC000)):
            m[a:b] = self.flash[a:b]
        m[0x1F00:0x2000] = bytes(0x100)
        m[0x1FF1] = 0xFF                            # port 5 the bus's own until told
        self._inst()
        m[0xE000:0xE050] = bytes(0x50)
        self.sfr = m                                # the registers' last written value
        self.bank = 0
        self.can.reset()
        self.t = [[0, 0, 0], [0, 0, 0]]             # a timer: count, states a count, since
        self.level = [0] * 10                       # the event channels' pins
        self.epa = [None] * 12                      # armed: (timer, time, control)
        self.full = [0] * 10                        # a capture not read yet
        self.ad_done = None
        self.tx_done = None
        self.pend = 0                               # EPA_PEND1 << 16 | EPA_PEND
        self.m[0x1FB9] = 0x0B
        self.wd = 0
        self.wd_at = None
        self.cpu.reset()
        self.schedule()

    @property
    def time(self):
        return self.cpu.states / STATES

    # ---- the processor's bus
    def code(self, a):
        a &= 0xFFFF
        if a >= 0xC000:
            return self.flash[self.bank * 0x4000 + a - 0xC000]
        if 0x500 <= a < 0x1F00 or 0x2000 <= a < 0xC000 or 0x200 <= a < 0x400:
            return self.flash[a]
        raise Fault(f"an instruction fetched from {a:04X}, where there is no flash")

    def vector(self, a):
        v = self.flash[a] | self.flash[a + 1] << 8
        if v == 0xFFFF:
            raise Fault(f"an interrupt with an empty vector at {a:04X}")
        return v

    def watchdog(self, v):
        """`1E` then `E1`: the counter of 65,536 states (8.2 ms) begun anew."""
        if self.wd == 0x1E and v == 0xE1:
            self.wd_at = self.cpu.states + 0x10000
            self.schedule()
        self.wd = v

    def timer(self, n):
        count, per, since = self.t[n]
        if per:
            count += (self.cpu.states - since) // per
        return count & 0xFFFF

    def _inst(self):
        """The checksum reads the banks as data: with the INST pin taken
        from the bus and held high (P5.1; `0x00382`-`0x003AB`) a data access
        from 0xC000 up reaches the flash an instruction fetch would."""
        on = self.m[0x1FF5] & 2 and not self.m[0x1FF1] & 2
        if bool(on) != self.inst:
            self.inst = bool(on)
            for p in range(0xC0, 0x100):
                self.slow[p] = 1 if on or p >= 0xE0 else 0

    def rb(self, a):
        page = a >> 8
        if self.inst and page >= 0xC0:
            return self.flash[self.bank * 0x4000 + a - 0xC000]
        if page == 0xE8:
            return self.can.read(a & 0xFF)
        if page == 0x1F:
            return self._sfr(a)
        if page == 0xE0 and a < 0xE050:
            if a == LATCH + 1:
                return self.m[LATCH]
            if a not in self.pins:
                self.unknown[a] = self.unknown.get(a, 0) + 1
                return self.m[a]
            v = self.pins[a]
            return v(self) if callable(v) else v
        raise Fault(f"a read of {a:04X}, where nothing answers, near {self.cpu.pc:04X}")

    def rw(self, a):
        if a >> 8 == 0x1F:
            if a in (0x1F9A, 0x1F9E):
                return self.timer((a - 0x1F9A) >> 2)
            if 0x1F62 <= a < 0x1F88 and a & 3 == 2:
                self.full[(a - 0x1F62) >> 2] = 0
        return self.rb(a) | self.rb(a + 1) << 8

    def _sfr(self, a):
        if 0x1F9A <= a <= 0x1F9F and a & 2:
            return self.timer((a & ~1) - 0x1F9A >> 2) >> (8 * (a & 1)) & 0xFF
        if a in (0x1FA2, 0x1FA3):
            return self.pend >> 8 * (a & 1) & 0xFF
        if a == 0x1FA6:
            return self.pend >> 16
        if a == 0x1FA8:
            return self._epaipv()
        if a == 0x1FB9:                             # the serial status: read once
            v = self.m[a]
            self.m[a] = v & 0x0B
            return v
        if a in self.pins:
            v = self.pins[a]
            return v(self) if callable(v) else v
        # a pin with nobody on it: driven by its own register where it is an output
        if a == 0x1FD6:                             # port 1: the first eight channels' pins
            mode = self.m[0x1FD0]
            v = sum(b << n for n, b in enumerate(self.level[:8]))
            return v & mode | self.m[0x1FD4] & ~mode & 0xFF
        if a in (0x1FD7, 0x1FCF):
            return self.m[{0x1FD7: 0x1FD5, 0x1FCF: 0x1FCD}[a]]
        if a == 0x1FF7:
            return self.m[0x1FF5]
        return self.m[a]

    def wb(self, a, v):
        if self.writes is not None:
            self.writes.append((a, v, self.cpu.pc))
        page = a >> 8
        if page == 0xE8:
            self.can.write(a & 0xFF, v)
        elif a == LATCH:
            self.m[a] = v
            if self.bank != v & 0x0F:
                self.bank = v & 0x0F
                self.cpu.rekey()
        elif page == 0xE0 and a < 0xE050:
            if a == COILS and v != self.m[a]:
                self.coils.append((self.time, v, self.angle()))
            self.m[a] = v
            if PULSE <= a < PULSE + 8 and a & 1:    # a word's high byte: an injection
                k = a - PULSE >> 1
                counts = -(self.m[a - 1] | v << 8) & 0xFFFF
                self.fuel[k].append(counts)
                self.opened.append((self.time, k + 1, counts, self.angle()))
        elif page == 0x1F:
            self._sfr_write(a, v)
        elif RAM[0] <= a < RAM[1] or a < 0x200 or 0x400 <= a < 0x500:
            # a page watched (`writes`) or with a cell held
            self.m[a] = self.held.get(a, v) & ~self.low.get(a, 0)
        else:
            raise Fault(f"a write of {v:02X} to {a:04X}, where nothing takes it, "
                        f"near {self.cpu.pc:04X}")

    def ww(self, a, v):
        if a >> 8 == 0x1F:
            if self.writes is not None:
                self.writes.append((a, v, self.cpu.pc))
            self.m[a], self.m[a + 1] = v & 0xFF, v >> 8
            self._word(a, v)
        else:
            self.wb(a, v & 0xFF)
            self.wb(a + 1, v >> 8)

    def watch(self, on=True):
        """Every write outside the registers kept in `writes` from now."""
        self.writes = [] if on else None
        held = {a >> 8 for a in (*self.held, *self.low)}
        for p in [0x04] + list(range(RAM[0] >> 8, RAM[1] >> 8)):
            self.wslow[p] = 1 if on or p in held else 0

    def hold(self, a, v=None, low=0):
        """From now on the RAM cell `a` stands at `v`, or its bits `low` at 0,
        whatever the program writes there: at the write, so that not one
        instruction reads anything else."""
        if v is not None:
            self.held[a] = self.m[a] = v
        self.low[a] = self.low.get(a, 0) | low
        self.m[a] &= ~low
        self.wslow[a >> 8] = 1

    # ---- the peripherals
    def _sfr_write(self, a, v):
        self.m[a] = v
        if a in (0x1F98, 0x1F9C):
            self._word(a, v)
        elif 0x1F60 <= a < 0x1F90 and a & 3 == 0:
            self._word(a, v | self.m[a + 1] << 8)
        elif a == 0x1FAC:
            self._word(a, v)
        elif a == 0x1FBA:                           # a byte out: ten bits at the port's rate
            self.m[0x1FB9] &= ~0x08
            baud = (self.m[0x1FBC] | self.m[0x1FBD] << 8) & 0x7FFF
            self.tx_done = self.cpu.states + 10 * 8 * (baud + 1)
            self.serial.append((self.time, v))
            self.schedule()
        elif a in (0x1FA4, 0x1FA6):
            self._mux()
        elif a in (0x1FF1, 0x1FF5):
            self._inst()

    def _word(self, a, v):
        if a == 0x1F98 or a == 0x1F9C:
            n = (a - 0x1F98) >> 2
            count = self.timer(n)
            inner = v & 0x80 and v >> 3 & 7 in (0, 2)
            if v & 0x80 and not v & 0x40:
                raise Fault("a timer counting down is not modelled")
            self.t[n] = [count, 2 << (v & 7) if inner else 0, self.cpu.states]
        elif a in (0x1F9A, 0x1F9E):
            n = (a - 0x1F9A) >> 2
            self.t[n][0], self.t[n][2] = v, self.cpu.states
        elif 0x1F60 <= a < 0x1F90:
            n = (a - 0x1F60) >> 2
            con = self.m[0x1F60 + 4 * n]
            if a & 2:
                if con & 0x40:
                    self.epa[n] = (con >> 7, v, con)
            elif not con & 0x40:
                self.epa[n] = None
            elif self.epa[n] is not None:
                self.epa[n] = (con >> 7, self.epa[n][1], con)
        elif a == 0x1FAC:
            if v & 0x08:
                self._convert()
        elif a in (0x1FA0, 0x1FA2, 0x1FA4, 0x1FA6):
            self._mux()
        self.schedule()

    def _convert(self):
        con = self.m[0x1FAC]
        self.m[0x1FAA] = self.m[0x1FAA] & 0xF0 | 0x08 | con & 7
        t = self.m[0x1FAF]                          # AD_TIME: sample and convert
        states = 4 * (t >> 5) + 1 + (10 if not con & 0x10 else 8) * ((t & 0x1F) + 1) + 2
        self.ad_done = self.cpu.states + states
        self.schedule()

    def volts(self, channel):
        """The ten bits of a channel (0-7) with the multiplexers as they
        stand (`0xE03D`): `analog[(mux, channel)]`, `analog[channel]`, a number
        or a function of the ECU."""
        mux = self.m[0xE03D] & 7
        v = self.analog.get((mux, channel), self.analog.get(channel, 512))
        return v(self) if callable(v) else v

    def _mux(self):
        """EPAx asked for while an unmasked source of it is pending."""
        mask = self.m[0x1FA0] | self.m[0x1FA1] << 8 | self.m[0x1FA4] << 16
        if self.pend & mask:
            self.cpu.pend(EPAX)

    def _epaipv(self):
        """The highest source's number, 0x14 for EPA4 down to 1; read, it is
        cleared (Table 10-7)."""
        mask = self.m[0x1FA0] | self.m[0x1FA1] << 8 | self.m[0x1FA4] << 16
        on = self.pend & mask
        for k in range(16):
            if on >> (15 - k) & 1:
                self.pend &= ~(1 << 15 - k)
                return 0x14 - k
        for k in range(4):
            if on >> (19 - k) & 1:
                self.pend &= ~(1 << 19 - k)
                return 4 - k
        return 0

    def _flag(self, n):
        """Channel `n`'s event (10, 11: the compare-only two)."""
        if n < 4:
            self.cpu.pend((EPA0, EPA1, EPA2, EPA3)[n])
        else:
            self.pend |= 1 << (19 if n == 10 else 18 if n == 11 else 19 - n)
            self._mux()

    def match(self, n):
        """Channel `n`'s compare event."""
        timer, when, con = self.epa[n]
        act = con >> 4 & 3
        if act:
            level = {1: 0, 2: 1}.get(act)
            if level is None:
                level = 1 - self.level[n] if n < 10 else 1
            self.outputs.append((self.time, n, level))
            was = self.level[n] if n < 10 else level
            if n < 10:
                self.level[n] = level
            if n == 0 and level != was:
                # EPA0's pin is TIMER2's clock: in the wheel's gap the
                # program makes the two teeth that are not there itself
                self.count2()
        if con & 1:
            which = timer ^ (con >> 1 & 1)
            self.t[which][0], self.t[which][2] = 0, self.cpu.states
        if con & 4 and self.m[0x1FAC] & 0x08 == 0:
            self._convert()
        if not con & 8:
            self.epa[n] = None
        else:
            self.epa[n] = (timer, when, con)
        self._flag(n)

    def edge(self, n, level):
        """A pin of channel `n` (0-9) going to `level`: a capture, if the
        channel is set to take that edge."""
        self.level[n] = level
        con = self.m[0x1F60 + 4 * n]
        if con & 0x40 or not con >> 4 & (2 if level else 1):
            return
        if self.full[n] and not con & 1:            # not read: the new one is lost
            if n < 10:
                self.pend |= 1 << (9 - n)
                self._mux()
            return
        t = self.timer(con >> 7)
        a = 0x1F62 + 4 * n
        self.m[a], self.m[a + 1] = t & 0xFF, t >> 8
        self.full[n] = 1
        if con & 2:
            other = 1 - (con >> 7)
            self.t[other][0], self.t[other][2] = 0, self.cpu.states
        self._flag(n)

    def count2(self):
        """An edge on TIMER2's clock pin."""
        if self.m[0x1F9C] & 0x98 == 0x88 and self.m[0x1F9C] & 0x80:
            self.t[1][0] = self.t[1][0] + 1 & 0xFFFF
            if not self.t[1][0]:
                self.pend |= 1 << 16                # OVRTM2
                self._mux()
            for n in range(12):
                e = self.epa[n]
                if e and e[0] == 1 and e[1] == self.t[1][0]:
                    self.match(n)

    # ---- the other units
    UNITS = ((0x1A0, 7.5, "00400100FEFE001B"), (0x320, 20, "0102170000000000"))

    def units(self):
        """The brake unit's and the cluster's frames from now on, as a
        capture has them with the car standing: without them the program
        sets the controller up anew every half second."""
        for ident, ms, data in self.UNITS:
            self._unit(ident, ms, bytes.fromhex(data))

    def _unit(self, ident, ms, data):
        self.can.receive(ident, data)
        self.later(1000 * ms, lambda: self._unit(ident, ms, data))

    # ---- time
    def later(self, us, what):
        """`what()` called `us` from now."""
        self.at.setdefault(self.cpu.states + int(us * US), []).append(what)
        self.schedule()

    def _next(self, e):
        """The state at which an armed channel's TIMER1 compare comes."""
        per = self.t[0][1]
        if not per or e[0]:
            return NEVER
        left = e[1] - self.timer(0) & 0xFFFF
        if left == 0:
            return self.cpu.states
        since = (self.cpu.states - self.t[0][2]) % per
        return self.cpu.states + left * per - since

    def _over(self):
        """The state at which TIMER1 turns over."""
        count, per, since = self.t[0]
        if not per:
            return NEVER
        left = 0x10000 - self.timer(0)
        return self.cpu.states + left * per - (self.cpu.states - since) % per

    def schedule(self):
        self.over = self._over()
        self.when = [self._next(e) if e else NEVER for e in self.epa]
        self.cpu.due = min(self.when + [
            self.over,
            self.ad_done or NEVER, self.tx_done or NEVER,
            self.wd_at or NEVER,
            self.can.sending[0] if self.can.sending else NEVER,
            min(self.at) if self.at else NEVER])

    def tick(self, now):
        if self.over <= now:
            self.pend |= 1 << 17                    # OVRTM1
            self._mux()
        for n in range(12):
            if self.when[n] <= now and self.epa[n]:
                self.match(n)
                if self.epa[n]:                     # once a round of the timer
                    self.when[n] = now + 65536 * self.t[0][1]
        if self.ad_done and self.ad_done <= now:
            self.ad_done = None
            v = self.volts(self.m[0x1FAC] & 7) & 0x3FF
            self.m[0x1FAA] = v << 6 & 0xC0 | self.m[0x1FAC] & 7
            self.m[0x1FAB] = v >> 2
            self.cpu.pend(AD)
        if self.tx_done and self.tx_done <= now:
            self.tx_done = None
            self.m[0x1FB9] |= 0x28
            self.cpu.pend(TI)
        if self.can.sending and self.can.sending[0] <= now:
            self.can.done()
        while self.at and min(self.at) <= now:
            for what in self.at.pop(min(self.at)):
                what()
        if self.wd_at and self.wd_at <= now:
            raise Reset("the watchdog")
        self.schedule()

    # ---- the crank
    CAM = 38                        # the half tooth at which the camshaft's pin turns: the car's own place,
    #                                 `D3EB` 155, 105 degCA behind the gap (captures 165 and 166; 60, 171 degCA,
    #                                 until 30/12/2026, when no capture had shown it)

    def crank(self, rpm):
        """The crank turning at `rpm` from now (0: it stands): 60 teeth less
        two on EPA0's pin, which is TIMER2's clock as well -- the capture on
        the falling edge, the count on both."""
        was, self.rpm = self.rpm, rpm
        if rpm and not was:
            self.tooth = self.cpu.states, 1
            self.half, self.turn = 0, 0
            self._tooth()

    def _tooth(self):
        if not self.rpm:
            return
        n = self.half
        if n < 116:                                 # 58 teeth, two edges each
            level = n & 1 ^ 1
            if level != self.level[0]:
                self.count2()
                self.edge(0, level)
        if self.half == 0:
            self.turn ^= 1
        if self.half == self.CAM:
            self.edge(5, self.turn)
        self.half = (n + 1) % 120
        t = 500_000 / self.rpm
        t *= self.shape(self.half + 120 * self.turn) if self.shape else 1
        self.tooth = self.cpu.states, t * US
        self.later(t, self._tooth)

    def angle(self):
        """Degrees of the crank, 0-720, since the wheel's first tooth; 0
        with the crank still. **`turn` turns over as half tooth 0 is taken**,
        so through the last one (`half` 0 already, 357-360) it is still
        this turn's: to 24/12/2026 the angle read a whole turn out there."""
        if not self.rpm:
            return 0.0
        at, long = self.tooth
        n = (self.half - 1) % 120 + 120 * self.turn
        return 3 * (n + min((self.cpu.states - at) / long, 1.0))

    def pulses(self):
        """The four injectors' mean pulse in counts since `fuel` was last
        emptied, cylinders 1, 2, 3, 4; 0 for one that did not open. **Not
        the firing order the ECU's own cells stand in** (`FED` in
        preflash.py is 1, 3, 4, 2): read off the four fed at the idle,
        131 / 136 / 134 / 127 there, against what the latches took."""
        return [sum(f) / len(f) if f else 0 for f in self.fuel]

    def key(self):
        """What the desk has no hardware for, from now on: the immobiliser's
        answer (without it the spark is held back 0.7 s into the start), the
        throttle body's faults as none (bits 1, 2 and 4 of C0F4: no actuator
        moves when it is told to, and the ECU would keep to its substitute),
        no fault of the road speed's (bit 2 of C0F8), which `drive()` gives,
        and the idle switch (E028 bit 7, 0 closed) by the plate.

        **Held, not put right every millisecond** as all of it was to
        24/12/2026: what was put right from outside up to a millisecond
        later the program had found wrong in between, and of a hundred half
        turns one to four went without their injection.

        **The side file of the owner's** (`extras`) adds cells to hold and to
        set, and says which of these to leave alone."""
        more = extras()
        leave = [a for a, in more.get("leave", ())]
        for a, v in more.get("hold", ()):
            self.hold(a, v)
        for a, keep, put in more.get("set", ()):
            self.m[a] = self.m[a] & keep | put
        for a, low in ((0xC0F4, 0x16), (0xC0F8, 0x04)):
            if a not in leave:
                self.hold(a, low=low)
        self.pins[0xE028] = lambda e: 0x00 if e.analog.get((0, 4), 0) > 820 else 0x80
        if 0x98 not in leave:
            self.answer()

    def answer(self):
        """The immobiliser's put into its cell, every millisecond."""
        self.m[0x98] &= ~0x10
        self.later(1000, self.answer)

    def pace(self, wait=CAR_WAIT):
        """As slow as the car's from now on, **as an `Ecu` is from the start**
        (*the maintainer*, 24/12/2026: whatever is simulated is run at the
        car's pace too); 0 is the desk's own quicker one, for a figure
        beside it. The car's bus's wait states are in none of what we have,
        and `CAR_WAIT` is the one figure that gives the pass and the slow
        loop the lengths measured on the car (README, *The car's pace*)."""
        self.cpu.waits(wait)

    def drive(self, speed):
        """The road speed from now on, km/h: the cell the speedometer's
        pulses end in (D279, 1.28 km/h a unit) held at it."""
        self.hold(0xD279, min(int(speed / 1.28 + 0.5), 255))

    def run(self, seconds, stop=(), resets=3):
        """`seconds` of the ECU's time, or until the program counter stands
        in `stop`. A reset the program or the watchdog asks for is noted in
        `resets` and gone through; more than `resets` of them stop it."""
        end = self.cpu.states + int(seconds * STATES)
        while self.cpu.states < end:
            try:
                return self.cpu.run(end - self.cpu.states, stop)
            except Reset as r:
                self.resets.append((self.time, str(r), self.m[0xC594]))
                if len(self.resets) > resets:
                    raise Fault(f"{len(self.resets)} resets: {self.resets[-3:]}") from None
                self.wd_at = None
                self.reset()
        return self.cpu.pc
