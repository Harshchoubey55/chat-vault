# Chat Vault

An offline reader for exported WhatsApp chats. Drop in all the zips at once and each one shows up as its own
chat, with search, stars, jump to date and an encrypted copy you can carry between devices. The whole app is a
single HTML file with no dependencies, no build step and no server.

## Why I built it
One day WhatsApp on my phone opened on the setup screen, with nothing to explain it. Restoring was the only way
forward, and the newest backup turned out to be months old: daily backups had been failing quietly while the
phone was nearly out of storage. The desktop client still had the full history for a short while, so I exported
about 150 chats from it before it synced down to the older copy.

That left me with a pile of zips full of conversations I could not comfortably read. The viewers I found handled
one chat at a time, usually by uploading it somewhere, and some of mine contain things like passwords. So it
had to load everything together and keep all of it on my own machine.

## Use
1. Download `index.html` and open it in a current browser.
2. Drop your chat zips on the page (or a folder of them).
3. Create a vault with a passphrase. Download the vault file to open the same chats on another device.
4. Under Settings, list the names that are yours so your messages line up on the right. "You" is already set.

If backups matter to you: free up space, run one by hand and check that the date actually changes.

## What it reads
* Zips holding a `chat.txt` and/or `chat.md`, including zips nested inside another zip
* Native "Export chat" text files, in 12 or 24 hour and day-first or month-first formats
* Photos, video, audio and documents when the export includes them
* Another person's export of the same chat, which can be merged in with duplicates skipped

Quoted replies are linked back to the original by matching sender and text. If an exporter leaves the quoted
text out, there is nothing to match against.

## Privacy and security
* A Content Security Policy (`default-src 'none'`) stops the page from making network requests. You can check
  this by reading the first few lines of the file, or just use it with Wi-Fi off.
* The vault is AES-256-GCM with a key derived by PBKDF2-SHA256 (600,000 iterations, random salt). Each media
  file is encrypted separately and only decrypted when shown.
* "Remember on this device" stores only the encrypted vault, in IndexedDB.
* Auto-lock after idle time, and the screen blurs when you switch away.

Limits worth knowing: a forgotten passphrase cannot be recovered. Hidden chats are a second passphrase prompt
in the interface, not a separate encryption layer. The zips you started with are still plain text, so delete
them once the vault is saved, and change any password that was sitting in them.

## Trying it without real chats
```
python tools/make_samples.py samples
```
writes a few made-up exports into `samples/`.

## Notes
Tested in a Chromium-based browser with generated chats. It needs `DecompressionStream` and WebCrypto.
This project is not affiliated with or endorsed by WhatsApp.
