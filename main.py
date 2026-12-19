import os, re, json, time, base64, socket, random, threading, html
import urllib.request, urllib.parse, urllib.error
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# ---------------- تنظیمات (از Variables / Secrets خوانده می‌شود) ----------------
TOKEN = os.environ["BOT_TOKEN"]
CHANNEL = os.environ.get("CHANNEL", "@ProxyDailyIR")
DATA_DIR = os.environ.get("DATA_DIR", ".")
CHANNEL_URL = "https://t.me/" + CHANNEL.lstrip("@")
API = "https://api.telegram.org/bot%s/" % TOKEN

POST_EVERY = int(os.environ.get("POST_EVERY", str(4 * 3600)))
REFRESH_EVERY = int(os.environ.get("REFRESH_EVERY", str(25 * 60)))
PER_POST = int(os.environ.get("PER_POST", "5"))
PER_CLICK = int(os.environ.get("PER_CLICK", "5"))
V2_PER_CLICK = int(os.environ.get("V2_PER_CLICK", "4"))
MAX_TEST = int(os.environ.get("MAX_TEST", "600"))
DISCOVER = os.environ.get("DISCOVER", "1") == "1"
DISCOVER_EVERY = int(os.environ.get("DISCOVER_EVERY", str(12 * 3600)))
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")

# ---------------- منابع گسترده پروکسی و V2Ray ----------------
PROXY_SOURCES = [
    "https://raw.githubusercontent.com/SoliSpirit/mtproto/master/all_proxies.txt",
    "https://raw.githubusercontent.com/SoliSpirit/mtproto/master/mtproto.txt",
    "https://raw.githubusercontent.com/MisterOrangeGreen/proxy-list/main/all_proxies.txt",
    "https://raw.githubusercontent.com/suryadev-sm/free-mtproto-proxy-list/main/proxies.txt",
    "https://raw.githubusercontent.com/hookzof/socks5_list/master/tg/mtproto.json",
    "https://raw.githubusercontent.com/ALIILAPRO/MTProtoProxy/main/README.md",
    "https://raw.githubusercontent.com/imi82/mtproto/main/README.md",
    "https://raw.githubusercontent.com/soroushmirzaei/telegram-proxies-list/main/README.md",
    "https://raw.githubusercontent.com/yemixzy/mtproto/main/proxies.txt",
    "https://raw.githubusercontent.com/rdavydov/proxy-list/main/proxies_tg.txt",
    "https://raw.githubusercontent.com/proxifly/free-proxy-list/main/proxies/tg/data.txt",
    "https://raw.githubusercontent.com/Argh94/Proxy-List/main/MTProto.txt",
    "https://raw.githubusercontent.com/roosterkid/openproxylist/main/MTPROTO.txt",
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks5.txt",
    "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks5.txt",
    "https://raw.githubusercontent.com/mmpx12/proxy-list/master/socks5.txt",
    "https://raw.githubusercontent.com/elliottophellia/proxylist/master/results/socks5/mix/socks5.txt",
    "https://raw.githubusercontent.com/v2ray-config/Telegram-Proxy/main/proxies.txt",
    "https://raw.githubusercontent.com/MortezaBashsiz/Telegram_proxy/main/proxy.txt",
    "https://raw.githubusercontent.com/Hyperion-14/MTProto-Proxy-List/main/proxies.txt",
]

