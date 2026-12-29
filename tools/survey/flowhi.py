#!/usr/bin/env python3
"""flowhi.py <HiROM rom> <bank:addr> [m16] [x8] ...: flow816.py for Breath of Fire II (whole banks of 64 KB)."""
import sys,re,os
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"flow816.py")).read().replace("o=(bank&0x7F)*0x8000+pc-0x8000","o=((bank&0x3F)<<16)|pc")
exec(compile(s,"flowhi","exec"),{"__name__":"__main__","__file__":os.path.abspath(__file__),"sys":sys})
