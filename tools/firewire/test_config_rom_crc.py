"""Offline regression checks, including independent CRCs recorded in the public log."""

import binascii
import unittest

from config_rom_crc import exit_code, inspect_rom, parse_binary, parse_log


# Values from logs/console/2026-12-07-1648-boot-IMDB-rafael-sci3.txt.
# Both GUID quadlets remain unknown; they are never filled with zeros.
PUBLIC_ROM = (
    0x0420EBE1, 0x31333934, 0x00FF2000, None, None,
    0x00040F09, 0x030008C3, 0x8100000E, 0x0C0083C0, 0xD1000001,
    0x000AEB10, 0x1200609E, 0x13010483, 0x3800609E, 0x390104D8,
    0x54004000, 0x3A000A08, 0x3D000004, 0x14060000, 0x17000025,
    0x81000006, 0x0004FAD7, 0, 0, 0x436F6E74, 0x65782020,
    0x0006B260, 0, 0, 0x68702038, 0x31356D66, 0x70202020, 0x20202020,
)


def public_words():
    return {i * 4: value for i, value in enumerate(PUBLIC_ROM)}


def log_text(direction, words):
    return "\n".join("%s CONFIG ROM %02X: %s" % (
        direction, offset, "[GUID omitido]" if value is None else "%08X" % value)
        for offset, value in sorted(words.items()))


class CRCChecks(unittest.TestCase):
    def test_independent_standard_vector(self):
        self.assertEqual(binascii.crc_hqx(b"123456789", 0), 0x31C3)

    def test_public_known_blocks_and_redacted_header(self):
        blocks = inspect_rom(public_words())
        self.assertEqual(blocks[0]["status"], "incomplete")
        self.assertEqual(blocks[0]["missing_offsets"], ["0x0C", "0x10"])
        self.assertNotIn("computed_crc", blocks[0])
        self.assertEqual({b["offset"]: b.get("computed_crc") for b in blocks[1:]},
                         {"0x14": "0F09", "0x28": "EB10", "0x54": "FAD7", "0x68": "B260"})
        self.assertTrue(all(b["status"] == "ok" for b in blocks[1:]))
        self.assertEqual(exit_code(blocks), 2)

    def test_corrupted_payload_detected(self):
        words = public_words()
        words[0x60] ^= 1
        blocks = inspect_rom(words)
        self.assertEqual(next(b for b in blocks if b["offset"] == "0x54")["status"], "mismatch")
        self.assertEqual(exit_code(blocks), 1)

    def test_snapshots_and_directions_never_merge(self):
        first = public_words()
        second = public_words()
        second.pop(0x60)
        text = log_text("WRITE", first) + "\n" + log_text("READ", first) + "\n" + log_text("READ", second)
        chosen, metadata = parse_log(text)
        self.assertEqual(metadata["snapshot_count"], 2)
        self.assertEqual(metadata["snapshot_index"], 1)
        self.assertNotIn(0x60, chosen)
        self.assertEqual(parse_log(text, snapshot=0)[0][0x60], first[0x60])
        self.assertEqual(parse_log(text, direction="WRITE")[1]["snapshot_count"], 1)

    def test_binary_big_endian_valid_rom(self):
        payload = [0x31333934, 0, 0, 0]
        data = b"".join(word.to_bytes(4, "big") for word in payload)
        header = 0x04040000 | binascii.crc_hqx(data, 0)
        rom = header.to_bytes(4, "big") + data + bytes(4)  # empty root, CRC=0
        blocks = inspect_rom(parse_binary(rom))
        self.assertEqual(exit_code(blocks), 0)
        self.assertEqual(blocks[0]["length_quadlets"], 4)

    def test_truncation_and_invalid_pointer(self):
        words = public_words()
        words.pop(0x64)
        self.assertEqual(next(b for b in inspect_rom(words) if b["offset"] == "0x54")["status"], "incomplete")
        words[0x24] = 0xD1FFFFFF
        self.assertEqual(exit_code(inspect_rom(words)), 3)

    def test_malformed_input_rejected(self):
        for text in ("", "READ CONFIG ROM 04: 31333934", "READ CONFIG ROM 00: unknown",
                     "READ CONFIG ROM 00: 0420EBE1\nREAD CONFIG ROM 05: 00000000"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_log(text)
        for data in (b"", b"123", bytes(1028)):
            with self.subTest(size=len(data)), self.assertRaises(ValueError):
                parse_binary(data)


if __name__ == "__main__":
    unittest.main()