V2_SOURCES = [
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/All_Configs_Sub.txt",
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/All_Configs_base64_Sub.txt",
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/Sub1.txt",
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/Sub2.txt",
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/Sub3.txt",
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/Sub4.txt",
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/Sub5.txt",
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/Sub6.txt",
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/Splitted-By-Protocol/vmess.txt",
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/Splitted-By-Protocol/vless.txt",
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/Splitted-By-Protocol/trojan.txt",
    "https://raw.githubusercontent.com/barry-far/V2ray-config/main/Splitted-By-Protocol/ss.txt",
    "https://raw.githubusercontent.com/Epodonios/v2ray-configs/main/All_Configs_Sub.txt",
    "https://raw.githubusercontent.com/mahdibland/V2RayAggregator/master/sub/sub_merge.txt",
    "https://raw.githubusercontent.com/mahdibland/V2RayAggregator/master/sub/sub_merge_base64.txt",
    "https://raw.githubusercontent.com/mfuu/v2ray/master/v2ray",
    "https://raw.githubusercontent.com/peasftw/v2ray-configs/main/sub.txt",
    "https://raw.githubusercontent.com/itsyebekhe/tx-v2ray/main/vless.txt",
    "https://raw.githubusercontent.com/itsyebekhe/tx-v2ray/main/vmess.txt",
    "https://raw.githubusercontent.com/itsyebekhe/tx-v2ray/main/trojan.txt",
    "https://raw.githubusercontent.com/itsyebekhe/tx-v2ray/main/shadowsocks.txt",
    "https://raw.githubusercontent.com/ALIILAPRO/v2rayNG-Config/main/sub.txt",
    "https://raw.githubusercontent.com/yebekhe/TVC/main/subscriptions/xray/normal/mix",
    "https://raw.githubusercontent.com/Surfboardv2ray/TGParse/main/splitted/vmess",
    "https://raw.githubusercontent.com/Surfboardv2ray/TGParse/main/splitted/vless",
    "https://raw.githubusercontent.com/Surfboardv2ray/TGParse/main/splitted/trojan",
    "https://raw.githubusercontent.com/Surfboardv2ray/TGParse/main/splitted/ss",
    "https://raw.githubusercontent.com/ripaozhou/freenode/main/sub",
    "https://raw.githubusercontent.com/Pawdroid/Free-servers/main/sub",
    "https://raw.githubusercontent.com/freefq/free/master/v2",
]

PROXY_QUERIES = [
    "mtproto proxy",
    "telegram proxy list",
    "free mtproto proxies",
    "mtproto telegram",
    "tg proxy secret",
    "socks5 telegram proxy",
]

V2_QUERIES = [
    "v2ray configs",
    "free v2ray subscription",
    "vless vmess configs",
    "trojan vless subscription",
    "v2ray sub iran",
    "xray reality vless",
]

PROXY_FILES = [
    "README.md", "all_proxies.txt", "proxies.txt", "proxy.txt", "mtproto.txt",
    "mtproto_proxies.txt", "telegram_proxies.txt", "proxies/mtproto.txt",
    "MTProto.txt", "tg.txt", "mtproto.json", "list.txt"
]

V2_FILES = [
    "README.md", "configs.txt", "all_configs.txt", "All_Configs_Sub.txt", "sub.txt",
    "subscription.txt", "v2ray.txt", "vless.txt", "vmess.txt", "trojan.txt", "ss.txt",
    "Splitted-By-Protocol/vless.txt", "Splitted-By-Protocol/vmess.txt",
    "Splitted-By-Protocol/trojan.txt", "Splitted-By-Protocol/ss.txt", "sub/sub_merge.txt",
    "subscriptions/xray/normal/mix"
]

