import telebot, requests, re
from user_agent import generate_user_agent as us

Tok = ""
bot = telebot.TeleBot(Tok, parse_mode="HTML")


def srch(q):
    h = {"User-Agent": us()}
    p = {"q": q}
    r = requests.get("https://www.imdb.com/find", params=p, headers=h)
    return None if r.status_code != 200 else r.text

def extInf(t):
    p = re.compile(
        r'{"id":"(tt\d+)","titleNameText":"(.*?)".*?"titleReleaseText":"(.*?)".*?"titleTypeText":"(.*?)".*?"titlePosterImageModel":{"url":"(.*?)".*?"topCredits":\["(.*?)"\],"imageType"'
    )
    m = p.findall(t)
    return [
        {
            "id": i[0],
            "title": i[1],
            "year": i[2],
            "type": i[3],  
            "img": i[4],
            "act": i[5],
        }
        for i in m
    ]

def getDtl(i):
    h = {"User-Agent": us()}
    r = requests.get(f"https://www.imdb.com/title/{i}/", headers=h)
    return None if r.status_code != 200 else r.text


def extDtl(t):
    d = {}
    try:
        if m := re.search(r'"name":"([^"]+)"', t):
            d["title"] = m.group(1)
        if m := re.search(r'"description":"([^"]+)"', t):
            d["desc"] = m.group(1)
        if m := re.search(r'"ratingValue":(\d+\.\d+)', t):
            d["rate"] = m.group(1)
        if m := re.search(r'"image":"(https://m.media-amazon.com/images/[^"]+)"', t):
            d["img"] = m.group(1)
    except Exception as e:
        print(f"❌ غلط ف التفاصيل: {e}")
    return d if "title" in d else None


@bot.message_handler(commands=["start"])
def wlcm(m):
    bot.reply_to(
        m,
        "👋 <b>اهلا بيك ف بوت IMDb!</b>\n🎬 <i>ابعت اسم الفيلم او المسلسل اللي عايز تدور عليه.</i>",
    )


@bot.message_handler(func=lambda m: True)
def hndl(m):
    q = m.text.strip()
    bot.reply_to(m, "🔎 <i>لحظه وهجبلك البحث...</i>")
    r = srch(q)
    if not r:
        bot.reply_to(m, "❌ <b>في مشكله ف البحث!</b>")
        return
    d = extInf(r)
    if not d:
        bot.reply_to(m, "⚠️ <b>ملقتش نتائج، جرب اسم ادق.</b>")
        return
    k = telebot.types.InlineKeyboardMarkup()
    for i in d[:5]:  
        k.add(
            telebot.types.InlineKeyboardButton(
                text=f"{i['title']} ({i['year']}) - {i['type']}", callback_data=i["id"]
            )
        )
    bot.reply_to(m, "🔽 <b>اختار النتيجه:</b>", reply_markup=k)


@bot.callback_query_handler(func=lambda c: True)
def hndlCb(c):
    i = c.data
    bot.answer_callback_query(c.id, "⏳ثواني وهجبلك التفاصيل...")
    t = getDtl(i)
    d = extDtl(t)
    if not d:
        bot.send_message(c.message.chat.id, "❌ <b>معرفتش اجيب التفاصيل.</b>")
        return
    u = f"https://www.imdb.com/title/{i}/"
    k = telebot.types.InlineKeyboardMarkup()
    k.add(telebot.types.InlineKeyboardButton(text="D E V", url="t.me/devErrorX"))
    cap = (
        f"🎬 <b>العنوان:</b> {d['title']}\n"
        f"⭐ <b>التقييم:</b> {d.get('rate','مش متاح')}\n"
        f"📝 <b>الوصف:</b> {d.get('desc','مفيش وصف')}\n\n"
        f"<i>@DevErrorX</i>"
    )
    bot.send_photo(c.message.chat.id, d["img"], caption=cap, reply_markup=k)


bot.infinity_polling(timeout=30)