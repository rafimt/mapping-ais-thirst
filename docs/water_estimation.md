# Water Use Estimation Note

## What is shown

For 25 of 104 data centres in the corridor, the map shows an estimated daily water use in m³/day.
The other 79 have no published power figure; water cannot be estimated for them.

## Method

```
water (litres/day) = published_MW × 1,000 kW/MW × 1.4 L/kWh × 24 h/day
```

The figure **1.4 L/kWh** is the global average Water Usage Effectiveness (WUE) published by Equinix in their
2023 Corporate Sustainability Report (p. 42).

Source: Equinix (2023). *2023 Corporate Sustainability Report*.
URL: https://www.equinix.com/resources/infopapers/corporate-sustainability-report

## Limitations

- WUE varies by site, cooling type, climate, and load factor. None of these are public for the sites in this corridor.
- The Equinix global average is used as a cited, audited baseline. It is not specific to London-area colocation facilities.
- Figures are labelled "estimate" on the map and in the detail panel.
- Sites with no published MW are shown as "No public power figure — cannot estimate."

## What is not estimated

- Utilisation rate (IT load as a fraction of installed capacity)
- PUE (Power Usage Effectiveness)
- Cooling type (air-cooled vs. evaporative vs. adiabatic)

These are not public for any of the sites in the corridor. Applying assumed values would produce
figures that look precise but are not traceable. The contract requirement for "estimates clearly marked"
is met by using a single published WUE and stating its source and limits here.