# ---------------- متن‌های متنوع و غیرتکراری ----------------
QUOTES = [
    "هر شبِ تاریک، پشتِ سرش یک صبحِ روشن پنهان کرده است.",
    "راه را کسی پیدا می‌کند که از قدم‌های کوچک نترسد.",
    "دل که روشن باشد، دیوار هم دروازه می‌شود.",
    "پل‌ها را برای عبور ساخته‌اند، نه برای ماندن.",
    "سکوتِ شب هم صدایی دارد، برای کسی که گوش بدهد.",
    "هیچ ابری آن‌قدر ماندگار نیست که آفتاب را از یاد ببرد.",
    "آزادی از یک پنجره‌ی باز شروع می‌شود.",
    "هر پیامی که می‌رسد، دریچه‌ای است به دلی که منتظر بود.",
    "فاصله‌ها را کلمه‌ها کوتاه می‌کنند.",
    "رود به دریا می‌رسد، چون ایستادن را بلد نیست.",
    "چراغی که در دل داری، از هر ستاره‌ای دلگرم‌کننده‌تر است.",
    "امید کوچک‌ترین پرنده‌ی جهان است، اما از همه بلندتر پرواز می‌کند.",
    "دوری فقط نامِ دیگرِ دیدارِ به‌تعویق‌افتاده است.",
    "باران که ببارد، خاکِ تشنه هم ترانه‌ای می‌خواند.",
    "هر گره‌ای را دستی هست که بازش کند؛ صبور باش.",
    "کلمه کوچک‌ترین خانه‌ای است که می‌شود در آن با هم بود.",
    "بهار پاسخِ زمستان است به همه‌ی نگرانی‌های ما.",
    "مسیر هر قدر پیچ‌درپیچ باشد، مقصد همان است که دل می‌خواهد.",
    "نور را از شکاف دیوار هم می‌شود دید، اگر چشمت به روشنایی باشد.",
    "قصه‌ی هر روز را خودت می‌نویسی؛ امروز را قشنگ شروع کن.",
    "دوستی پروکسیِ دل‌هاست؛ هر جا باشی، وصل می‌شوی.",
    "سیم‌ها قطع می‌شوند، اما دل‌ها راه خودشان را پیدا می‌کنند.",
    "شبِ بلند فقط انتظارِ صبح را طولانی‌تر می‌کند.",
    "هر کوه از دور دیوار است و از نزدیک پله.",
    "آرام برو، اما نایست.",
    "کوچک‌ترین چراغ در تاریکی بزرگ‌ترین خبر است.",
    "آسمان همه‌جا یکی است، فقط پنجره‌ها فرق دارند.",
    "گاهی یک اتصال ساده دنیایی را به هم نزدیک می‌کند.",
    "صبر ترجمه‌ی زیبای امید است.",
    "هر روز فرصتی تازه است برای وصل شدن دوباره.",
    "ساده‌ترین مسیرها، گاهی زیباترین منظره‌ها را دارند.",
    "در اوج شلوغی هم می‌توان یک گوشه‌ی آرام ساخت.",
]

# ---------------- عکس‌های تصادفی و غیرتکراری ----------------
IMAGES = [
    "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1080&q=80",
    "https://images.unsplash.com/photo-1451187580459-43490279c0fa?auto=format&fit=crop&w=1080&q=80",
    "https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?auto=format&fit=crop&w=1080&q=80",
    "https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=1080&q=80",
    "https://images.unsplash.com/photo-1470071459604-3b5ec3a7fe05?auto=format&fit=crop&w=1080&q=80",
    "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?auto=format&fit=crop&w=1080&q=80",
    "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1080&q=80",
    "https://images.unsplash.com/photo-1493246507139-91e8fad9978e?auto=format&fit=crop&w=1080&q=80",
    "https://images.unsplash.com/photo-1519681393784-d120267933ba?auto=format&fit=crop&w=1080&q=80",
    "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1080&q=80",
    "https://images.unsplash.com/photo-1469474968028-56623f02e42e?auto=format&fit=crop&w=1080&q=80",
    "https://images.unsplash.com/photo-1501785888041-af3ef285b470?auto=format&fit=crop&w=1080&q=80",
    "https://images.unsplash.com/photo-1531297484001-80022131f5a1?auto=format&fit=crop&w=1080&q=80",
    "https://images.unsplash.com/photo-1550751827-4bd374c3f58b?auto=format&fit=crop&w=1080&q=80",
    "https://images.unsplash.com/photo-1517694712202-14dd9538aa97?auto=format&fit=crop&w=1080&q=80",
    "https://images.unsplash.com/photo-1498050108023-c5249f4df085?auto=format&fit=crop&w=1080&q=80",
]


# ---------------- سرور سلامت برای Fly.io ----------------
class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, format, *args):
        pass


