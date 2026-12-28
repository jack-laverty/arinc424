"""Optional special-use airspace objects for controlled and restrictive airspace (UC, UR)."""
import re
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import Iterable, Iterator

from .airports import Communication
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
class Airspace:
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


@dataclass(frozen=True, slots=True)
class SpecialUseAirspace(Airspace):
    pass


@dataclass(frozen=True, slots=True)
class ControlledAirspace(Airspace):
    @property
    def airspace_type(self) -> str:
        # The original 0.4.0 field overlaps the center. Keep the Record intact.
        return self.legs[0].primary.raw[8]

    @property
    def centre(self) -> str:
        return self.legs[0].primary.raw[9:14].strip()

    @property
    def classification(self) -> str:
        return self.legs[0].primary.raw[16].strip()

    @property
    def labelled_mhz(self) -> tuple[Decimal, ...]:
        values = re.findall(r'(?<![0-9.])(1[123][0-9]\.[0-9]{1,3})(?![0-9.])', self.name)
        return tuple(dict.fromkeys(Decimal(v) for v in values))

    def frequency_boundaries(self, communications: Iterable[Communication] = ()):
        """Only supply communications already associated with this area."""
        links = {}
        for radio in communications:
            if radio.frequency_mhz is not None:
                links.setdefault(radio.frequency_mhz, []).append(radio)
        for value in self.labelled_mhz:
            links.setdefault(value, [])
        return tuple(FrequencyBoundary(value, self, tuple(radios))
                     for value, radios in links.items())


@dataclass(frozen=True, slots=True)
class FrequencyBoundary:
    frequency_mhz: Decimal
    area: ControlledAirspace
    links: tuple[Communication, ...] = ()

    @property
    def evidence(self) -> str:
        return 'linked' if self.links else 'name'

    @property
    def boundaries(self) -> tuple[Boundary, ...]:
        return self.area.boundaries

    @property
    def lower_limit(self) -> AltitudeLimit:
        return self.area.lower_limit

    @property
    def upper_limit(self) -> AltitudeLimit:
        return self.area.upper_limit


def iter_entries(lines: Iterable[str]) -> Iterator[Entry]:
    yield from grouped_entries(lines, {'UR', 'UC'})


class AirspaceCatalog:
    def __init__(self, lines: Iterable[str]):
        groups = {}
        controlled = {}
        for entry in iter_entries(lines):
            leg = AirspaceLeg(entry)
            raw = leg.primary.raw
            if entry.section == 'UC':
                controlled.setdefault(raw[:20], []).append(leg)
                continue
            key = (raw[:4], leg.icao, leg.designator, raw[19].strip())
            groups.setdefault(key, []).append(leg)
        self.areas = tuple(
            SpecialUseAirspace(designator, icao, multiple,
                               tuple(sorted(legs, key=lambda leg: leg.sequence)))
            for (_, icao, designator, multiple), legs in groups.items()
        )

        self.controlled = tuple(
            ControlledAirspace(key[8:19].strip(), key[6:8], key[19].strip(),
                               tuple(sorted(legs, key=lambda leg: leg.sequence)))
            for key, legs in controlled.items()
        )

    def lookup_controlled(self, *, centre=None, icao_code=None, airspace_type=None,
                          classification=None, multiple_code=None) -> tuple[ControlledAirspace, ...]:
        return tuple(a for a in self.controlled
                     if (centre is None or a.centre == centre)
                     and (icao_code is None or a.icao == icao_code)
                     and (airspace_type is None or a.airspace_type == airspace_type)
                     and (classification is None or a.classification == classification)
                     and (multiple_code is None or a.multiple_code == multiple_code))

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
