#!/usr/bin/env python3
"""Run the failover command; see --help."""
import sys
from loadgen import main

if __name__ == "__main__":
    sys.argv.insert(1, "failover")
    main()