def start_health_server():
    port = int(os.environ.get("PORT", 8080))
    server = ThreadingHTTPServer(("0.0.0.0", port), HealthHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print("Health server running on 0.0.0.0:%d" % port)


# ---------------- ذخیره‌سازی وضعیت ----------------
STATE_FILE = os.path.join(DATA_DIR, "state.json")
slock = threading.Lock()
plock = threading.Lock()
tlock = threading.Lock()
pool = {"proxy": [], "v2": []}
tg_pool = {"proxy": [], "v2": []}


def load_state():
    try:
        with open(STATE_FILE) as f:
            data = json.load(f)
    except Exception:
        data = {}
    data.setdefault("posted", [])
    data.setdefault("quotes_used", [])
    data.setdefault("images_used", [])
    data.setdefault("last_post", 0)
    data.setdefault("gate_msgs", {})
    data.setdefault("found_proxy", [])
    data.setdefault("found_v2", [])
    data.setdefault("tg_proxy", [])
    data.setdefault("tg_v2", [])
    return data


state = load_state()


def save_state():
    with slock:
        try:
            os.makedirs(DATA_DIR, exist_ok=True)
            tmp = STATE_FILE + ".tmp"
            with open(tmp, "w") as f:
                json.dump(state, f)
            os.replace(tmp, STATE_FILE)
        except Exception as e:
            print("save error:", e)


# ---------------- ارتباط با تلگرام ----------------
def tg(method, **params):
    data = {
        k: (json.dumps(v) if isinstance(v, (dict, list, bool)) else v)
        for k, v in params.items() if v is not None
    }
    req = urllib.request.Request(API + method, urllib.parse.urlencode(data).encode())
    try:
        with urllib.request.urlopen(req, timeout=75) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        print("tg http error", method, e.code, e.read()[:300])
    except Exception as e:
        print("tg error", method, e)
    return {}


def get_bot_username():
    env_user = os.environ.get("BOT_USERNAME", "").lstrip("@").strip()
    if env_user:
        return env_user
    info = tg("getMe")
    return (info.get("result") or {}).get("username") or "bot"


BOT_USER = get_bot_username()


def say(chat, text, buttons=None):
    return tg(
        "sendMessage",
        chat_id=chat,
        text=text,
        parse_mode="HTML",
        disable_web_page_preview=True,
        reply_markup={"inline_keyboard": buttons} if buttons else None,
    )


def send_photo_smart(chat, photo_url, caption, buttons=None):
    r = tg(
        "sendPhoto",
        chat_id=chat,
        photo=photo_url,
        caption=caption,
        parse_mode="HTML",
        reply_markup={"inline_keyboard": buttons} if buttons else None,
    )
    if r.get("ok"):
        return r
    return say(chat, caption, buttons=buttons)


def delete_msg(chat, message_id):
    if not chat or not message_id:
        return
    tg("deleteMessage", chat_id=chat, message_id=message_id)


# ---------------- انتخاب غیرتکراری متن و عکس ----------------
def pick_unique_item(pool_list, used_key):
    with slock:
        used = set(state.get(used_key, []))
        left = [i for i in range(len(pool_list)) if i not in used]
        if not left:
            used = set()
            left = list(range(len(pool_list)))
        idx = random.choice(left)
        used.add(idx)
        state[used_key] = sorted(used)
        save_state()
    return pool_list[idx]


def pick_unique_quote():
    return pick_unique_item(QUOTES, "quotes_used")


def pick_unique_image():
    return pick_unique_item(IMAGES, "images_used")


# ---------------- جمع‌آوری و تست ----------------
def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read(15_000_000).decode("utf-8", "ignore")


def link(p):
    return "https://t.me/proxy?server=%s&port=%d&secret=%s" % (
        p[0], p[1], urllib.parse.quote(p[2], safe="")
    )


def parse_proxies(text):
    out = {}
    for m in re.findall(r'(?:tg://proxy|https://t\.me/proxy)\?[^\s"<>]+', text):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(html.unescape(m)).query)
        try:
            s, p, sec = q["server"][0], int(q["port"][0]), q["secret"][0]
        except (KeyError, ValueError):
            continue
        if 0 < p < 65536 and sec:
            out[(s, p, sec)] = 1
    return list(out)


def b64(s):
    s = s.strip()
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def v2_hostport(c):
    try:
        if c.startswith("vmess://"):
            j = json.loads(b64(c[8:]).decode("utf-8", "ignore"))
            return str(j["add"]), int(j["port"])
        u = urllib.parse.urlparse(c)
        if c.startswith("ss://") and "@" not in u.netloc:
            d = b64(c[5:].split("#")[0]).decode("utf-8", "ignore")
            h, p = d.rsplit("@", 1)[1].rsplit(":", 1)
            return h, int(p)
        if u.hostname and u.port:
            return u.hostname, u.port
    except Exception:
        pass
    return None


