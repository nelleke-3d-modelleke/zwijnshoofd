#!/bin/bash
# alle vaste beelden naar renders/: camera, zon (richting,hoogte), belichting, formaat
cd "$(dirname "$0")"; printf '%s\n' "geheel 215,50 -.05 1400x1050" "gevel 215,50 -.05 1400x1050" "foto 215,50 -.05 1400x1050" "poort 215,50 -.05 1400x1050" "paneel 215,50 -.05 1400x1000" "doorrit 215,50 1.3 1400x1000" "gedicht 250,45 0 1400x1050" "toren 150,55 .1 1400x1050" "lijst 215,50 -.05 1400x1050" "lucht 215,50 -.1 1400x1100" "lucht_dak 215,50 -.1 1400x1100" "binnenplaats 215,58 .25 1400x1050" "theater 150,55 .15 1400x1050" |
xargs -P 2 -L 1 sh -c './render.sh --camera $0 --zon $1 --licht=$2 --formaat $3 --samples ${SAMPLES:-72} >/dev/null 2>&1 && echo $0'
