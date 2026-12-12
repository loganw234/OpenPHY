#!/bin/sh
# SP1 reconnaissance, inside the container. Everything goes to build/sp1/probe1.txt as well as stdout.
mkdir -p build/sp1
exec > build/sp1/probe1.txt 2>&1
echo "== date"; date
echo "== id"; id
echo "== PATH (this shell, after bash -lc)"; echo "$PATH"
echo "== PID 1 environ (docker-level env, before the login shell's profile)"
tr '\0' '\n' < /proc/1/environ | sort
echo "== this shell env"; env | sort
echo "== HOME"; echo "$HOME"; ls -la "$HOME" | head -60
echo "== each PATH entry and every directory above it"
IFS=:
for d in $PATH; do
  echo "-- entry $d"
  p="$d"
  while :; do
    if [ -e "$p" ] || [ -L "$p" ]; then
      ls -ld "$p"
      if [ -w "$p" ]; then echo "   writable(access) $p"; fi
      rp=$(readlink -f "$p"); [ "$rp" != "$p" ] && echo "   real $rp"
    else
      echo "   absent $p"
    fi
    [ "$p" = "/" ] && break
    p=$(dirname "$p")
  done
done
unset IFS
echo "== ngspice"
command -v ngspice; ls -l "$(command -v ngspice)"; readlink -f "$(command -v ngspice)"
file "$(readlink -f "$(command -v ngspice)")" 2>&1
head -c 600 "$(readlink -f "$(command -v ngspice)")" | tr -c '[:print:]\n' '.' ; echo
echo "== all ngspice on PATH"; which -a ngspice
echo "== ldd ngspice"; ldd "$(readlink -f "$(command -v ngspice)")" 2>&1 | head -40
echo "== ngspice startup file names in the binary"
strings "$(readlink -f "$(command -v ngspice)")" 2>/dev/null | grep -i -E 'spiceinit|spinit|SPICE_|HOME|codemodel|osdi' | head -40
echo "== /foss/tools tree head"; ls -la /foss/tools | head; ls -la /foss/tools/bin | head -20
ls -la /foss/tools/ngspice 2>&1 | head; ls -la /foss/tools/ngspice/share/ngspice/scripts 2>&1 | head
echo "== /etc/profile and profile.d PATH lines"
grep -n PATH /etc/profile /etc/profile.d/* /etc/bash.bashrc /etc/environment "$HOME/.bashrc" "$HOME/.profile" "$HOME/.bash_profile" 2>&1 | head -60
echo "== other tools"
for t in magic klayout netgen iverilog vvp verilator yosys yosys-config FasterCap python3 bash sh; do
  w=$(command -v $t); echo "$t -> $w -> $(readlink -f "$w")"; file "$(readlink -f "$w")" 2>&1 | cut -c1-200
done
echo "== /foss/designs"; ls -ld /foss/designs /foss /foss/pdks /tmp
echo "== mounts"; cat /proc/mounts | head -30
echo "== umask"; umask
echo "== can the user create the first PATH entry"; d=$(echo "$PATH" | cut -d: -f1); echo "first=$d"; ls -ld "$(dirname "$d")"
echo "== python3 sys.path"; python3 -I -B -c 'import sys; print(sys.executable); print(sys.path)'
echo "== env/inside.py check under this PATH"
python3 -I -B -X pycache_prefix=/tmp/pc1 env/inside.py check
echo "== end"; date
