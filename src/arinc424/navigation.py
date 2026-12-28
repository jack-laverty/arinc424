"""Typed enroute and terminal waypoints, VHF navaid components and NDBs."""
from collections import defaultdict
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import Generic, Iterable, Iterator, TypeVar

from ._objects import Entry, Located, _degrees, _integer, _variation, grouped_entries


@dataclass(frozen=True, kw_only=True)
class NavigationPoint(Located):
    identifier: str
    icao_code: str
    context: str
    name: str
    latitude: float | None
    longitude: float | None
    magnetic_variation_deg: float | None
    source: Entry = field(repr=False)

    @property
    def section(self) -> str:
        return self.source.section

    @property
    def fir_identifiers(self) -> tuple[str, ...]:
        identifiers = (p.fields.get('FIR Identifier', '').strip() for p in self.source.continuations)
        return tuple(dict.fromkeys(value for value in identifiers if value))


@dataclass(frozen=True, kw_only=True)
class Waypoint(NavigationPoint):
    waypoint_type: str
    usage: str

    @classmethod
    def from_entry(cls, entry: Entry) -> 'Waypoint':
        f = entry.primary.fields
        return cls(
            identifier=f['Waypoint Identifier'].strip(),
            icao_code=f['ICAO Code (2)'].strip() or f['ICAO Code'].strip(),
            context=f.get('Region Code', f.get('Heliport Identifier', '')).strip(),
            name=f.get('Waypoint Name / Desc', f.get('Waypoint Name/Description', '')).strip(),
            latitude=_degrees(f['Waypoint Latitude'], True),
            longitude=_degrees(f['Waypoint Longitude'], False),
            magnetic_variation_deg=_variation(f.get('Dynamic Mag. Variation', f.get('Dynamic Magnetic Variation', ''))),
            waypoint_type=f['Waypoint Type'].rstrip(), usage=f['Waypoint Usage'].rstrip(), source=entry)


@dataclass(frozen=True, kw_only=True)
class Navaid(NavigationPoint):
    kind: str
    facility_class: str
    frequency_mhz: Decimal | None
    elevation_ft: int | None
    station_declination_deg: float | None

    @property
    def frequency_khz(self) -> Decimal | None:
        return self.frequency_mhz * 1000 if self.frequency_mhz is not None else None

    @classmethod
    def components(cls, entry: Entry) -> Iterator['Navaid']:
        """A VOR and its paired DME or TACAN share one source but have separate positions."""
        f = entry.primary.fields
        ndb = entry.section in ('DB', 'PN')
        code = f['NDB Class' if ndb else 'Class']
        raw = f['NDB Frequency' if ndb else 'Frequency'].strip()
        # NDB tenths of kHz, or hundredths of MHz for VHF pairing frequencies.
        mhz = Decimal(raw) / (10000 if ndb else 100) if raw.isdigit() else None
        # Retain even a facility with missing coordinates if its class identifies it.
        for prefix in (('NDB',) if ndb else ('VOR', 'DME')):
            lat = f[prefix + ' Latitude']
            lon = f[prefix + ' Longitude']
            if not ndb and not lat.strip() and not lon.strip():
                if prefix == 'VOR' and not code.startswith('V'):
                    continue
                if prefix == 'DME' and not code[1:2].strip():
                    continue
            ident = f['DME Ident' if prefix == 'DME' else prefix + ' Identifier'].strip()
            if not ident and prefix == 'DME' and code in ('VD', 'VT'):
                ident = f['VOR Identifier'].strip()
            kind = 'TACAN' if prefix == 'DME' and code[1:2] == 'T' else prefix
            yield cls(
                identifier=ident, kind=kind, facility_class=code,
                icao_code=f['ICAO Code (2)'].strip() or f['ICAO Code'].strip(),
                context=f['Airport ICAO Identifier'].strip(),
                name=f['NDB Name' if ndb else 'VOR Name'].strip(),
                latitude=_degrees(lat, True), longitude=_degrees(lon, False),
                frequency_mhz=mhz, elevation_ft=_integer(f['DME Elevation']) if prefix == 'DME' else None,
                magnetic_variation_deg=_variation(f.get('Magnetic Variation', '')),
                station_declination_deg=_variation(f.get('Station Declination', '')), source=entry)


def iter_entries(lines: Iterable[str]) -> Iterator[Entry]:
    """Yield one primary with all its continuation lines, including unknown applications."""
    return grouped_entries(lines, {'EA', 'PC', 'HC', 'D ', 'DB', 'PN'})


def iter_points(lines: Iterable[str]) -> Iterator[Waypoint | Navaid]:
    for entry in iter_entries(lines):
        if entry.section in ('EA', 'PC', 'HC'):
            yield Waypoint.from_entry(entry)
        else:
            yield from Navaid.components(entry)


T = TypeVar('T', bound=NavigationPoint)


class PointIndex(Generic[T]):
    def __init__(self, points: Iterable[T]):
        self.records = tuple(points)
        self._by_id = defaultdict(list)
        for point in self.records:
            self._by_id[point.identifier].append(point)

    def __iter__(self) -> Iterator[T]:
        return iter(self.records)

    def lookup(self, identifier: str, *, section=None, icao_code=None, context=None, kind=None) -> tuple[T, ...]:
        return tuple(p for p in self._by_id.get(identifier.strip().upper(), ())
                     if (section is None or p.section == section)
                     and (icao_code is None or p.icao_code == icao_code)
                     and (context is None or p.context == context)
                     and (kind is None or (isinstance(p, Navaid) and p.kind == kind)))

    def __getitem__(self, identifier: str) -> T:
        matches = self.lookup(identifier)
        if not matches:
            raise KeyError(identifier)
        if len(matches) != 1:
            raise ValueError(f'Ambiguous identifier {identifier!r}, use lookup()')
        return matches[0]


@dataclass(frozen=True)
class NavigationCatalog:
    waypoints: PointIndex[Waypoint]
    navaids: PointIndex[Navaid]


def load_navigation(path: str | Path, *, encoding: str = 'latin-1') -> NavigationCatalog:
    """Build separate waypoint and navaid indexes in one pass."""
    fixes, aids = [], []
    with open(path, encoding=encoding) as stream:
        for point in iter_points(stream):
            if isinstance(point, Waypoint):
                fixes.append(point)
            else:
                aids.append(point)
    return NavigationCatalog(PointIndex(fixes), PointIndex(aids))
