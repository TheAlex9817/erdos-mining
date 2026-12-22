#!/bin/sh
# Ensambla LOG.txt a partir de los artefactos de la ejecucion.
{
  echo "# Log: Erdos #475, p=19, t=13,14,15 (modo orbitas)"
  echo "# Ensamblado: $(date)"
  echo "# Directorio: erdos/475_p19"
  echo "# Compilador: $(g++ --version | head -1)"
  echo
  echo "## Compilacion"
  echo '$ g++ -O2 -o valid_order2 valid_order2.cpp'
  echo
  echo "## t=13 (ya decidido; reverificado contra el certificado de survey/, solo lectura)"
  echo '$ python3 verify_order_cert2.py 19 13 ../survey/cert19_orbits.txt 1'
  python3 verify_order_cert2.py 19 13 ../survey/cert19_orbits.txt 1
  echo
  echo "## t=14"
  cat run_t14.log
  tail -2 cert19_t14.txt
  echo
  echo "## t=15"
  cat run_t15.log
  tail -2 cert19_t15.txt
  echo
  echo "## Verificacion independiente de los certificados (modo orbitas)"
  echo '$ python3 verify_order_cert2.py 19 14 cert19_t14.txt 1'
  python3 verify_order_cert2.py 19 14 cert19_t14.txt 1
  echo '$ python3 verify_order_cert2.py 19 15 cert19_t15.txt 1'
  python3 verify_order_cert2.py 19 15 cert19_t15.txt 1
  echo
  echo "## Recuento de orbitas por Burnside"
  echo '$ python3 burnside.py'
  python3 burnside.py
  echo
  echo "## Test adversarial: certificados corruptos deben ser RECHAZADOS"
  for f in bad_sum.txt bad_missing.txt bad_dup.txt; do
    echo "== $f"
    python3 verify_order_cert2.py 19 14 $f 1 > out_$f.log 2>&1
    echo "exit=$?"
    tail -1 out_$f.log
  done
} > LOG.txt 2>&1
echo "LOG.txt escrito: $(wc -l < LOG.txt) lineas"
