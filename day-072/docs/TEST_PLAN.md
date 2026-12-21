# Day 072 regression and smoke checks

From day-072, run:
python -m unittest discover -s tests -v

The 27 automated unit tests cover AMR route distances, travel/dwell time, energy, feasibility, payload/speed/battery warnings, zero-speed and invalid-coordinate rejection, scenario sweeps, and negative mass rejection.

The sequence auditor tests include empty logs, premature unclamping, premature cycle start, valid prerequisites, timestamp disorder and excessive gaps, malformed boolean values, empty mappings, duplicate signal IDs, duplicate addresses and missing provenance.

With app.py running, execute python scripts/smoke.py. The script checks the served webpage, health JSON, demo route, mission POST and trace POST.

This suite ran locally with 27/27 passing unit tests and 5/5 HTTP checks. These results do not validate physical AMR navigation or industrial safety.
