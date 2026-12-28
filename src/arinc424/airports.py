"""Optional typed views over airport, heliport, runway and radio records."""
from collections import defaultdict
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import Iterable, Iterator

from .record import Record, records


@dataclass(frozen=True)
class SourceLine:
    number: int
    raw: str
    record: Record | None = field(repr=False)

    @property
    def fields(self) -> dict[str, str]:
        """Original labels and padding. Use record.fields for repeated labels."""
        return self.record.raw_values() if self.record else {}


@dataclass(frozen=True)
class Entry:
    primary: SourceLine
    continuations: tuple[SourceLine, ...]

    @property
    def key(self) -> tuple[str, str, str, str]:
        s = self.primary.raw
        return s[1:4], s[4], s[6:10].strip(), s[10:12]


def iter_entries(lines: Iterable[str]) -> Iterator[Entry]:
    """Group contiguous PA, HA, PG, PV and HV records with source line numbers."""
    primary = None
    parts = []
    for number, line in enumerate(lines, 1):
        raw = line.rstrip('\r\n')
        section = raw[4:5] + raw[12:13]
        selected = (raw.startswith(('S', 'T')) and raw[5:6] == ' '
                    and section in ('PA', 'HA', 'PG', 'PV', 'HV'))
        if selected:
            definition = records[section]
            index = definition.cont_idx
            if len(raw) != 132 or not raw[-9:].isdigit():
                raise ValueError(f'Invalid {section} at line {number}')
            sequence = raw[index]
        if not selected or sequence in '01':
            if primary:
                if primary.record.hasCont() and not parts:
                    raise ValueError(f'Missing continuation after line {primary.number}')
                yield Entry(primary, tuple(parts))
                primary, parts = None, []
            if not selected:
                continue
            record = Record()
            if not record.read(raw):
                raise ValueError(f'Invalid {section} primary at line {number}')
            primary = SourceLine(number, raw, record)
            continue
        if (not primary or not primary.record.hasCont() or primary.raw[:index] != raw[:index]
                or sequence not in '23456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
                or int(sequence, 36) != len(parts) + 2):
            raise ValueError(f'Unexpected {section} continuation at line {number}')
        # Unsupported application types still belong to the primary.
        record = Record()
        if definition.application_type(raw) not in definition.continuations or not record.read(raw):
            record = None
        parts.append(SourceLine(number, raw, record))
    if primary:
        if primary.record.hasCont() and not parts:
            raise ValueError(f'Missing continuation after line {primary.number}')
        yield Entry(primary, tuple(parts))


def _degrees(value: str, latitude: bool) -> float | None:
    value = value.strip()
    if not value:
        return None
    if (value[0] not in ('NS' if latitude else 'EW') or not value[1:].isdigit()
            or len(value) != (9 if latitude else 10)):
        raise ValueError(f'Invalid coordinate {value!r}')
    minutes = int(value[-6:-4])
    seconds = int(value[-4:]) / 100
    degrees = int(value[1:-6]) + minutes / 60 + seconds / 3600
    if minutes >= 60 or seconds >= 60 or degrees > (90 if latitude else 180):
        raise ValueError(f'Coordinate out of range {value!r}')
    return -degrees if value[0] in 'SW' else degrees


def _integer(value: str) -> int | None:
    return int(value) if value.strip().lstrip('+-').isdigit() else None


@dataclass(frozen=True)
class RunwayEnd:
    identifier: str
    latitude: float | None
    longitude: float | None
    length_ft: int | None
    width_ft: int | None
    threshold_elevation_ft: int | None
    source: Entry = field(repr=False)

    @classmethod
    def from_entry(cls, entry: Entry) -> 'RunwayEnd':
        f = entry.primary.fields
        return cls(f['Runway Identifier'].strip(), _degrees(f['Runway Latitude'], True),
                   _degrees(f['Runway Longitude'], False), _integer(f['Runway Length']),
                   _integer(f['Runway Width']), _integer(f['Landing Threshold Elevation']), entry)


