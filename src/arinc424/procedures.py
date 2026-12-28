"""Source-preserving airport and heliport terminal procedures."""
from collections import defaultdict
from dataclasses import dataclass, field
from itertools import groupby
from pathlib import Path
from typing import Iterable, Iterator

from ._objects import Entry, SourceLine, grouped_entries, _integer


KINDS = {'PD': 'SID', 'PE': 'STAR', 'PF': 'APPROACH',
         'HD': 'SID', 'HE': 'STAR', 'HF': 'APPROACH'}


@dataclass(frozen=True, slots=True)
class FixReference:
    identifier: str
    icao_code: str
    section: str


@dataclass(frozen=True, slots=True)
class ProcedureAltitude:
    """Keep flight levels distinct from feet and preserve special codes."""
    code: str

    @property
    def feet(self) -> int | None:
        return _integer(self.code)

    @property
    def flight_level(self) -> int | None:
        return _integer(self.code[2:]) if self.code.startswith('FL') else None


@dataclass(frozen=True, slots=True)
class ProcedureContinuation:
    source: SourceLine = field(repr=False)

    @property
    def application(self) -> str:
        return self.source.raw[39]

    @property
    def sequence(self) -> str:
        return self.source.raw[38]

    @property
    def fields(self) -> dict[str, str]:
        return self.source.fields


def _tenths(value: str) -> float | None:
    return int(value) / 10 if value.isdigit() else None


@dataclass(frozen=True, slots=True)
class ProcedureLeg:
    sequence: int
    path_termination: str
    fix: FixReference | None
    recommended_navaid: FixReference | None
    turn_direction: str
    waypoint_description: str
    course: str
    distance_or_time: str
    altitude_description: str
    altitude: ProcedureAltitude | None
    altitude_2: ProcedureAltitude | None
    transition_altitude: ProcedureAltitude | None
    speed_limit_knots: int | None
    speed_limit_description: str
    rnp_code: str
    arc_radius_code: str
    vertical_angle_code: str
    theta_code: str
    rho_code: str
    center_fix_or_taa: str
    gnss_fms_indication: str
    source: Entry = field(repr=False)

    @classmethod
    def from_entry(cls, entry: Entry) -> 'ProcedureLeg':
        if entry.section not in KINDS:
            raise ValueError(f'Expected a procedure at line {entry.primary.number}')
        f = entry.primary.fields
        seq = f['Sequence Number'].strip()
        if not seq.isdigit():
            raise ValueError(f'Invalid procedure sequence at line {entry.primary.number}')

        def reference(name, region, section):
            ident = f[name].strip()
            return FixReference(ident, f[region].strip(), f[section].strip()) if ident else None

        def altitude(name):
            code = f[name].strip()
            return ProcedureAltitude(code) if code else None

        return cls(
            sequence=int(seq), path_termination=f['Path and Termination'].strip(),
            fix=reference('Fix Identifier', 'ICAO Code (2)', 'Section Code (2)'),
            recommended_navaid=reference('Recommended Navaid', 'ICAO Code (3)',
                                         'Recommended Navaid (2)'),
            turn_direction=f['Turn Direction'].strip(),
            waypoint_description=f['Waypoint Description Code'],
            course=f['Magnetic Course'].strip(),
            distance_or_time=f['Route / Holding Distance or Time'].strip(),
            altitude_description=f['Altitude Description'].strip(),
            altitude=altitude('Altitude'), altitude_2=altitude('Altitude (2)'),
            transition_altitude=altitude('Transition Altitude'),
            speed_limit_knots=_integer(f['Speed Limit']),
            speed_limit_description=f['Speed Limit Description'].strip(),
            rnp_code=f['RNP'].strip(), arc_radius_code=f['Arc Radius'].strip(),
            vertical_angle_code=f['Vertical Angle'].strip(), theta_code=f['Theta'].strip(),
            rho_code=f['Rho'].strip(),
            center_fix_or_taa=f['Center Fix or TAA Procedure Turn Indicator'].strip(),
            gnss_fms_indication=f['GNSS/FMS Indication'].strip(), source=entry)

    @property
    def magnetic_course_deg(self) -> float | None:
        return _tenths(self.course)

    @property
    def true_course_deg(self) -> int | None:
        return _integer(self.course[:-1]) if self.course.endswith('T') else None

    @property
    def distance_nm(self) -> float | None:
        return _tenths(self.distance_or_time)

    @property
    def time_minutes(self) -> float | None:
        return _tenths(self.distance_or_time[1:]) if self.distance_or_time.startswith('T') else None

    @property
    def continuations(self) -> tuple[ProcedureContinuation, ...]:
        return tuple(ProcedureContinuation(part) for part in self.source.continuations)


