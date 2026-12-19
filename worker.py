import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "engine"))
import json, sys
from config import lightweight_config, ObfuscationConfig, ProtectionLevel
from obfuscator import Obfuscator

def main():
    request = json.load(sys.stdin)
    mode = request.get('mode', 'lightweight')
    if mode == 'lightweight': config = lightweight_config()
    elif mode == 'native': config = ObfuscationConfig(level=ProtectionLevel.MAXIMUM)
    elif mode == 'vm': config = ObfuscationConfig(virtualize=True, vm_hardening='max')
    else: raise ValueError('Invalid mode')
    print(json.dumps({'output': Obfuscator(config).obfuscate(request['source'])}))
if __name__ == '__main__':
    try: main()
    except Exception as exc:
        print(json.dumps({'error': str(exc)[:500]})); sys.exit(1)
