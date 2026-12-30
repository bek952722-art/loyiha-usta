import io
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from PIL import Image, ImageDraw

TOKEN = "BU_YERGA_TOKEN"
bot = telebot.TeleBot(TOKEN)
data = {}  # har bir foydalanuvchining hisobi

SAVOL = {"kv": ["Bo'yi", "Eni"], "kub": ["Bo'yi", "Eni", "Balandligi"]}


def tugma(*juftlar):
    k = InlineKeyboardMarkup()
    k.row(*[InlineKeyboardButton(t, callback_data=d) for t, d in juftlar])
    return k


def son(matn):
    try:
        x = float((matn or "").replace(" ", "").replace(",", "."))
    except ValueError:
        return None
    return x if 0 < x < 1e9 else None


@bot.message_handler(commands=["start"])
def start(m):
    data.pop(m.chat.id, None)
    bot.send_message(m.chat.id, "Botga xush kelibsiz! Tanlang:",
                     reply_markup=tugma(("Kvadrat", "kv"), ("Kub", "kub")))


@bot.callback_query_handler(func=lambda c: True)
def bosildi(c):
    bot.answer_callback_query(c.id)
    cid = c.message.chat.id
    if c.data in SAVOL:
        data[cid] = {"tur": c.data, "s": [], "kut": "olcham"}
        bot.send_message(cid, SAVOL[c.data][0] + " necha metr?")
        return
    d = data.get(cid)
    if not d or "natija" not in d:
        bot.send_message(cid, "Avval hisoblang: /start")
    elif c.data == "summa":
        d["kut"] = "narx"
        bot.send_message(cid, "Bir birlik narxi necha so'm?")
    else:
        bot.send_photo(cid, chizma(d["s"]))


@bot.message_handler(func=lambda m: True)
def javob(m):
    cid = m.chat.id
    d = data.get(cid)
    if not d or not d.get("kut"):
        return start(m)
    x = son(m.text)
    if x is None:
        bot.send_message(cid, "Faqat musbat son yozing, masalan 4.5")
        return
    keyin = tugma(("Summa", "summa"), ("Chizma", "chizma"))
    if d["kut"] == "narx":
        d["kut"] = None
        jami = f"{d['natija'] * x:,.0f}".replace(",", " ")
        bot.send_message(cid, f"Jami: {jami} so'm", reply_markup=keyin)
        return
    d["s"].append(x)
    savol = SAVOL[d["tur"]]
    if len(d["s"]) < len(savol):
        bot.send_message(cid, savol[len(d["s"])] + " necha metr?")
        return
    natija = 1
    for v in d["s"]:
        natija *= v
    d["natija"], d["kut"] = natija, None
    birlik = "kvadrat metr" if d["tur"] == "kv" else "kub metr"
    bot.send_message(cid, f"Natija: {round(natija, 2)} {birlik}", reply_markup=keyin)


def chizma(s):
    rasm = Image.new("RGB", (600, 500), "white")
    q = ImageDraw.Draw(rasm)
    k = 320 / max(s[0], s[1])
    w, h = max(s[1] * k, 20), max(s[0] * k, 20)  # eni tepada, bo'yi yonda
    x, y = 60, 120
    q.rectangle([x, y, x + w, y + h], outline="black", width=3)
    q.text((x, y - 20), f"Eni: {s[1]} m", fill="black")
    q.text((x + w + 70, y + h / 2), f"Bo'yi: {s[0]} m", fill="black")
    if len(s) == 3:
        o = 50  # hajm ko'rinishi uchun siljish
        q.rectangle([x + o, y - o, x + w + o, y + h - o], outline="black", width=2)
        for a, b in [(x, y), (x + w, y), (x, y + h), (x + w, y + h)]:
            q.line([a, b, a + o, b - o], fill="black", width=2)
        q.text((x, y + h + 15), f"Balandligi: {s[2]} m", fill="black")
    buf = io.BytesIO()
    rasm.save(buf, "PNG")
    buf.seek(0)
    return buf


bot.infinity_polling()
