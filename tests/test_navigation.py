import math
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from arinc424.navigation import iter_points, load_navigation


def line(section, seq='0', app='', code='VD'):
    chars = [' '] * 132

    def put(index, value):
        chars[index:index + len(value)] = value

    put(0, 'SXYZ')
    if section[0] in 'PH':
        put(4, section[0] + ' TST1AA' + section[1])
    else:
        put(4, section)
    put(13, 'TEST')
    put(19, 'AA' + seq)
    put(123, '000012501')
    if app:
        put(22, app + 'ABCD')
    else:
        put(32, 'S30000000E120000000')
        if section == 'D ':
            put(22, '11640' + code)
            put(55, 'S30300000E120150000')
            put(74, 'E008000035')
        elif section in ('PN', 'DB'):
            put(22, '02405H')
            put(74, 'W0020')
        else:
            put(26, 'WIF')
            put(74, 'E0022')
            put(98, 'TEST FIX')
    return ''.join(chars)


class NavigationTests(unittest.TestCase):
    def test_continuations_and_coordinates(self):
        raw = line('EA', '1')
        fix, = iter_points(['HDR1', raw, line('EA', '2', 'P')])
        self.assertEqual(fix.source.primary.raw, raw)
        self.assertEqual(fix.source.primary.number, 2)
        self.assertEqual(fix.fir_identifiers, ('ABCD',))
        self.assertEqual(fix.coordinates_degrees(), (-30, 120))
        self.assertAlmostEqual(fix.coordinates_radians().latitude, -math.pi / 6)
        self.assertAlmostEqual(fix.coordinates_radians().longitude, 2 * math.pi / 3)
        self.assertEqual(fix.magnetic_variation_deg, 2.2)

    def test_paired_facilities(self):
        for code, kind in [('VD', 'DME'), ('VT', 'TACAN')]:
            with self.subTest(code=code):
                vor, other = iter_points([line('D ', '1', code=code), line('D ', '2', 'J')])
                self.assertEqual(other.kind, kind)
                self.assertEqual(other.identifier, vor.identifier)
                self.assertIs(vor.source, other.source)
                self.assertIsNone(other.source.continuations[0].record)
                self.assertEqual(vor.frequency_mhz, Decimal('116.4'))
                self.assertEqual(vor.station_declination_deg, 8)
                self.assertEqual(other.elevation_ft, 35)
                self.assertEqual(other.coordinates_degrees(), (-30.5, 120.25))
                self.assertNotEqual(vor.latitude, other.latitude)

    def test_lookup_and_ndb_units(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'fixture.pc'
            path.write_text('\n'.join(line(s) for s in ('PC', 'HC', 'DB', 'PN')))
            catalog = load_navigation(path)
        with self.assertRaises(ValueError):
            catalog.waypoints['TEST']
        with self.assertRaises(KeyError):
            catalog.navaids['NONE']
        fix, = catalog.waypoints.lookup('test', section='HC', context='TST1')
        self.assertEqual(fix.name, 'TEST FIX')
        ndb, = catalog.navaids.lookup('TEST', kind='NDB', section='PN')
        self.assertEqual(ndb.frequency_khz, Decimal('240.5'))
        self.assertEqual(ndb.frequency_mhz, Decimal('0.2405'))
        self.assertEqual(ndb.magnetic_variation_deg, -2)

    def test_invalid_sequence(self):
        with self.assertRaises(ValueError):
            list(iter_points([line('EA', '1'), line('EA', '3', 'P')]))
