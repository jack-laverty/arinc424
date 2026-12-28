from pytest import raises

from arinc424.procedures import (ProcedureCatalog, iter_entries, iter_procedures,
                                 load_procedures)


def line(section='PD', *, site='XTST', name='DEMO', route='1', transition='',
         variant=' ', qualifiers='  ', sequence='010', continuation='0', app='',
         fix='ABCDE', course='0925', distance='0050', region='XX', customer='XYZ'):
    raw = list(' ' * 123 + '000012501')

    def put(i, value):
        raw[i:i + len(value)] = value

    put(0, 'S' + customer + section[0] + ' ' + site + region + section[1])
    put(13, name.ljust(6) + route + transition.ljust(5) + variant + sequence)
    if fix:
        put(29, fix.ljust(5) + region + 'EA')
    put(38, continuation)
    if app:
        put(39, app)
    else:
        put(43, 'R')
        put(47, 'TF' if fix else 'VM')
        put(50, 'TESTXX')
        put(70, course + distance + 'D ')
        put(82, '+')
        put(84, '03000FL12018000210')
        put(118, qualifiers)
    assert len(raw) == 132
    return ''.join(raw)


def test_leg_constraints_and_raw_records():
    primary = line(continuation='1')
    parts = [line(continuation=str(i), app=app) for i, app in enumerate('EPWJ', 2)]
    proc, = iter_procedures(['HDR1', primary, *parts])
    leg, = proc.routes[0].legs
    assert leg.fix.identifier == 'ABCDE'
    assert leg.fix.section == 'EA'
    assert leg.recommended_navaid.identifier == 'TEST'
    assert leg.recommended_navaid.section == 'D'
    assert leg.path_termination == 'TF' and leg.turn_direction == 'R'
    assert leg.magnetic_course_deg == 92.5 and leg.true_course_deg is None
    assert leg.distance_nm == 5 and leg.time_minutes is None
    assert leg.altitude_description == '+'
    assert leg.altitude.feet == 3000 and leg.altitude.flight_level is None
    assert leg.altitude_2.flight_level == 120 and leg.altitude_2.feet is None
    assert leg.transition_altitude.feet == 18000 and leg.speed_limit_knots == 210
    assert leg.source.primary.fields['Sequence Number'] == '010'
    assert leg.source.primary.number == 2 and leg.source.primary.raw == primary
    assert [p.application for p in leg.continuations] == list('EPWJ')
    assert [p.source.raw for p in leg.continuations] == parts
    assert all(p.fields['Application Type'] == p.application for p in leg.continuations[:3])
    assert leg.continuations[-1].source.record is None
    assert leg.continuations[-1].source.number == 6


def test_route_keys_and_order():
    data = [line(sequence='020'), line(transition='WEST'), line(route='2'),
            line(qualifiers=' A'), line(variant='B'), line(sequence='005')]
    proc, = iter_procedures(data)
    assert len(proc.routes) == 5
    assert [leg.sequence for leg in proc.routes[0].legs] == [5, 20]
    assert proc.routes[1].transition_identifier == 'WEST'
    assert proc.routes[3].qualifiers == ('', 'A')
    assert proc.routes[4].variant == 'B'
    assert [e.primary.raw for e in proc.source_records] == data


def test_all_sections_and_filters(tmp_path):
    lines = [line(s) for s in ('PD', 'PE', 'PF', 'HD', 'HE', 'HF')]
    lines.extend([line(site='XALT'), line(region='YY'), line(customer='QRS')])
    path = tmp_path / 'synthetic.pc'
    path.write_text('\n'.join(lines))
    catalog = load_procedures(path, airport='xtst', icao_codes={'XX'})
    assert len(catalog) == 7
    assert [p.kind for p in catalog][:3] == ['SID', 'STAR', 'APPROACH']
    assert len(catalog.lookup('demo', kind='star')) == 2
    heli, = catalog.lookup(section='HF')
    assert heli.is_heliport and heli.kind == 'APPROACH'
    other, = catalog.lookup(customer_code='QRS')
    assert other.source_records[0].primary.number == 9
    with raises(ValueError, match='Ambiguous'):
        catalog['DEMO']
    with raises(KeyError):
        catalog['UNKNOWN']


def test_interleaved_blocks_and_missing_fix():
    catalog = ProcedureCatalog(iter_entries([line(sequence='020'), line(name='OTHER'),
                                             line(fix='', course='087T', distance='T015')]))
    leg, second = catalog['DEMO'].routes[0].legs
    assert leg.fix is None and leg.path_termination == 'VM'
    assert leg.true_course_deg == 87 and leg.magnetic_course_deg is None
    assert leg.time_minutes == 1.5 and leg.distance_nm is None
    assert second.sequence == 20


def test_invalid_chains_and_repeated_sequences():
    with raises(ValueError, match='Missing continuation'):
        list(iter_procedures([line(continuation='1')]))
    with raises(ValueError, match='Unexpected'):
        list(iter_procedures([line(continuation='1'), line(continuation='3', app='P')]))
    with raises(ValueError, match='sequence'):
        list(iter_procedures([line(sequence='BAD')]))
    proc, = iter_procedures([line(), line()])
    assert len(proc.routes[0].legs) == 2
