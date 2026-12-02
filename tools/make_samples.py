"""Write made-up chat exports for trying out Chat Vault.

Usage: python tools/make_samples.py samples
"""
import io, os, struct, sys, zlib, zipfile, datetime as dt

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
MON = ['January','February','March','April','May','June','July','August','September','October','November','December']
E2E = 'Messages and calls are end-to-end encrypted. No one outside of this chat, not even WhatsApp, can read or listen to them.'

def h12(d, secs=True):
    h = d.hour % 12 or 12
    ap = 'AM' if d.hour < 12 else 'PM'
    return f"{h}:{d.minute:02d}:{d.second:02d} {ap}" if secs else f"{h}:{d.minute:02d} {ap.lower()}"

def exporter_zip(path, title, msgs, md_extra=None):
    """msgs: list of (datetime, sender or None, text). Writes chat.txt and chat.md into one zip."""
    txt = [E2E]
    for d, who, text in msgs:
        stamp = f"[{d.month}/{d.day}/{d.year % 100}, {h12(d)}]"
        txt.append(f"{stamp} {who}: {text}" if who else f"{stamp} {text}")
    md = [f"# WhatsApp Chat Export: {title}", "Export date: 3 December 2026 at 1:00 am", ""]
    day = None
    for i, (d, who, text) in enumerate(msgs):
        if d.date() != day:
            if day is not None:
                md += ["---", ""]
            day = d.date()
            md += [f"## {d.day} {MON[d.month-1]} {d.year}", ""]
        body = (md_extra or {}).get(i, text)
        md.append(f"[{h12(d, False)}] **{who}:** {body}" if who else f"[{h12(d, False)}] _{body}_")
        md.append("")
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_STORED) as z:
        z.writestr('chat.txt', '\n'.join(txt) + '\n')
        z.writestr('chat.md', '\n'.join(md))

def png(w=96, h=72):
    raw = b''.join(b'\x00' + bytes(v for x in range(w) for v in (30 + x * 2 % 200, 140 + y, 120 + (x + y) % 120)) for y in range(h))
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')

T = lambda *a: dt.datetime(*a)

# 1) One-to-one chat (fake person), includes reply, edit, delete, media, link, formatting, multi-line
aarav = [
    (T(2026,6,7,0,17,11), 'You', 'did you watch the match bro?'),
    (T(2026,6,7,0,44,30), 'Aarav Mehta', 'noo, missed it'),
    (T(2026,6,7,0,45,2), 'Aarav Mehta', 'was it good?'),
    (T(2026,6,7,0,46,40), 'You', 'it was *insane*, last over finish'),
    (T(2026,7,2,9,5,0), 'Aarav Mehta', 'are you coming tomorrow?'),
    (T(2026,7,2,9,15,12), 'You', 'yes, 10 sharp'),
    (T(2026,7,2,9,16,0), 'You', 'bring the charger\nand the _blue_ notebook\nthanks'),
    (T(2026,7,20,22,1,3), 'Aarav Mehta', 'This message was deleted'),
    (T(2026,7,20,22,2,9), 'Aarav Mehta', 'sorry wrong chat <This message was edited>'),
    (T(2026,8,15,18,42,10), 'Aarav Mehta', 'image omitted'),
    (T(2026,8,15,18,43,0), 'You', '😂😂'),
    (T(2026,8,15,18,44,30), 'You', 'details here https://example.com/trip?day=1&mode=bus'),
    (T(2026,11,8,20,28,13), 'You', 'Happy Diwali to you and your family 🪔🙏🏻'),
    (T(2026,11,8,20,47,2), 'Aarav Mehta', 'happy diwali!!'),
]
# In the .md, message 5 ("yes, 10 sharp") is written as a reply quoting message 4
exporter_zip(os.path.join(OUT, 'Aarav Mehta.zip'), 'Aarav Mehta', aarav,
             md_extra={5: '\n> **Aarav Mehta:** are you coming tomorrow?\n\nyes, 10 sharp'})

# 2) Group chat with system lines and a reply written in the .txt
grp = [
    (T(2026,9,1,10,0,0), None, 'Priya Nair created group "Weekend Trek Squad"'),
    (T(2026,9,1,10,0,5), None, 'Priya Nair added You'),
    (T(2026,9,1,10,2,0), 'Priya Nair', "let's meet at 6 at the gate"),
    (T(2026,9,1,10,3,0), 'Kabir Shah', 'sounds good'),
    (T(2026,9,1,10,4,0), 'You', "> Priya Nair: let's meet at 6 at the gate\ncan we do 6:30?"),
    (T(2026,9,1,10,5,0), '~ Rohan', 'I can bring snacks'),
    (T(2026,9,2,7,30,0), 'Priya Nair', 'video omitted'),
    (T(2026,9,2,7,31,0), 'Kabir Shah', 'audio omitted'),
    (T(2026,9,2,7,32,0), 'Priya Nair changed the group description to: weekend plans only', ''),
    (T(2026,9,3,21,0,0), 'You', 'reached home, thanks all'),
]
grp = [(d, w, t) if t != '' else (d, None, w) for d, w, t in grp]
exporter_zip(os.path.join(OUT, 'Weekend Trek Squad.zip'), 'Weekend Trek Squad', grp)

# 3) Self chat with fake notes
selfc = [
    (T(2026,10,1,8,0,0), 'You', 'test note: wifi password is not-a-real-password-123'),
    (T(2026,10,1,8,1,0), 'You', 'grocery: milk, eggs, bread'),
    (T(2026,11,30,23,59,0), 'You', 'remember to back up phone'),
]
exporter_zip(os.path.join(OUT, 'Notes (You).zip'), 'Notes (You)', selfc)

# 4) The same 1:1 chat as exported natively from the other phone, with the photo (deflate)
native = '\n'.join([
    '07/06/2026, 00:17 - Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them.',
    '07/06/2026, 00:17 - Sam: did you watch the match bro?',
    '07/06/2026, 00:44 - Aarav Mehta: noo, missed it',
    '15/08/2026, 18:42 - Aarav Mehta: IMG-20260815-WA0003.jpg (file attached)',
    '15/08/2026, 18:43 - Sam: 😂😂',
    '21/11/2026, 10:05 - Sam: see you sunday',
])
with zipfile.ZipFile(os.path.join(OUT, 'WhatsApp Chat with Sam.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('WhatsApp Chat with Sam.txt', native + '\n')
    z.writestr('IMG-20260815-WA0003.jpg', png())

# 5) Nested: one big zip holding two chat zips (re-import should add nothing)
buf = io.BytesIO()
with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
    for n in ['Aarav Mehta.zip', 'Weekend Trek Squad.zip']:
        z.write(os.path.join(OUT, n), n)
open(os.path.join(OUT, 'All chats.zip'), 'wb').write(buf.getvalue())
print('\n'.join(sorted(os.listdir(OUT))))