@dataclass(frozen=True)
class Communication:
    service: str
    call_sign: str
    units: str
    frequency_mhz: Decimal | None
    service_indicator: str
    source: Entry = field(repr=False)

    @classmethod
    def from_entry(cls, entry: Entry) -> 'Communication':
        f = entry.primary.fields
        raw = f['Communications Freq'].strip()
        units = f['Frequency Units']
        mhz = Decimal(raw) / 1000 if raw.isdigit() and units in ('V', 'U') else None
        return cls(f['Communications Type'].strip(), f['Call Sign'].strip(), units, mhz,
                   f['Service Indicator'].strip(), entry)


@dataclass(frozen=True)
class Airport:
    identifier: str
    icao_code: str
    section: str
    name: str
    iata: str
    pad_identifier: str
    latitude: float | None
    longitude: float | None
    elevation_ft: int | None
    magnetic_variation_deg: float | None
    runways: tuple[RunwayEnd, ...]
    communications: tuple[Communication, ...]
    source: Entry = field(repr=False)

    @classmethod
    def from_entry(cls, entry: Entry, runways=(), communications=()) -> 'Airport':
        f = entry.primary.fields
        _, family, ident, region = entry.key
        prefix = 'Airport' if family == 'P' else 'Heliport'
        position = 'Airport Reference Pt. ' if family == 'P' else ''
        variation = f['Magnetic Variation'].strip()
        magvar = None
        if variation and variation[0] in 'EW' and variation[1:].isdigit():
            magvar = int(variation[1:]) / (10 if variation[0] == 'E' else -10)
        return cls(ident, region, f['Section Code'], f[prefix + ' Name'].strip(),
                   f['ATA/IATA Designator'].strip(), f.get('PAD Identifier', '').strip(),
                   _degrees(f[position + 'Latitude'], True), _degrees(f[position + 'Longitude'], False),
                   _integer(f[prefix + ' Elevation']), magvar, tuple(runways), tuple(communications), entry)


class AirportCatalog:
    """Index sites without overwriting repeated identifiers or merging heliports."""
    def __init__(self, entries: Iterable[Entry]):
        sites = []
        runways = defaultdict(list)
        radios = defaultdict(list)
        for entry in entries:
            subtype = entry.primary.raw[12]
            if subtype == 'A':
                sites.append(entry)
            elif subtype == 'G':
                runways[entry.key].append(RunwayEnd.from_entry(entry))
            elif subtype == 'V':
                radios[entry.key].append(Communication.from_entry(entry))
        self.sites = tuple(Airport.from_entry(e, runways[e.key], radios[e.key]) for e in sites)
        keys = {e.key for e in sites}
        self.unattached = tuple(child.source for group in (runways, radios)
                                for key, children in group.items() if key not in keys for child in children)
        self._index = defaultdict(list)
        for site in self.sites:
            self._index[site.identifier].append(site)

    def lookup(self, identifier: str, *, icao_code=None, section=None, pad=None) -> tuple[Airport, ...]:
        return tuple(a for a in self._index.get(identifier.strip().upper(), ())
                     if (icao_code is None or a.icao_code == icao_code)
                     and (section is None or a.section == section)
                     and (pad is None or a.pad_identifier == pad))

    def __getitem__(self, identifier: str) -> Airport:
        matches = self.lookup(identifier)
        if not matches:
            raise KeyError(identifier)
        if len(matches) > 1:
            raise ValueError(f'Ambiguous identifier {identifier!r}, use lookup()')
        return matches[0]


def load_airports(path: str | Path, *, encoding: str = 'latin-1') -> AirportCatalog:
    """Read one file without retaining unrelated sections."""
    with open(path, encoding=encoding) as stream:
        return AirportCatalog(iter_entries(stream))
