#!/bin/bash
# Monitor AUT network connectivity every 10 seconds
# internet.aut.ac.ir => !
# daavar.ce.aut.ac.ir down => #
# both up => !
# both down => #

while true; do
  IP=$(hostname -I | awk '{print $1}')
  clear
  echo "System IP: $IP"

  echo "Checking internet.aut.ac.ir..."
  timeout 5 curl -s --connect-timeout 3 --max-time 5 https://internet.aut.ac.ir > /dev/null
  INTERNET_OK=$?

  echo "Checking daavar.ce.aut.ac.ir..."
  timeout 5 curl -s --connect-timeout 3 --max-time 5 http://daavar.ce.aut.ac.ir > /dev/null
  DAAVAR_OK=$?

  cols=$(tput cols)
  lines=$(tput lines)

  if [[ $INTERNET_OK -eq 0 ]]; then
    line=$(printf '!%.0s' $(seq 1 $cols))
    for ((i=1; i<=lines; i++)); do echo "$line"; done
  elif [[ $DAAVAR_OK -ne 0 ]]; then
    line=$(printf '#%.0s' $(seq 1 $cols))
    for ((i=1; i<=lines; i++)); do echo "$line"; done
  else
    echo -e "\n✅ ok"
  fi

  sleep 10
done