def parse_v2(text):
    pat = r'(?:vmess|vless|trojan|ss)://[^\s"<>]+'
    found = re.findall(pat, text)
    if not found:
        try:
            found = re.findall(pat, b64(text).decode("utf-8", "ignore"))
        except Exception:
            found = []
    out = []
    for c in dict.fromkeys(found):
        hp = v2_hostport(c)
        if hp and 0 < hp[1] < 65536:
            out.append((c, hp[0], hp[1]))
    return out


def alive(hp):
    try:
        socket.create_connection(hp, timeout=4).close()
        return True
    except Exception:
        return False


def keep_alive(items, hp_of):
    if not items:
        return []
    with ThreadPoolExecutor(50) as ex:
        res = list(ex.map(lambda it: alive(hp_of(it)), items))
    return [it for it, g in zip(items, res) if g]


def all_sources(kind):
    static = PROXY_SOURCES if kind == "proxy" else V2_SOURCES
    with slock:
        dyn = list(state.get("found_" + kind, []))
    return list(dict.fromkeys(static + dyn))


def gather(kind, parser):
    def one(u):
        try:
            return parser(fetch(u))
        except Exception as e:
            print("source failed:", u, e)
            return []

    with ThreadPoolExecutor(12) as ex:
        results = list(ex.map(one, all_sources(kind)))
    merged = []
    for r in results:
        merged += r
    return merged


def ingest_text_sources(text: str):
    if not text:
        return
    found_p = parse_proxies(text)
    found_v = parse_v2(text)
    with tlock:
        if found_p:
            existing_p = set(tg_pool["proxy"])
            for p in found_p:
                if p not in existing_p:
                    tg_pool["proxy"].append(p)
                    existing_p.add(p)
            tg_pool["proxy"] = tg_pool["proxy"][-1500:]
        if found_v:
            existing_v = {x[0] for x in tg_pool["v2"]}
            for item in found_v:
                if item[0] not in existing_v:
                    tg_pool["v2"].append(item)
                    existing_v.add(item[0])
            tg_pool["v2"] = tg_pool["v2"][-1500:]


def extract_msg_text(msg: dict) -> str:
    parts = []
    for k in ("text", "caption"):
        if isinstance(msg.get(k), str):
            parts.append(msg[k])
    return "\n".join(parts)


def poll_telegram_sources():
    offset = None
    while True:
        try:
            res = tg("getUpdates", offset=offset, timeout=50)
            for upd in res.get("result", []):
                offset = upd["update_id"] + 1
                msg = upd.get("message") or upd.get("channel_post") or upd.get("edited_channel_post")
                if isinstance(msg, dict):
                    ingest_text_sources(extract_msg_text(msg))
        except Exception as e:
            print("poll error:", e)
            time.sleep(5)


def refresh():
    with tlock:
        extra_p = list(tg_pool["proxy"])
        extra_v = list(tg_pool["v2"])

    cands = list(dict.fromkeys(gather("proxy", parse_proxies) + extra_p))
    random.shuffle(cands)
    ok_p = keep_alive(cands[:MAX_TEST], lambda p: (p[0], p[1]))

    v2 = list(dict.fromkeys(gather("v2", parse_v2) + extra_v))
    random.shuffle(v2)
    ok_v = keep_alive(v2[:MAX_TEST], lambda it: (it[1], it[2]))

    with plock:
        if ok_p:
            pool["proxy"] = ok_p
        if ok_v:
            pool["v2"] = ok_v
    print("refresh done: proxies=%d/%d v2=%d/%d" % (len(ok_p), len(cands), len(ok_v), len(v2)))


# ---------------- جست‌وجوی خودکار منابع جدید در گیت‌هاب ----------------
def gh_search(query):
    since = time.strftime("%Y-%m-%d", time.gmtime(time.time() - 45 * 86400))
    url = "https://api.github.com/search/repositories?" + urllib.parse.urlencode({
        "q": "%s in:name,description pushed:>%s" % (query, since),
        "sort": "updated",
        "per_page": 20,
    })
    headers = {"User-Agent": "Mozilla/5.0", "Accept": "application/vnd.github+json"}
    if GITHUB_TOKEN:
        headers["Authorization"] = "Bearer " + GITHUB_TOKEN
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=25) as r:
        items = json.loads(r.read()).get("items", [])
    return [(i["full_name"], i["default_branch"]) for i in items if not i.get("fork")]


