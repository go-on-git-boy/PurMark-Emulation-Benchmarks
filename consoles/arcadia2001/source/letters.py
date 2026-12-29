code=lambda c:{' ':0,'.':0x34,',':0x35,':':0x3C}.get(c) if c in ' .,:' else (0x10+int(c) if c.isdigit() else 0x1A+ord(c)-65)
