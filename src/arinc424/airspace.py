"""Optional special-use airspace objects for restrictive airspace (UR)."""
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Iterator

from ._objects import Entry, Located, SourceLine, _degrees, grouped_entries


@dataclass(frozen=True, slots=True)
class AltitudeLimit:
    code: str
    reference: str
    feet: int | None = None
    flight_level: int | None = None

    @classmethod
    def parse(cls, raw):
        code = raw.strip()
        if re.fullmatch(r'FL[0-9]{3}M?', code):
            return cls(code, 'FL', flight_level=int(code[2:5]))
        if re.fullmatch(r'[0-9]{5}[MA]', code):
            return cls(code, 'MSL' if code[-1] == 'M' else 'AGL', feet=int(code[:5]))
        reference = {'GND':'surface', 'SFC':'surface', 'UNL':'unlimited', 'UNLTD':'unlimited',
                     'NOTAM':'NOTAM', 'BCTA':'BCTA', 'MSL':'MSL'}.get(code, 'unknown')
        return cls(code, reference)


@dataclass(frozen=True, slots=True)
class Position(Located):
    latitude: float
    longitude: float

    @classmethod
    def parse(cls, lat: str, lon: str):
        latitude, longitude = _degrees(lat, True), _degrees(lon, False)
        if latitude is None or longitude is None:
            raise ValueError('Incomplete boundary position')
        return cls(latitude, longitude)


@dataclass(frozen=True, slots=True)
class Boundary:
    via: str
    start: Position | None
    origin: Position | None
    radius_metres: float | None = None

    @property
    def ends_ring(self):
        return self.via.endswith('E')

    @property
    def kind(self):
        return {'G':'great circle', 'H':'rhumb line', 'R':'clockwise arc',
                'L':'counterclockwise arc', 'C':'circle'}.get(self.via[:1], 'unknown')

    @classmethod
    def from_line(cls, source: SourceLine):
        line = source.fields
        via = line['Boundary Via'].strip()
        if not via:
            raise ValueError(f'Missing boundary code at line {source.number}')
        start = None if via.startswith('C') else Position.parse(line['Latitude'], line['Longitude'])
        origin = radius = None
        if via[0] in 'CLR':
            origin = Position.parse(line['Arc Origin Latitude'], line['Arc Origin Longitude'])
            if line['Arc Distance'].strip():
                radius = int(line['Arc Distance']) * 185.2
        return cls(via, start, origin, radius)


@dataclass(frozen=True, slots=True)
class AirspaceLeg:
    source: Entry = field(repr=False)

    @property
    def primary(self) -> SourceLine:
        return self.source.primary

    @property
    def sequence(self):
        return self.primary.raw[20:24]

    @property
    def icao(self):
        return self.primary.raw[6:8]

    @property
    def designator(self):
        return self.primary.raw[8:19].strip()

    @property
    def name(self):
        return self.primary.raw[93:123].strip()

    @property
    def lower_limit(self):
        # v0.4.0 omits column 82. Retain its fields unchanged alongside the full code.
        return AltitudeLimit.parse(self.primary.raw[81:87])

    @property
    def upper_limit(self):
        return AltitudeLimit.parse(self.primary.raw[87:93])

    @property
    def boundary(self):
        return Boundary.from_line(self.primary)


@dataclass(frozen=True, slots=True)
class SpecialUseAirspace:
    designator: str
    icao: str
    multiple_code: str
    legs: tuple[AirspaceLeg, ...] = field(repr=False)

    @property
    def name(self):
        return self.legs[0].name

    @property
    def time_code(self) -> str:
        return self.legs[0].primary.raw[26].strip()

    @property
    def notam(self) -> str:
        return self.legs[0].primary.raw[27].strip()

    @property
    def source_records(self) -> tuple[Entry, ...]:
        return tuple(leg.source for leg in self.legs)

    @property
    def lower_limit(self) -> AltitudeLimit:
        return self.legs[0].lower_limit

    @property
    def upper_limit(self) -> AltitudeLimit:
        return self.legs[0].upper_limit

    @property
    def boundaries(self) -> tuple[Boundary, ...]:
        return tuple(leg.boundary for leg in self.legs)


def iter_entries(lines: Iterable[str]) -> Iterator[Entry]:
    yield from grouped_entries(lines, {'UR'})


class AirspaceCatalog:
    def __init__(self, lines: Iterable[str]):
        groups = {}
        for entry in iter_entries(lines):
            leg = AirspaceLeg(entry)
            raw = leg.primary.raw
            key = (raw[:4], leg.icao, leg.designator, raw[19].strip())
            groups.setdefault(key, []).append(leg)
        self.areas = tuple(
            SpecialUseAirspace(designator, icao, multiple,
                               tuple(sorted(legs, key=lambda leg: leg.sequence)))
            for (_, icao, designator, multiple), legs in groups.items()
        )

    def __iter__(self) -> Iterator[SpecialUseAirspace]:
        return iter(self.areas)

    def lookup(self, designator: str, *, icao_code: str | None = None,
               multiple_code: str | None = None) -> tuple[SpecialUseAirspace, ...]:
        return tuple(area for area in self if area.designator == designator
                     and (icao_code is None or area.icao == icao_code)
                     and (multiple_code is None or area.multiple_code == multiple_code))

    def __getitem__(self, designator: str) -> SpecialUseAirspace:
        matches = self.lookup(designator)
        if len(matches) != 1:
            raise KeyError(f'{designator}: expected one area, found {len(matches)}')
        return matches[0]


def load_airspaces(path: str | Path, encoding: str = 'latin-1') -> AirspaceCatalog:
    with open(path, encoding=encoding) as stream:
        return AirspaceCatalog(stream)
