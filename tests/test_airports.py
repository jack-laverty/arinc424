import unittest
from decimal import Decimal
from io import StringIO

from arinc424.airports import AirportCatalog, iter_entries


def line(section='PA', seq='0', region='AA', pad='', app=' '):
    """Artificial fixed-width records with no external data dependency."""
    raw = list(('SXYZ' + section[0] + ' TEST' + region + section[1]).ljust(123) + '000012501')

    def put(start, value):
        raw[start:start + len(value)] = value

    if section.endswith('V'):
        put(13, 'TWR0123500 V' + seq)
        put(98, 'TEST TOWER')
    else:
        put(13, 'RW18' if section == 'PG' else 'XYZ' + pad)
        put(21, seq + app)
        if seq in '01':
            if section == 'PG':
                put(22, '03500')
            else:
                put(51, 'W0025-0010')
                put(93, 'TEST FIELD')
            put(32, 'S26300000E125000000')
    return ''.join(raw)


class AirportTests(unittest.TestCase):
    def test_order_and_fields(self):
        primary = line(seq='1')
        unknown = line(seq='2', app='J')
        lines = ['HDR1', line('PG'), line('PV'), primary, unknown]
        catalog = AirportCatalog(iter_entries(StringIO('\r\n'.join(lines))))
        site = catalog['TEST']
        self.assertEqual((site.latitude, site.longitude), (-26.5, 125))
        self.assertEqual((site.elevation_ft, site.magnetic_variation_deg), (-10, -2.5))
        self.assertEqual(site.source.primary.raw, primary)
        self.assertEqual(site.source.primary.number, 4)
        self.assertEqual(site.source.primary.fields['Airport Name'], 'TEST FIELD'.ljust(30))
        self.assertEqual(site.source.continuations[0].raw, unknown)
        self.assertIsNone(site.source.continuations[0].record)
        self.assertEqual(site.runways[0].length_ft, 3500)
        self.assertEqual(site.communications[0].frequency_mhz, Decimal('123.5'))

    def test_multiple_sites(self):
        catalog = AirportCatalog(iter_entries([line(), line('HA', pad='H1'), line('HA', pad='H2'),
                                               line('HV'), line(region='BB'), line('PG', region='CC')]))
        self.assertEqual(len(catalog.sites), 4)
        self.assertEqual(len(catalog.unattached), 1)
        with self.assertRaises(ValueError):
            catalog['TEST']
        with self.assertRaises(KeyError):
            catalog['NONE']
        pad, = catalog.lookup('TEST', pad='H1')
        self.assertEqual(pad.communications[0].call_sign, 'TEST TOWER')
        airport, = catalog.lookup('TEST', section='PA', icao_code='AA')
        self.assertFalse(airport.communications)

    def test_sequence_errors(self):
        for rows in ([line(seq='2')], [line(seq='1')], [line(seq='1'), line(seq='3')],
                     [line(seq='1'), line(seq='2', region='BB')], [line()[:-1]]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                list(iter_entries(rows))

    def test_supported_continuation_and_alphabetic_sequence(self):
        rows = [line(seq=s, app='P') for s in '123456789A']
        entry, = iter_entries(rows)
        self.assertEqual(len(entry.continuations), 9)
        self.assertEqual(entry.continuations[-1].record.continuation, 'A')
