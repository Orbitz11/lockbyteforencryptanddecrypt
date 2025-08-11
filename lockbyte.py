
import argparse
import base64
import binascii
import hashlib
import sys
from termcolor import colored


try:
    from colorama import Fore, Style, init as colorama_init
    colorama_init(autoreset=True)
except Exception:
    class _NoColor:
        def __getattr__(self, name): return ""
    Fore = Style = _NoColor()


LOGO = r"""
 /$$                           /$$             /$$$$$$$              /$$              
| $$                          | $$            | $$__  $$            | $$              
| $$        /$$$$$$   /$$$$$$$| $$   /$$      | $$  \ $$ /$$   /$$ /$$$$$$    /$$$$$$ 
| $$       /$$__  $$ /$$_____/| $$  /$$/      | $$$$$$$ | $$  | $$|_  $$_/   /$$__  $$
| $$      | $$  \ $$| $$      | $$$$$$/       | $$__  $$| $$  | $$  | $$    | $$$$$$$$
| $$      | $$  | $$| $$      | $$_  $$       | $$  \ $$| $$  | $$  | $$ /$$| $$_____/
| $$$$$$$$|  $$$$$$/|  $$$$$$$| $$ \  $$      | $$$$$$$/|  $$$$$$$  |  $$$$/|  $$$$$$$
|________/ \______/  \_______/|__/  \__/      |_______/  \____  $$   \___/   \_______/
                                                         /$$  | $$                    
                                                        |  $$$$$$/                    
                                                         \______/     
                                                         
                                                
"""



MORSE_CODE = {
    'A': '.-',    'B': '-...',  'C': '-.-.', 'D': '-..',  'E': '.',
    'F': '..-.',  'G': '--.',   'H': '....', 'I': '..',   'J': '.---',
    'K': '-.-',   'L': '.-..',  'M': '--',   'N': '-.',   'O': '---',
    'P': '.--.',  'Q': '--.-',  'R': '.-.',  'S': '...',  'T': '-',
    'U': '..-',   'V': '...-',  'W': '.--',  'X': '-..-', 'Y': '-.--',
    'Z': '--..',
    '0': '-----', '1': '.----', '2': '..---','3': '...--','4': '....-',
    '5': '.....', '6': '-....', '7': '--...','8': '---..','9': '----.',
    '.': '.-.-.-', ',': '--..--', '?': '..--..', "'": '.----.',
    '!': '-.-.--', '/': '-..-.',  '(': '-.--.',  ')': '-.--.-',
    '&': '.-...',  ':': '---...', ';': '-.-.-.', '=': '-...-',
    '+': '.-.-.',  '-': '-....-', '_': '..--.-', '"': '.-..-.',
    '$': '...-..-','@': '.--.-.', ' ': '/'  # space as '/'
}
MORSE_DECODE = {v: k for k, v in MORSE_CODE.items()}


def b64_encode(s: str) -> str:
    return base64.b64encode(s.encode()).decode()

def b64_decode(s: str) -> str:
    return base64.b64decode(s.encode()).decode()

def hex_encode(s: str) -> str:
    return s.encode().hex()

def hex_decode(s: str) -> str:
    return bytes.fromhex(s).decode()

def rot13_encode(s: str) -> str:
    return s.translate(str.maketrans(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
        "NOPQRSTUVWXYZABCDEFGHIJKLMnopqrstuvwxyzabcdefghijklm"))


rot13_decode = rot13_encode

def md5_hash(s: str) -> str:
    return hashlib.md5(s.encode()).hexdigest()

def sha1_hash(s: str) -> str:
    return hashlib.sha1(s.encode()).hexdigest()

