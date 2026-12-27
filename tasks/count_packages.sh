#!/bin/bash
# Count installed Debian/Ubuntu packages

sleep 10
dpkg-query -f '${binary:Package}\n' -W | wc -l
