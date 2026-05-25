#!/bin/bash
# wait-for-it.sh: wait for a service to become available

set -e

hostport=$1
timeout=${2:-15}
IFS=: read host port <<< "$hostport"

for i in $(seq $timeout); do
    if nc -z "$host" "$port" 2>/dev/null; then
        exit 0
    fi
    sleep 1
done

echo "Timeout waiting for $hostport"
exit 1