def sha256_hash(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()

def sha512_hash(s: str) -> str:
    return hashlib.sha512(s.encode()).hexdigest()

def caesar_encode(s: str, shift: int = 3) -> str:
    res = []
    for ch in s:
        if 'a' <= ch <= 'z':
            res.append(chr((ord(ch) - ord('a') + shift) % 26 + ord('a')))
        elif 'A' <= ch <= 'Z':
            res.append(chr((ord(ch) - ord('A') + shift) % 26 + ord('A')))
        else:
            res.append(ch)
    return ''.join(res)

def caesar_decode(s: str, shift: int = 3) -> str:
    return caesar_encode(s, -shift)

def morse_encode(s: str) -> str:
    parts = []
    for ch in s.upper():
        parts.append(MORSE_CODE.get(ch, ''))  
    return ' '.join(parts)

def morse_decode(s: str) -> str:
    out = []
    for symbol in s.split(' '):
        if symbol == '':
            continue
        ch = MORSE_DECODE.get(symbol)
        if ch is None:
           
            if symbol == '/':
                out.append(' ')
            else:
                out.append('?')
        else:
            out.append(ch)
    return ''.join(out)


TYPES = {
    
         1 : ("Base64",   {"enc": b64_encode,     "dec": b64_decode,     "hash_only": False}),
         2 : ("Hex",      {"enc": hex_encode,    "dec": hex_decode,     "hash_only": False}),
         3 : ("ROT13",    {"enc": rot13_encode,  "dec": rot13_decode,   "hash_only": False}),
         4 : ("MD5",      {"enc": md5_hash,      "dec": None,           "hash_only": True}),
         5 : ("SHA1",     {"enc": sha1_hash,     "dec": None,           "hash_only": True}),
         6 : ("SHA256",   {"enc": sha256_hash,   "dec": None,           "hash_only": True}),
         7 : ("SHA512",   {"enc": sha512_hash,   "dec": None,           "hash_only": True}),
         8 : ("Caesar(+3)",{"enc": lambda s: caesar_encode(s, 3), "dec": lambda s: caesar_decode(s, 3), "hash_only": False}),
         9 : ("Morse",    {"enc": morse_encode,  "dec": morse_decode,   "hash_only": False})
}

def print_types():
    print(Fore.CYAN + "Available types:")
    for num, (name, info) in TYPES.items():
        tag = "(hash-only)" if info["hash_only"] else ""
        print(f"  {Fore.GREEN}{num}{Fore.RESET}: {Fore.YELLOW}{name} {Fore.RESET}{tag}")


parser = argparse.ArgumentParser(prog="lockbyte", add_help=False)
parser.add_argument("-m", type=int, required=False, help="mode: 0 = encrypt, 1 = decrypt")
parser.add_argument("-t", type=int, required=False, help="type number (see -h list)")
parser.add_argument("-w", type=str, required=False, help="word/text to operate on (use quotes for spaces)")
parser.add_argument("-h", action="store_true", help="show types list and usage")
args = parser.parse_args()

if args.h or (args.m is None and args.t is None and args.w is None):
    print(Fore.MAGENTA + LOGO + Fore.RESET)
    print(colored("Info  : v1.0 [Coded By : Marawan Ashraf]", "yellow"))
    print(colored("Tik   : @orbitz_115", "green"))
    print(colored("Insta : @orbitz_11", "cyan"))
    print(colored("Tele  : Orbitz", "red" ))
    print(' ')
    print(Fore.CYAN + "Usage examples:")
    print("  Encrypt: python lockbyte.py -m 0 -t 1 -w \"hello\"")
    print("  Decrypt: python lockbyte.py -m 1 -t 1 -w \"aGVsbG8=\"")
    print()
    print_types()
    sys.exit(0)


if args.m is None or args.t is None or args.w is None:
    print(Fore.RED + "[!] Invalid usage. Use -h to see help.")
    sys.exit(1)

mode = args.m
typ = args.t
word = args.w

if typ not in TYPES:
    print(Fore.RED + f"[!] Invalid type number: {typ}")
    print_types()
    sys.exit(1)

name, info = TYPES[typ]
print(Fore.MAGENTA + LOGO + Fore.RESET)
print(colored("Info  : v1.0 [Coded By : Marawan Ashraf]", "yellow"))
print(colored("Tik   : @orbitz_115", "green"))
print(colored("Insta : @orbitz_11", "cyan"))
print(colored("Tele  : Orbitz", "red" ))
print(' ')
print(f"{Fore.CYAN}Selected type:{Fore.RESET} {Fore.YELLOW}{name}{Fore.RESET}")
if mode == 0:
   
    try:
        result = info["enc"](word)
    except Exception as e:
        print(Fore.RED + "[!] Error during encryption/encoding:")
        print(str(e))
        sys.exit(1)
    print(f"{Fore.GREEN}Result (encoded/encrypted):{Fore.RESET} {result}")
    if info["hash_only"]:
        print(Fore.YELLOW + "(Note: this is a one-way hash — cannot be decrypted by this tool.)")
elif mode == 1:
    
    
    if info["hash_only"]:
        print(Fore.RED + "[!] This type is hash-only and cannot be decrypted by the tool.")
        sys.exit(1)
    if info["dec"] is None:
        print(Fore.RED + "[!] No decoder available for this type.")
        sys.exit(1)
    try:
        result = info["dec"](word)
    except (binascii.Error, ValueError, UnicodeDecodeError) as e:
        print(Fore.RED + "[!] Failed to decode/decrypt — input may be invalid for this type.")
        print(str(e))
        sys.exit(1)
    except Exception as e:
        print(Fore.RED + "[!] Error during decode/decrypt:")
        print(str(e))
        sys.exit(1)
    print(f"{Fore.GREEN}Result (decoded/decrypted):{Fore.RESET} {result}")
else:
    print(Fore.RED + "[!] Invalid mode. Use -m 0 for encrypt, -m 1 for decrypt.")
    sys.exit(1)



