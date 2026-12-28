import pytest

from arinc424.record import Record

LINE = "SUSAP KSEAK1DMOUNT12ALL   010ELN  K1D 1VE     IF                                         18000                             045968507"


def read_record(line=LINE):
  record = Record()
  assert record.read(line)
  return record


def test_raw_values():
  record = read_record()
  values = record.raw_values()
  # no field is lost to a duplicate name
  assert len(values) == len(record.fields)
  assert values['Airport Identifier'] == 'KSEA'
  assert values['SID/STAR/Approach Identifier'] == 'MOUNT1'
  assert values['Fix Identifier'] == 'ELN  '


def test_raw_values_empty_record():
  assert Record().raw_values() == {}


@pytest.mark.parametrize('name, default, expected', [
  ('Sequence Number', None, '010'),
  ('Transition Identifier', None, 'ALL  '),
  ('Turn Direction', 'fallback', ' '),
  ('missing', None, None),
  ('missing', 'fallback', 'fallback'),
])
def test_get(name, default, expected):
  assert read_record().get(name, default) == expected


def test_diff_identical():
  assert read_record().diff(read_record()) == {}


def test_diff_changed_field():
  other = read_record(LINE.replace('010ELN', '020ELN'))
  assert read_record().diff(other) == {'Sequence Number': ('010', '020')}


def test_diff_against_empty_record():
  result = read_record().diff(Record())
  assert result['Airport Identifier'] == ('KSEA', None)