# ARINC-424

[![build](https://github.com/jack-laverty/arinc424/actions/workflows/build.yml/badge.svg)](https://github.com/jack-laverty/arinc424/actions/workflows/build.yml)
[![benchmark](https://img.shields.io/badge/benchmark-slow-blue)](https://jack-laverty.github.io/arinc424/dev/bench/)


A python library for parsing and decoding ARINC-424, the international standard file format for aircraft navigation data.

## Requirements
* Python >= 3.10

## Installation

Install the latest release with:
```bash
pip install arinc424
```

or clone the repository and install the package [from local source](https://packaging.python.org/en/latest/tutorials/installing-packages/#installing-from-a-local-src-tree)
for an editable local version of the library.
```bash
cd /arinc424
python3 -m pip install -e .
```

## Getting Started

### Parsing a Record

```Python
# parse_example.py

import arinc424

arinc424.parse("SUSAP KSEAK1ASEA     110000119Y N47265700W122182910E019900429250SEA K11800018000CU00Y NAS    SEATTLE-TACOMA INTL           045698808")
```

```console
foo@bar:~$ python3 parse_example.py

+---------------------------------+----------------------------------+--------------------------------+
| Field                           | Value                              | Decoded                      |
+---------------------------------+----------------------------------+--------------------------------+
| Record Type                     | 'S'                              | Standard                       |
| Customer / Area Code            | 'USA'                            | United States of America       |
| Section Code                    | 'PA'                             | Airport Reference Point        |
| Airport ICAO Identifier         | 'KSEA'                           | KSEA                           |
| ICAO Code                       | 'K1'                             | K1                             |
| ATA/IATA Designator             | 'SEA'                            | SEA                            |
| Continuation Record No          | '1'                              | Primary Record (with Cont.)    |
| Speed Limit Altitude            | '10000'                          | 10000 ft                       |
| Longest Runway                  | '119'                            | 11900 ft                       |
| IFR Capability                  | 'Y'                              | Official                       |
| Longest Runway Surface Code     | ' '                              |                                |
| Airport Reference Pt. Latitude  | 'N47265700'                      | N47265700                      |
| Airport Reference Pt. Longitude | 'W122182910'                     | W122182910                     |
| Magnetic Variation              | 'E0199'                          | 199 E                          |
| Airport Elevation               | '00429'                          | 00429                          |
| Speed Limit                     | '250'                            | 250 knots (IAS)                |
| Recommended Navaid              | 'SEA '                           | SEA                            |
| ICAO Code (2)                   | 'K1'                             | K1                             |
| Transition Altitude             | '18000'                          | 18000 ft                       |
| Transition Level                | '18000'                          | 18000 ft                       |
| Public Military Indicator       | 'C'                              | Public / Civil                 |
| Time Zone                       | 'U00'                            | GMT +8:00                      |
| Daylight Indicator              | 'Y'                              | Yes                            |
| Magnetic/True Indicator         | ' '                              |                                |
| Datum Code                      | 'NAS'                            | NAS                            |
| Airport Name                    | 'SEATTLE-TACOMA INTL           ' | SEATTLE-TACOMA INTL            |
| File Record No                  | '04569'                          | 04569                          |
| Cycle Date                      | '8808'                           | 1988, Release 08               |
+---------------------------------+----------------------------------+--------------------------------+
```

### Parsing a File

This function calls arinc424.parse() for every line of a given file.

```Python
path = 'path/to/arinc424_file'
arinc424.read_file(path)
```

## The Record Class

The examples in the [Getting Started](#getting-started) section utilise the ```arinc424.parse()``` function. Under the hood this function is creating a Record object, populating the fields of the record object with data from the provided record, and then calling the ```decode()``` function. This can also be done manually.

### Reading a Record

```Python
import arinc424

record = arinc424.Record()
record.read("SUSAP KSEAK1ASEA     110000119Y N47265700W122182910E019900429250SEA K11800018000CU00Y NAS    SEATTLE-TACOMA INTL           045698808")
record.decode() # returns decocded record in a table as a string. Prints the table to console by default, output=False to stop this.
```

### Writing a Record to a File

In addition to printing to the console, **decode()** will return a string which can be written to a file.

```Python
f = open("output.txt", "w")

# writes the record as plaintext
f.write(record.decode())

# writes the record in JSON format
f.write(record.json())

```

### Helper Functions

```Python

# True if primary record, otherwise False
record.primary()

# True if record is primary record with at least one continuation record to follow, otherwise False
record.hasCont()

#NOTE: both of these functions will return False if the record object has not been initialised with ARINC-424 data

```

## Airport and heliport objects

The optional `arinc424.airports` module groups PA and HA records with their
runway ends (PG) and communications (PV and HV). It leaves the existing
single-line API unchanged.

```python
from arinc424.airports import load_airports

catalog = load_airports("navigation.pc")
airport = catalog["KSEA"]
print(airport.name, airport.latitude, airport.longitude, airport.elevation_ft)
for end in airport.runways:
    print(end.identifier, end.length_ft, end.width_ft)
for radio in airport.communications:
    print(radio.service, radio.frequency_mhz, radio.call_sign)

# Inspect the original Record, fixed-width fields and continuation lines.
print(airport.source.primary.record.ident)
print(airport.source.primary.fields["Airport Name"])
for line in airport.source.continuations:
    print(line.number, line.raw)
```

Coordinates and magnetic variation use degrees, positive north and east.
V and U frequencies are in MHz. Other frequency units remain available
in the original fields. Unsupported continuations have a raw line and
`record=None`. Invalid continuation sequences raise `ValueError`.

Use `catalog.sites` for all primaries or `catalog.lookup("KSEA", section="PA")`
for a tuple of matches. Optional `icao_code` and `pad` filters distinguish
regions and pads. Direct indexing requires a unique match. Children match
by customer/area, airport or heliport family, identifier and ICAO region.
Unmatched children are in `catalog.unattached`.

For streaming access without building the index, pass an iterable of text
lines to `arinc424.airports.iter_entries`. Each entry contains one primary
and its contiguous continuations.

## Waypoint and navaid objects

```python
from arinc424.navigation import load_navigation

nav = load_navigation("navigation.pc")
for fix in nav.waypoints.lookup("TEST", section="PC"):
    print(fix.context, fix.waypoint_type, fix.fir_identifiers)
    print(fix.source.primary.fields["Waypoint Latitude"])

for aid in nav.navaids.lookup("ABC", kind="VOR"):
    print(aid.name, aid.frequency_mhz, aid.coordinates_radians())
```

The waypoint index covers EA, PC and HC. The navaid index covers VHF
navaids and enroute and terminal NDBs (D, DB, PN). Iterating an index yields
all occurrences. Use a subscript for a unique identifier or filter lookup
results by section, ICAO code, context or navaid kind.

Paired facilities yield separate VOR and DME or TACAN objects with their
own coordinates and a shared source entry. DME and TACAN frequencies are
the VHF pairing values. Both MHz and kHz accessors are available.
Airport, runway, waypoint and navaid positions provide
`coordinates_degrees()` and `coordinates_radians()` in latitude, longitude
order. Both raise ValueError for incomplete positions.

For large files, `arinc424.navigation.iter_points(lines)` streams objects
and `arinc424.navigation.iter_entries(lines)` streams the grouped records.

### Special-use airspace

```python
from arinc424.airspace import load_airspaces

catalog = load_airspaces("records.txt")
for area in catalog.lookup("R999"):
    print(area.icao, area.multiple_code, area.name)
    print(area.lower_limit, area.upper_limit)
    for leg in area.legs:
        print(leg.sequence, leg.boundary.kind, leg.boundary.ends_ring)
        print(leg.source.primary.fields)
        for part in leg.source.continuations:
            print(part.number, part.fields)
```

The catalog groups UR records by record type, customer, ICAO code,
designator and multiple code. Use `catalog["R999"]` for a unique match.
Legs follow sequence order. Area limits come from the first leg and
preserve the code, distinguishing feet above ground or mean sea level
from flight levels. Boundaries expose start and arc origin positions
where applicable, with radius in metres. Positions support both degree
and radian coordinates. Unsupported continuations retain their original
`.raw` text with `.record` set to `None`. For streaming access use
`arinc424.airspace.iter_entries(lines)`.

### Controlled airspace and radio frequencies

```python
from arinc424.airspace import load_airspaces

catalog = load_airspaces("records.txt")
for area in catalog.lookup_controlled(classification="C"):
    print(area.centre, area.airspace_type, area.lower_limit, area.upper_limit)
    for channel in area.frequency_boundaries():
        print(channel.frequency_mhz, channel.evidence, channel.boundaries)
```

Use `catalog.controlled` for all UC areas. The first 20 columns identify
each group, including the multiple code. Each leg preserves its primary
record and continuations. Catalog iteration and subscripts still select
UR areas. The streaming `iter_entries` function yields both UC and UR.

By default, frequency boundaries use decimal VHF labels in the area name.
Pass an iterable of previously associated airport Communication objects
to `area.frequency_boundaries(communications)` to include linked channels.
Equal MHz values share one boundary with all matching source links.
A label or service association alone cannot establish actual radio coverage.

## SIDs, STARs and approaches

`arinc424.procedures` groups airport PD, PE and PF records and heliport
HD, HE and HF records. Use a site or ICAO region filter for large files.

```python
from arinc424.procedures import load_procedures

catalog = load_procedures("records.txt", airport="XTST")
for procedure in catalog.lookup(kind="APPROACH"):
    print(procedure.identifier, procedure.section, procedure.icao_code)
    for route in procedure.routes:
        print(route.route_type, route.transition_identifier, route.qualifiers)
        for leg in route.legs:
            print(leg.sequence, leg.path_termination, leg.fix)
            print(leg.magnetic_course_deg, leg.true_course_deg)
            print(leg.distance_nm, leg.time_minutes, leg.speed_limit_knots)
            print(leg.altitude_description, leg.altitude, leg.altitude_2)
            print(leg.source.primary.number, leg.source.primary.fields)
            for part in leg.continuations:
                print(part.application, part.fields, part.source.raw)
```

Use `catalog.lookup("DEMO", airport="XTST", kind="SID")` for repeated
identifiers. Subscripts require a unique match. An unfiltered catalog
retains every selected Record in memory. For large ordered files, stream
one contiguous procedure block at a time.

```python
from arinc424.procedures import iter_procedures

with open("records.txt", encoding="latin-1") as lines:
    for procedure in iter_procedures(lines, icao_codes={"XX", "XY"}):
        print(procedure.kind, procedure.identifier, len(procedure.routes))
```

The catalog combines nonconsecutive blocks with the same first 19 columns.
Route type, transition, the variant in column 26 and both route qualifiers
separate branches. Legs sort by numeric sequence within each branch.
Equal sequence numbers retain input order. `procedure.source_records`
returns original grouped entries in file order. The library does not
select or join routes into a flight path.

Fix references carry identifier, ICAO code and section. A leg without a
fix has `fix=None`. Altitudes expose `.code`, `.feet` and `.flight_level`.
Use the description and both altitude fields together. Codes such as RNP,
arc radius and vertical angle retain their original notation. E, P and W
continuations expose library fields. Unsupported applications keep their
source text and line number with `source.record=None`. For repeated labels
inspect `leg.source.primary.record.fields`.
