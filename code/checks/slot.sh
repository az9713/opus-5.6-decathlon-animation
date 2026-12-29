#!/bin/bash
# slot.sh COMMAND ... : runs the command when one of two render slots is free (memory for two renders only)
D=/tmp/decathlon_work/nine
while :; do for k in 1 2; do exec 9>"$D/.slot$k"; if flock -n 9; then "$@"; exit $?; fi; exec 9>&-; done; sleep 1; done
