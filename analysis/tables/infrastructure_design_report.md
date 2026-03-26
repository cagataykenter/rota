# Infrastructure Design Report — Boğaziçi University

**Campus:** 740 nodes, 1,892 edges, 4 sub-campuses

**Elevation:** 4–135m (SRTM 30m DEM)

**Date:** March 2026

---


## 1. Transport Engineering Design Criteria


### Bicycle

*Reference: AASHTO Guide for Bicycle Facilities (2012)*

| Parameter | Value |
|-----------|-------|
| Max sustained grade pct | 5.0 |
| Max short grade pct | 8.0 |
| Short grade max length m | 100 |
| Min lane width m | 1.5 |
| Min twoway width m | 2.4 |
| Min separation from ped m | 0.5 |
| Design speed kmh | 20 |
| Min curve radius m | 5 |
| Min sight distance m | 25 |
| Surface | asphalt or smooth concrete |
| Stairs allowed | False |


### Scooter

*Reference: NACTO Shared Micromobility Guidelines (2019)*

| Parameter | Value |
|-----------|-------|
| Max sustained grade pct | 10.0 |
| Max short grade pct | 15.0 |
| Short grade max length m | 50 |
| Min lane width m | 1.2 |
| Design speed kmh | 25 |
| Min curve radius m | 3 |
| Dock spacing m | 300 |
| Max dock walking distance m | 200 |
| Surface | asphalt, concrete, or paving stone |
| Stairs allowed | False |
| Charging required | True |


### Pedestrian

*Reference: TSE (Turkish Standards) + ADA Guidelines*

| Parameter | Value |
|-----------|-------|
| Min sidewalk width m | 1.8 |
| Min lighting lux | 10 |
| Recommended lighting lux | 50 |
| Max ramp grade pct | 8.33 |
| Stair riser height cm | 15-18 |
| Stair tread depth cm | 28-30 |
| Handrail required steps | 3 |
| Surface | non-slip, even surface |


### Shuttle

*Reference: AASHTO Green Book + TCRP Report 19*

| Parameter | Value |
|-----------|-------|
| Min road width m | 3.5 |
| Min turning radius m | 12 |
| Stop spacing m | 300-500 |
| Shelter required | True |
| Ada accessible | True |
| Max grade pct | 8.0 |
| Design speed kmh | 30 |


### Parking

*Reference: ITE Parking Generation (5th Ed.)*

| Parameter | Value |
|-----------|-------|
| Stall width m | 2.5 |
| Stall length m | 5.0 |
| Aisle width m | 6.0 |
| Max walking distance m | 400 |
| Ada spaces pct | 5 |


## 2. Network Suitability Analysis

| Mode | Suitable Edges | Total | % Edges | Suitable Length (m) | % Length |
|------|---------------|-------|---------|-------------------|---------|
| Bicycle | 1081 | 1892 | 57.1% | 66684 | 52.8% |
| Scooter | 1419 | 1892 | 75.0% | 95630 | 75.7% |
| Shuttle | 798 | 1892 | 42.2% | 62308 | 49.3% |
| Car | 1314 | 1892 | 69.5% | 94807 | 75.1% |

### Bicycle Rejection Reasons

| Reason | Count |
|--------|-------|
| stairs | 72 |
| grade 8.9% > 8% | 12 |
| grade 8.7% > 8% | 12 |
| grade 8.2% > 8% | 12 |
| grade 10.3% > 8% | 12 |

### Scooter Rejection Reasons

| Reason | Count |
|--------|-------|
| stairs | 72 |
| grade 16.9% > 15% | 11 |
| grade 15.3% > 15% | 10 |
| grade 15.2% > 15% | 8 |
| grade 19.5% > 15% | 8 |

## 3. Infrastructure Optimization (p-Median)


### Bicycle
- Current coverage: 0.7%
- Optimized coverage: 0.8%
- Improvement: +12.3%


### Scooter
- Current coverage: 0.7%
- Optimized coverage: 0.8%
- Improvement: +12.9%


### Parking
- Current coverage: 0.6%
- Optimized coverage: 0.7%
- Improvement: +18.0%


### Shuttle
- Current coverage: 100.0%
- Optimized coverage: 100.0%
- Improvement: +0.0%


## 4. Design Recommendations

### Bicycle Infrastructure
- **Network coverage:** Only 57% of campus edges are suitable for cycling
- **Primary constraint:** Steep grades (>5% sustained, >8% short) and 84 stairway segments
- **Recommendation:** Concentrate bike lanes on flat corridors (South Campus waterfront, North Campus plateau)
- **NOT recommended:** Hillside connectors between South and North campuses
- **Design standard:** AASHTO Class II bike lane, 1.5m min width, max 5% sustained grade

### E-Scooter Infrastructure
- **Network coverage:** 75% of campus edges are suitable (electric motors handle grades)
- **Dock placement:** 300m spacing per NACTO guidelines
- **Recommendation:** Scooter docks at every major building cluster + hillside connectors
- **Priority zones:** South Gate, Engineering, Cafeteria, North Gate (high-traffic connectors)
- **Design standard:** Level docking area 2x3m, charging station, 200m max walking distance

### Shuttle System
- **Road network:** 42% of edges are road-type suitable for shuttle
- **Current:** 2 routes (South-North Ring, Hisar Connector)
- **Recommendation:** Maintain current routing; add sheltered waiting areas at stops
- **Design standard:** 12m turning radius, ADA-accessible stops, 15-min frequency

### Pedestrian Improvements
- **Lighting priority:** Edges with safety_lighting < 0.3 on corridors used by Anxious Walker archetype
- **Stairway upgrades:** Handrails on all 84 stairway segments per TSE standards
- **Recommendation:** Install lighting sensors on 5 lowest-lit corridors between academic buildings

### Parking
- **Current:** 4 lots (320 total capacity)
- **Recommendation:** Maintain current capacity; prioritize entrance-adjacent lots for high-N users
- **Design standard:** 2.5m x 5.0m stalls, 6.0m aisles, 5% ADA spaces