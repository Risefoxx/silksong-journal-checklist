import base64
import json
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

CSHARP_HEADER = bytes([
    0, 1, 0, 0, 0, 255, 255, 255, 255, 1, 0, 0, 0, 0, 0, 0, 0, 6, 1, 0, 0, 0
])
AES_KEY = b"UKu52ePUBwetZ9wNX88o54dnfKRu0T1l"

def remove_header(data):
    body = data[len(CSHARP_HEADER):-1]

    length_count = 0
    for i in range(5):
        length_count += 1
        if (body[i] & 0x80) == 0:
            break

    return body[length_count:]

def decode_silksong_save(path):
    with open(path, "rb") as f:
        data = f.read()

    b64_bytes = remove_header(data)
    encrypted = base64.b64decode(b64_bytes)

    cipher = AES.new(AES_KEY, AES.MODE_ECB)
    decrypted = unpad(cipher.decrypt(encrypted), AES.block_size)

    return json.loads(decrypted.decode("utf-8"))

def load_journal_map(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    info = {}
    for category in data["categories"]:
        for item in category["items"]:
            flag = item.get("flag")
            if flag:
                info[flag] = {
                    "label": item["label"],
                    "required": item.get("required"),
                    "link": item.get("link"),
                    "map": item.get("map"),
                }
    return info

# decode save
save = decode_silksong_save("user1.dat")
with open("decoded.json", "w", encoding="utf-8") as f:
    json.dump(save, f, indent=2)

# load journal info (display name + required kills)
journal_info = load_journal_map("./utils/journal.json")

unmapped = []
for entry in save["playerData"]["EnemyJournalKillData"]["list"]:
    match = journal_info.get(entry["Name"])
    if match:
        entry["Name"] = match["label"]
        entry["Record"]["Required"] = match["required"]
        entry["Link"] = match["link"]
        entry["Map"] = match["map"]
    else:
        unmapped.append(entry["Name"])

if unmapped:
    print("No match for:", unmapped)

journal = save["playerData"]["EnemyJournalKillData"]

with open("decoded_journal.json", "w", encoding="utf-8") as f:
    json.dump(journal, f, indent=2)