def discover_kind(queries, files, parser):
    repos = []
    for q in queries:
        try:
            repos += gh_search(q)
        except Exception as e:
            print("github search failed:", q, e)
        time.sleep(7)
    repos = list(dict.fromkeys(repos))
    urls = [
        "https://raw.githubusercontent.com/%s/%s/%s" % (name, br, urllib.parse.quote(f))
        for name, br in repos for f in files
    ]

    def check(u):
        try:
            return u if parser(fetch(u)) else None
        except Exception:
            return None

    with ThreadPoolExecutor(12) as ex:
        good = [u for u in ex.map(check, urls) if u]
    return repos, good[:60]


def discover():
    rp, good_p = discover_kind(PROXY_QUERIES, PROXY_FILES, parse_proxies)
    rv, good_v = discover_kind(V2_QUERIES, V2_FILES, parse_v2)
    with slock:
        if rp:
            state["found_proxy"] = good_p
        if rv:
            state["found_v2"] = good_v
        state["last_discover"] = time.time()
        save_state()
    print("discover done: repos=%d/%d new sources: proxy=%d v2=%d"
          % (len(rp), len(rv), len(good_p), len(good_v)))


def refresher():
    while True:
        try:
            refresh()
            if DISCOVER and time.time() - state.get("last_discover", 0) > DISCOVER_EVERY:
                discover()
                refresh()
        except Exception as e:
            print("refresh error:", e)
        time.sleep(REFRESH_EVERY)


# ---------------- پست خودکار کانال ----------------
def bot_button():
    return [{"text": "🤖 ورود به ربات (پروکسی و V2Ray)", "url": "https://t.me/" + BOT_USER}]


def post_to_channel():
    with slock:
        posted = set(state.get("posted", []))
    with plock:
        fresh = [p for p in pool["proxy"] if link(p) not in posted]
    if not fresh:
        return False
    random.shuffle(fresh)
    chosen = fresh[:PER_POST]
    quote = html.escape(pick_unique_quote())
    photo = pick_unique_image()
    caption = (
        "🔥 <b>پروکسی‌های جدید و تست‌شده</b>\n\n"
        "<i>«%s»</i>\n\n"
        "✅ اتصال به سرور بررسی شد\n"
        "👇 برای اتصال سریع روی دکمه‌ها بزنید"
        % quote
    )
    buttons = [
        [{"text": "🔗 اتصال به پروکسی %d" % (i + 1), "url": link(p)}]
        for i, p in enumerate(chosen)
    ]
    buttons.append(bot_button())
    r = send_photo_smart(CHANNEL, photo, caption, buttons=buttons)
    if not r.get("ok"):
        print("post failed:", r)
        return False
    with slock:
        state["posted"] = (state.get("posted", []) + [link(p) for p in chosen])[-6000:]
        save_state()
    return True


def scheduler():
    while True:
        wait = state.get("last_post", 0) + POST_EVERY - time.time()
        if wait > 0:
            time.sleep(min(wait, 60))
            continue
        ok = False
        try:
            ok = post_to_channel()
        except Exception as e:
            print("post error:", e)
        with slock:
            state["last_post"] = time.time() if ok else time.time() - POST_EVERY + 600
            save_state()


# ---------------- مدیریت پیام عضویت و منوی شیشه‌ای ----------------
def is_member(uid):
    r = tg("getChatMember", chat_id=CHANNEL, user_id=uid)
    status = r.get("result", {}).get("status")
    if not r:
        return False
    return status in ("member", "administrator", "creator")


def main():
    start_health_server()
    threading.Thread(target=poll_telegram_sources, daemon=True).start()
    threading.Thread(target=refresher, daemon=True).start()
    threading.Thread(target=scheduler, daemon=True).start()
    while True:
        time.sleep(3600)


if __name__ == "__main__":
    main()
