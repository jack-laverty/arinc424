"""Source records and coordinate helpers shared by the optional object APIs."""
from dataclasses import dataclass, field
from math import radians
from typing import Iterable, Iterator, NamedTuple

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
    def section(self) -> str:
        return self.primary.record.ident


def grouped_entries(lines: Iterable[str], sections: set[str]) -> Iterator[Entry]:
    """Group contiguous selected records with source line numbers."""
    primary = None
    parts = []
    for number, line in enumerate(lines, 1):
        raw = line.rstrip('\r\n')
        section = raw[4:6]
        if section in ('P ', 'H '):
            section = raw[4] + raw[12:13]
        selected = raw.startswith(('S', 'T')) and section in sections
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


def _variation(value: str) -> float | None:
    raw = value.strip()
    if raw and raw[0] in 'EW' and raw[1:].isdigit():
        return int(raw[1:]) / (10 if raw[0] == 'E' else -10)
    return None


class LatLon(NamedTuple):
    latitude: float
    longitude: float


class Located:
    latitude: float | None
    longitude: float | None

    def coordinates_degrees(self) -> LatLon:
        if self.latitude is None or self.longitude is None:
            raise ValueError('Incomplete position')
        return LatLon(self.latitude, self.longitude)

    def coordinates_radians(self) -> LatLon:
        lat, lon = self.coordinates_degrees()
        return LatLon(radians(lat), radians(lon))
