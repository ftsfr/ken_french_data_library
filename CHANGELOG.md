# Changelog

## December 2026

- **File names.** The pull no longer depends on capitals in the names of French's files. He now writes `Daily` where the
  pull expected `daily`, which works on a Mac and fails on Linux. The data are the same.
- **Missing codes.** Ken French codes missing data as -99.99 or -999, in percent. The pull
  used to divide these by 100 like any return, so in the files that end in September 2026 `SMALL LoBM` had a return of -99.99% on 1933-08-04.
  This is the only such cell in those files (the file of early 2025 showed 0.00% for that day). One dollar invested in `SMALL LoBM` in July 1926 became 0.0013 dollars by September
  2026 instead of 13.08 (the monthly file gives 13.15), and its annualized mean was 11.8% instead of 12.8%. The
  codes are now masked and the day is left out.
