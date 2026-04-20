#!/usr/bin/env python
"""
School Form Request Website - Quick Start
This script starts the Django development server and opens it in the browser
"""

import os
import sys
import django
from django.core.management import execute_from_command_line

if __name__ == '__main__':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'SchoolForms.settings')
    
    # Setup host and port
    addrport = '0.0.0.0:8000'
    if len(sys.argv) > 1:
        addrport = sys.argv[1]
    
    try:
        execute_from_command_line([sys.argv[0], 'runserver', addrport])
    except KeyboardInterrupt:
        print('\n\nServer stopped.')
        sys.exit(0)
