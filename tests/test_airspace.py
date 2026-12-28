import math

import pytest

from arinc424.airspace import AirspaceCatalog, AltitudeLimit


def row(sequence='0010', multiple=' ', continuation='0', via='CE', region='XX'):
    key = 'SXYZUR' + region + 'R999'.ljust(11) + multiple + sequence + continuation
    if continuation == '2':
        return (key + 'JEXAMPLE').ljust(123) + '000012501'
    body = key + 'LN   ' + via
    if via == 'CE':
        body = body.ljust(51) + 'S30000000E1200000000010'
    else:
        body += 'N20000000W010000000'
    return body.ljust(81) + 'GND   FL125MTEST AREA'.ljust(42) + '000012501'


def test_circle_and_original_records():
    lines = [row(continuation='1'), row(continuation='2')]
    area = AirspaceCatalog(lines)['R999']
    assert area.name == 'TEST AREA'
    assert area.lower_limit.reference == 'surface'
    assert area.upper_limit.flight_level == 125
    circle, = area.boundaries
    assert circle.ends_ring and circle.start is None
    assert circle.radius_metres == 1852
    assert circle.origin.coordinates_radians() == pytest.approx((-math.pi / 6, 2 * math.pi / 3))
    entry, = area.source_records
    assert entry.primary.fields['Boundary Via'] == 'CE'
    assert entry.primary.raw == lines[0]
    assert entry.continuations[0].raw == lines[1]
    assert entry.continuations[0].number == 2


def test_segments_and_distinct_areas():
    catalog = AirspaceCatalog([row('0020', via='HE'), row(via='G '),
                               row(multiple='A'), row(region='XY')])
    with pytest.raises(KeyError):
        catalog['R999']
    assert len(catalog.lookup('R999')) == 3
    area, = catalog.lookup('R999', icao_code='XX', multiple_code='')
    assert [leg.sequence for leg in area.legs] == ['0010', '0020']
    first, last = area.boundaries
    assert first.start.coordinates_degrees() == (20, -10)
    assert not first.ends_ring and last.ends_ring


def test_limits_and_missing_continuation():
    assert AltitudeLimit.parse('01500A') == AltitudeLimit('01500A', 'AGL', feet=1500)
    assert AltitudeLimit.parse('OTHER ').code == 'OTHER'
    with pytest.raises(ValueError, match='Missing continuation'):
        AirspaceCatalog([row(continuation='1')])


def controlled(multiple=' ', cont='0'):
    base = row(continuation=cont)
    key = 'SXYZUCXXKXTST PAC  ' + multiple
    if cont == '2':
        return (key + '00102A').ljust(123) + base[-9:]
    return key + base[20:93] + 'TEST 123.45'.ljust(30) + base[-9:]


def test_controlled_sources_and_lookup():
    primary, continuation = controlled(cont='1'), controlled(cont='2')
    catalog = AirspaceCatalog([row(), primary, continuation, controlled('B')])
    assert len(catalog.areas) == 1
    assert len(catalog.controlled) == 2
    area, = catalog.lookup_controlled(centre='XTST', icao_code='XX', airspace_type='K',
                                      classification='C', multiple_code='')
    source, = area.source_records
    assert source.primary.raw == primary
    assert source.continuations[0].raw == continuation
    assert source.continuations[0].fields['Application Type'] == 'A'
    assert area.boundaries[0].radius_metres == 1852
    assert area.upper_limit.flight_level == 125


def test_frequency_evidence():
    from decimal import Decimal
    from arinc424.airports import Communication

    area, = AirspaceCatalog([controlled()]).controlled
    label, = area.frequency_boundaries()
    assert label.frequency_mhz == Decimal('123.45')
    assert label.evidence == 'name'
    assert label.boundaries == area.boundaries
    radio = Communication('APP', 'TEST', 'V', Decimal('123.450'), '', area.source_records[0])
    linked, = area.frequency_boundaries([radio])
    assert linked.links == (radio,)
    assert linked.evidence == 'linked'
    assert linked.lower_limit.reference == 'surface'
