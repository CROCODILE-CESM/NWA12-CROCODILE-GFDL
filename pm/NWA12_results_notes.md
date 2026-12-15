# **NWA12 Results**

*07/12/2026*

  - Salinity restoring → "weak"

<!-- end list -->

  - In global subtract means, not in regional? (by Keith)

<!-- end list -->

  - Tides: add diurnal, semidiurnal

<!-- end list -->

  - Typical: 8 components

<!-- end list -->

  - ATM: ERA5 → for near-real-time
  - "All observed on top layer"

<!-- end list -->

  - ↳ You can use climatological for BGC, see seaweeds in crocodash

<!-- end list -->

  - **Share path to case**
  - OBC V nudging: Gustavo set it up
  - DT: we could try 600s?
  - DTBT\_RESET\_PERIOD: modest difference, we're more conservative
  - Topography: verify bottom point
  - Sea ice: turn on → check w/ Danish
  - DT\_THERM: also match GFDL's? But if we can ye\[t\] *(cut off)*
  - Double diffusion:
  - Biharmonic viscosity **instead** of Laplacian

<!-- end list -->

  - ↳ They might be both on

<!-- end list -->

  - *(Bracket covering the last two items)* → Check for Gustavo's setup

-----

We can look at global 1/12 run by Gustavo.

Tell Claude to look at differences and find them:

1.  Case w/ updated params for physics and 10-20 yrs
2.  Turn on CICE

Drop a line before next 30 years run.

  - Gulf: should separate at Hatteras
  - SSH: N-S line of mean(SSH)

<!-- end list -->

  - → Sharper: obs, GFDL
  - → Smoother: NCAR

<!-- end list -->

  - ↳ ⇒ Blue/red dipole

Meet w/ Gustavo: best NWA12, global 1/12

## **Diagnostics**

  - Timeseries
  - Velocities: u, v at surface

<!-- end list -->

  - Magnitude w/ vector

<!-- end list -->

  - Movies
  - Vorticity
  - SSH: STD

→ Averaging: days, then month vs days?

## \-----**Sticky note**

*07/12/2026*

  - Cap depth 6500
  - Namelist (Gustavo 1/12? biases) → SSS salinity restoring
  - E-P
  - Timeseries: global, region

<!-- end list -->

  - Overline \[?\] / point in the Gulf of M\[?\]?

<!-- end list -->

  - **Raise monthly \[to?\] daily**
