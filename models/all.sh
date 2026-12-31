#!/bin/bash
# Light every part of the building. About half an hour on two cores.
cd "$(dirname "$0")"
for u in ${@:-landing car roof ground thingsL thingsR 5 6 1 2 3 4 7 8 9 10}; do echo "== $u"; WEB=1 SPP=${SPP:-64} ${PY:-python3} bake.py $u 2>&1 | grep -vE "Warn|use_nodes|CUEW|^Info|^$"; done; echo ALLDONE
