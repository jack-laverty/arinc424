"""Optional typed views over airport, heliport, runway and radio records."""
from collections import defaultdict
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import Iterable, Iterator

from ._objects import Entry, Located, _degrees, _integer, _variation, grouped_entries


def iter_entries(lines: Iterable[str]) -> Iterator[Entry]:
    """Group airport and heliport records with their continuations."""
    return grouped_entries(lines, {'PA', 'HA', 'PG', 'PV', 'HV'})


def _key(entry: Entry) -> tuple[str, str, str, str]:
    s = entry.primary.raw
    return s[1:4], s[4], s[6:10].strip(), s[10:12]


@dataclass(frozen=True)
class RunwayEnd(Located):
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
class Airport(Located):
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
        _, family, ident, region = _key(entry)
        prefix = 'Airport' if family == 'P' else 'Heliport'
        position = 'Airport Reference Pt. ' if family == 'P' else ''
        magvar = _variation(f['Magnetic Variation'])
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
                runways[_key(entry)].append(RunwayEnd.from_entry(entry))
            elif subtype == 'V':
                radios[_key(entry)].append(Communication.from_entry(entry))
        self.sites = tuple(Airport.from_entry(e, runways[_key(e)], radios[_key(e)]) for e in sites)
        keys = {_key(e) for e in sites}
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