@dataclass(frozen=True, slots=True)
class ProcedureRoute:
    route_type: str
    transition_identifier: str
    variant: str
    qualifiers: tuple[str, str]
    legs: tuple[ProcedureLeg, ...]


@dataclass(frozen=True, slots=True)
class Procedure:
    identifier: str
    airport_identifier: str
    icao_code: str
    section: str
    customer_code: str
    record_type: str
    routes: tuple[ProcedureRoute, ...]

    @property
    def kind(self) -> str:
        return KINDS[self.section]

    @property
    def is_heliport(self) -> bool:
        return self.section.startswith('H')

    @property
    def source_records(self) -> tuple[Entry, ...]:
        entries = (leg.source for route in self.routes for leg in route.legs)
        return tuple(sorted(entries, key=lambda entry: entry.primary.number))

    @classmethod
    def from_entries(cls, entries: Iterable[Entry]) -> 'Procedure':
        routes = defaultdict(list)
        key = None
        for entry in entries:
            raw = entry.primary.raw
            if key is None:
                key = raw[:19]
            if key != raw[:19]:
                raise ValueError(f'Mixed procedures at line {entry.primary.number}')
            # Column 26 can distinguish variants even though 0.4.0 has no label for it.
            route = (raw[19].strip(), raw[20:25].strip(), raw[25].strip(),
                     (raw[118].strip(), raw[119].strip()))
            routes[route].append(ProcedureLeg.from_entry(entry))
        if key is None:
            raise ValueError('Empty procedure')
        return cls(key[13:19].strip(), key[6:10].strip(), key[10:12].strip(),
                   key[4] + key[12], key[1:4].strip(), key[0],
                   tuple(ProcedureRoute(*route, tuple(sorted(legs, key=lambda leg: leg.sequence)))
                         for route, legs in routes.items()))


def iter_entries(lines: Iterable[str], *, icao_codes: Iterable[str] | None = None,
                 airport: str | None = None) -> Iterator[Entry]:
    """Stream leg entries. Blank placeholders preserve original line numbers."""
    if icao_codes is not None or airport is not None:
        if isinstance(icao_codes, str):
            icao_codes = (icao_codes,)
        codes = None if icao_codes is None else {v.strip().upper() for v in icao_codes}
        site = None if airport is None else airport.strip().upper()
        lines = (line if (codes is None or line[10:12].strip() in codes)
                 and (site is None or line[6:10].strip() == site) else '' for line in lines)
    yield from grouped_entries(lines, set(KINDS))


def iter_procedures(lines: Iterable[str], *, icao_codes: Iterable[str] | None = None,
                    airport: str | None = None) -> Iterator[Procedure]:
    """Stream one contiguous procedure block at a time from an ordered file."""
    entries = iter_entries(lines, icao_codes=icao_codes, airport=airport)
    for _, block in groupby(entries, key=lambda e: e.primary.raw[:19]):
        yield Procedure.from_entries(block)


class ProcedureCatalog:
    """Retain repeated identifiers and combine nonconsecutive blocks by full key."""
    def __init__(self, entries: Iterable[Entry]):
        groups = defaultdict(list)
        for entry in entries:
            groups[entry.primary.raw[:19]].append(entry)
        self.procedures = tuple(Procedure.from_entries(group) for group in groups.values())
        self._by_id = defaultdict(list)
        for item in self.procedures:
            self._by_id[item.identifier].append(item)

    def __iter__(self) -> Iterator[Procedure]:
        return iter(self.procedures)

    def __len__(self) -> int:
        return len(self.procedures)

    def lookup(self, identifier: str | None = None, *, airport=None, icao_code=None,
               kind=None, section=None, customer_code=None) -> tuple[Procedure, ...]:
        pool = self if identifier is None else self._by_id.get(identifier.strip().upper(), ())
        return tuple(p for p in pool
                     if (airport is None or p.airport_identifier == airport.strip().upper())
                     and (icao_code is None or p.icao_code == icao_code.strip().upper())
                     and (kind is None or p.kind == kind.strip().upper())
                     and (section is None or p.section == section.strip().upper())
                     and (customer_code is None or p.customer_code == customer_code.strip().upper()))

    def __getitem__(self, identifier: str) -> Procedure:
        matches = self.lookup(identifier)
        if not matches:
            raise KeyError(identifier)
        if len(matches) != 1:
            raise ValueError(f'Ambiguous identifier {identifier!r}, use lookup()')
        return matches[0]


def load_procedures(path: str | Path, *, icao_codes: Iterable[str] | None = None,
                    airport: str | None = None, encoding: str = 'latin-1') -> ProcedureCatalog:
    with open(path, encoding=encoding) as lines:
        return ProcedureCatalog(iter_entries(lines, icao_codes=icao_codes, airport=airport))
