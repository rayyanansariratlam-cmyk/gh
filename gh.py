import logging
import json
import os
import random
import string
from datetime import datetime, timedelta
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes,
    ConversationHandler
)

# ================= CONFIGURATION =================
BOT_TOKEN = "8979615314:AAHlrw2UOuYQOFXnDCOP4VZ8qY4UhS0_sno"
ADMIN_ID = 8170952537  # Admin Integer ID

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', 
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Conversation States Matrix
(
    U_WELCOME, U_LANGUAGE, U_CHANNEL_CHECK, U_MAIN_CHOICE, 
    U_APK_CHOICE, U_HACK_CHOICE, U_DURATION_CHOICE, U_SCREENSHOT,
    U_REDEEM,
    A_MENU_CHOICE, A_BRAND_NAME, A_DEL_BRAND, A_PLAN_BRAND, 
    A_PLAN_DETAILS, A_DEL_PLAN,
    A_RED_DEVICES, A_RED_VALUE, A_DEL_RED, 
    A_QR, A_TUTORIAL, A_SUPPORT, A_BROADCAST,
    A_PAYMENT_REQUESTS, A_SEND_KEY
) = range(25)

# ================= LANGUAGE SUPPORT =================
LANGUAGES = {
    'en': {
        'name': 'English',
        'welcome': "👋 *Welcome to Premium Key Store!*\n\nPlease select your language:",
        'main_menu': "🏠 *Main Menu*\n\nSelect an option below:",
        'purchase_key': "🔑 Purchase Key",
        'my_keys': "📋 My Keys",
        'redeem_code': "🎁 Redeem Code",
        'how_to_buy': "📚 How To Buy?",
        'my_id': "🆔 My ID",
        'contact_support': "🆘 Contact Support",
        'admin_panel': "👑 Admin Panel",
        'cancel': "🔙 Cancel & Go Back",
        'no_brands': "⚠️ No active brands configuration available.",
        'select_brand': "🛒 *Select Available Brand:*",
        'select_apk': "📱 *Select APK:*",
        'select_hack': "⚡ *Select Hack Feature:*",
        'select_duration': "⏱ *Select Duration:*",
        'enter_redeem': "🎁 *Please enter your Redeem Code below:*",
        'invalid_code': "❌ Invalid Redeem Code.",
        'code_used': "❌ Code already used or expired.",
        'redeem_success': "🎉 *Redeem Successful!*\n\n✅ Your account has been credited!",
        'upload_screenshot': "📸 *Please upload payment screenshot:*",
        'payment_received': "⏳ *Payment Receipt received! Admin is verifying your transaction.*",
        'no_keys': "📋 *You don't have any active license keys right now.*",
        'channel_join': "📢 *Please join our official channel to continue:*\n\n@YourChannelName\n\nClick 'Continue' after joining.",
        'continue_btn': "✅ Continue"
    },
    'hi': {
        'name': 'हिन्दी',
        'welcome': "👋 *प्रीमियम की स्टोर में आपका स्वागत है!*\n\nकृपया अपनी भाषा चुनें:",
        'main_menu': "🏠 *मुख्य मेनू*\n\nनीचे एक विकल्प चुनें:",
        'purchase_key': "🔑 की खरीदें",
        'my_keys': "📋 मेरी कीज़",
        'redeem_code': "🎁 रिडीम कोड",
        'how_to_buy': "📚 कैसे खरीदें?",
        'my_id': "🆔 मेरी आईडी",
        'contact_support': "🆘 सहायता से संपर्क करें",
        'admin_panel': "👑 एडमिन पैनल",
        'cancel': "🔙 रद्द करें और वापस जाएं",
        'no_brands': "⚠️ कोई सक्रिय ब्रांड उपलब्ध नहीं है।",
        'select_brand': "🛒 *उपलब्ध ब्रांड चुनें:*",
        'select_apk': "📱 *एपीके चुनें:*",
        'select_hack': "⚡ *हैक फीचर चुनें:*",
        'select_duration': "⏱ *अवधि चुनें:*",
        'enter_redeem': "🎁 *कृपया अपना रिडीम कोड नीचे दर्ज करें:*",
        'invalid_code': "❌ अमान्य रिडीम कोड।",
        'code_used': "❌ कोड पहले ही उपयोग किया जा चुका है या समाप्त हो गया है।",
        'redeem_success': "🎉 *रिडीम सफल!*\n\n✅ आपका खाता क्रेडिट कर दिया गया है!",
        'upload_screenshot': "📸 *कृपया भुगतान स्क्रीनशॉट अपलोड करें:*",
        'payment_received': "⏳ *भुगतान रसीद प्राप्त हुई! एडमिन आपके लेनदेन की पुष्टि कर रहा है।*",
        'no_keys': "📋 *आपके पास इस समय कोई सक्रिय लाइसेंस कुंजी नहीं है।*",
        'channel_join': "📢 *जारी रखने के लिए कृपया हमारे आधिकारिक चैनल को जॉइन करें:*\n\n@YourChannelName\n\nजॉइन करने के बाद 'जारी रखें' पर क्लिक करें।",
        'continue_btn': "✅ जारी रखें"
    },
    'te': {
        'name': 'తెలుగు',
        'welcome': "👋 *ప్రీమియం కీ స్టోర్కు స్వాగతం!*\n\nదయచేసి మీ భాషను ఎంచుకోండి:",
        'main_menu': "🏠 *ప్రధాన మెనూ*\n\nదిగువ ఎంపికను ఎంచుకోండి:",
        'purchase_key': "🔑 కీ కొనుగోలు చేయండి",
        'my_keys': "📋 నా కీలు",
        'redeem_code': "🎁 రిడీమ్ కోడ్",
        'how_to_buy': "📚 ఎలా కొనుగోలు చేయాలి?",
        'my_id': "🆔 నా ID",
        'contact_support': "🆘 మద్దతును సంప్రదించండి",
        'admin_panel': "👑 అడ్మిన్ ప్యానెల్",
        'cancel': "🔙 రద్దు చేసి తిరిగి వెళ్ళండి",
        'no_brands': "⚠️ ఎటువంటి చురుకైన బ్రాండ్లు అందుబాటులో లేవు.",
        'select_brand': "🛒 *అందుబాటులో ఉన్న బ్రాండ్ను ఎంచుకోండి:*",
        'select_apk': "📱 *APK ఎంచుకోండి:*",
        'select_hack': "⚡ *హ్యాక్ ఫీచర్ ఎంచుకోండి:*",
        'select_duration': "⏱ *వ్యవధిని ఎంచుకోండి:*",
        'enter_redeem': "🎁 *దయచేసి మీ రిడీమ్ కోడ్ ను నమోదు చేయండి:*",
        'invalid_code': "❌ చెల్లని రిడీమ్ కోడ్.",
        'code_used': "❌ కోడ్ ఇప్పటికే ఉపయోగించబడింది లేదా ముగిసింది.",
        'redeem_success': "🎉 *రిడీమ్ విజయవంతమైంది!*\n\n✅ మీ ఖాతా క్రెడిట్ చేయబడింది!",
        'upload_screenshot': "📸 *దయచేసి చెల్లింపు స్క్రీన్షాట్ అప్లోడ్ చేయండి:*",
        'payment_received': "⏳ *చెల్లింపు రసీదు అందింది! అడ్మిన్ మీ లావాదేవీని ధృవీకరిస్తున్నాడు.*",
        'no_keys': "📋 *మీకు ఈ సమయంలో ఎటువంటి చురుకైన లైసెన్స్ కీలు లేవు.*",
        'channel_join': "📢 *కొనసాగించడానికి దయచేసి మా అధికారిక ఛానెల్లో చేరండి:*\n\n@YourChannelName\n\nచేరిన తర్వాత 'కొనసాగించండి' క్లిక్ చేయండి.",
        'continue_btn': "✅ కొనసాగించండి"
    }
}

# ================= DATABASE ENGINE =================
class JSONDatabase:
    def __init__(self, filename="premium_data.json"):
        self.filename = filename
        self.load()

    def load(self):
        if os.path.exists(self.filename):
            with open(self.filename, 'r') as f:
                self.data = json.load(f)
        else:
            self.data = {
                "users": {},          
                "brands": ["Rolex Mod", "Ztrax"],
                "apks": {
                    "Rolex Mod": ["Rolex APK", "Rolex Lite"],
                    "Ztrax": ["Ztrax Pro", "Ztrax Basic"]
                },
                "hacks": {
                    "Rolex APK": ["Auto Aim", "Wall Hack", "Speed Hack"],
                    "Rolex Lite": ["Auto Aim", "Speed Hack"],
                    "Ztrax Pro": ["Aimbot", "ESP", "Radar Hack"],
                    "Ztrax Basic": ["Aimbot", "Radar Hack"]
                },
                "durations": [
                    {"id": "D1", "hours": 5, "price": 30},
                    {"id": "D2", "hours": 24, "price": 99},
                    {"id": "D3", "hours": 72, "price": 199},
                    {"id": "D4", "hours": 168, "price": 399}
                ],
                "plans": {
                    "Rolex Mod": [
                        {"id": "P1", "duration_hours": 5, "price": 30},
                        {"id": "P2", "duration_hours": 24, "price": 99}
                    ]
                },          
                "keys": {},           
                "redeem_codes": {},   
                "payments": {},
                "payment_requests": {},
                "settings": {
                    "qr_url": "https://kommodo.ai/i/qF4FLWL7wK3SjLsyNmH1",
                    "tutorial_video": "https://youtube.com/watch?v=example", 
                    "support_user": "@Narendra_Modih",
                    "channel": "@YourChannelName"
                }
            }
            self.save()

    def save(self):
        with open(self.filename, 'w') as f:
            json.dump(self.data, f, indent=4)

    def register_user(self, uid, username, language='en'):
        uid_str = str(uid)
        if uid_str not in self.data["users"]:
            self.data["users"][uid_str] = {
                "username": username or "Unknown",
                "joined": datetime.now().isoformat(),
                "language": language,
                "purchase_history": [],
                "redeem_history": []
            }
            self.save()
        elif "language" not in self.data["users"][uid_str]:
            self.data["users"][uid_str]["language"] = language
            self.save()
        return self.data["users"][uid_str]

    def get_user_language(self, uid):
        uid_str = str(uid)
        if uid_str in self.data["users"]:
            return self.data["users"][uid_str].get("language", 'en')
        return 'en'

    def add_purchase_history(self, uid, purchase_data):
        uid_str = str(uid)
        if uid_str in self.data["users"]:
            if "purchase_history" not in self.data["users"][uid_str]:
                self.data["users"][uid_str]["purchase_history"] = []
            self.data["users"][uid_str]["purchase_history"].append(purchase_data)
            self.save()

    def add_redeem_history(self, uid, redeem_data):
        uid_str = str(uid)
        if uid_str in self.data["users"]:
            if "redeem_history" not in self.data["users"][uid_str]:
                self.data["users"][uid_str]["redeem_history"] = []
            self.data["users"][uid_str]["redeem_history"].append(redeem_data)
            self.save()

db = JSONDatabase()

def generate_id(length=8):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

def get_text(uid, key):
    lang = db.get_user_language(uid)
    return LANGUAGES.get(lang, LANGUAGES['en']).get(key, key)

# ================= REUSABLE KEYBOARDS =================
def user_bottom_keyboard(uid):
    text = get_text(uid, '')
    # Create dynamic keyboard with texts
    return ReplyKeyboardMarkup([
        [get_text(uid, 'purchase_key'), get_text(uid, 'my_keys')],
        [get_text(uid, 'redeem_code'), get_text(uid, 'how_to_buy')],
        [get_text(uid, 'my_id'), get_text(uid, 'contact_support')],
        [get_text(uid, 'admin_panel')]
    ], resize_keyboard=True)

def cancel_bottom_keyboard(uid):
    return ReplyKeyboardMarkup([[get_text(uid, 'cancel')]], resize_keyboard=True)

def admin_bottom_keyboard():
    return ReplyKeyboardMarkup([
        ["➕ Add Brand", "❌ Delete Brand"],
        ["➕ Add APK", "❌ Delete APK"],
        ["➕ Add Hack", "❌ Delete Hack"],
        ["➕ Add Plan", "❌ Delete Plan"],
        ["➕ Add Redeem Code", "❌ Delete Redeem Code"],
        ["🖼 Change QR", "📹 Change Tutorial"],
        ["📞 Change Support", "📢 Broadcast"],
        ["📊 Stats & Users", "💰 Payment Requests"],
        ["👥 User List", "🔙 Exit Admin Panel"]
    ], resize_keyboard=True)

def language_keyboard():
    keyboard = []
    for code, lang in LANGUAGES.items():
        keyboard.append([f"{lang['name']} - {code.upper()}"])
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

# ================= USER CONTROLLERS =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid = user.id
    
    # Check if user exists, if not register with default language
    if str(uid) not in db.data["users"]:
        db.register_user(uid, user.username, 'en')
    
    # Check if user has language set
    lang = db.get_user_language(uid)
    if not lang:
        # Show language selection
        await update.message.reply_text(
            "🌍 *Welcome! Please select your language:*\n\n"
            "👇 Choose your language from below:",
            reply_markup=language_keyboard(),
            parse_mode="Markdown"
        )
        return U_LANGUAGE
    
    # Check channel join (optional)
    await update.message.reply_text(
        get_text(uid, 'channel_join'),
        reply_markup=ReplyKeyboardMarkup([[get_text(uid, 'continue_btn')]], resize_keyboard=True),
        parse_mode="Markdown"
    )
    return U_CHANNEL_CHECK

async def language_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    uid = update.effective_user.id
    
    # Parse language selection
    for code, lang in LANGUAGES.items():
        if f"{lang['name']} - {code.upper()}" == text:
            db.register_user(uid, update.effective_user.username, code)
            break
    
    # Proceed to channel check
    lang = db.get_user_language(uid)
    await update.message.reply_text(
        get_text(uid, 'channel_join'),
        reply_markup=ReplyKeyboardMarkup([[get_text(uid, 'continue_btn')]], resize_keyboard=True),
        parse_mode="Markdown"
    )
    return U_CHANNEL_CHECK

async def channel_check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    uid = update.effective_user.id
    
    if text == get_text(uid, 'continue_btn'):
        await update.message.reply_text(
            get_text(uid, 'welcome') + "\n\n" + get_text(uid, 'main_menu'),
            reply_markup=user_bottom_keyboard(uid),
            parse_mode="Markdown"
        )
        return U_MAIN_CHOICE
    
    await update.message.reply_text(
        "⚠️ Please click 'Continue' button to proceed.",
        reply_markup=ReplyKeyboardMarkup([[get_text(uid, 'continue_btn')]], resize_keyboard=True)
    )
    return U_CHANNEL_CHECK

async def user_main_menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    uid = update.effective_user.id
    uid_str = str(uid)
    lang = db.get_user_language(uid)

    # Admin Panel Access - Only Admin
    if text == get_text(uid, 'admin_panel'):
        if update.effective_user.id != ADMIN_ID:
            await update.message.reply_text("⚠️ *You are not authorized to access Admin Panel.*", parse_mode="Markdown")
            return U_MAIN_CHOICE
        await update.message.reply_text(
            "🛠 *ADMIN CONTROL PANEL*\n\n"
            "Select an option below:",
            reply_markup=admin_bottom_keyboard(),
            parse_mode="Markdown"
        )
        return A_MENU_CHOICE

    elif text == get_text(uid, 'purchase_key'):
        if not db.data["brands"]:
            await update.message.reply_text(get_text(uid, 'no_brands'))
            return U_MAIN_CHOICE
        kb = [[b] for b in db.data["brands"]]
        kb.append([get_text(uid, 'cancel')])
        await update.message.reply_text(
            get_text(uid, 'select_brand'),
            reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True),
            parse_mode="Markdown"
        )
        return U_BRAND_CHOICE

    elif text == get_text(uid, 'my_keys'):
        user_keys = db.data["keys"].get(uid_str, [])
        if not user_keys:
            await update.message.reply_text(get_text(uid, 'no_keys'), parse_mode="Markdown")
            return U_MAIN_CHOICE
        
        out = "📋 *YOUR LICENSE KEYS:*\n\n"
        for idx, k in enumerate(user_keys, 1):
            out += f"*{idx}. Brand:* {k['brand']}\n┗ 🔑 Key: `{k['key']}`\n┗ ⏳ Status: {k['status']}\n\n"
        await update.message.reply_text(out, parse_mode="Markdown")
        return U_MAIN_CHOICE

    elif text == get_text(uid, 'redeem_code'):
        await update.message.reply_text(
            get_text(uid, 'enter_redeem'),
            reply_markup=cancel_bottom_keyboard(uid),
            parse_mode="Markdown"
        )
        return U_REDEEM

    elif text == get_text(uid, 'how_to_buy'):
        await update.message.reply_text(
            f"📚 *How to Purchase:*\n\n"
            f"📹 Tutorial Video: {db.data['settings']['tutorial_video']}"
        )
        return U_MAIN_CHOICE

    elif text == get_text(uid, 'my_id'):
        await update.message.reply_text(
            f"🆔 *Your Telegram ID:* `{uid_str}`",
            parse_mode="Markdown"
        )
        return U_MAIN_CHOICE

    elif text == get_text(uid, 'contact_support'):
        await update.message.reply_text(
            f"🆘 *Customer Support:*\n\n"
            f"📞 Contact: {db.data['settings']['support_user']}"
        )
        return U_MAIN_CHOICE
    
    return U_MAIN_CHOICE

async def user_brand_choice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    brand = update.message.text
    uid = update.effective_user.id
    lang = db.get_user_language(uid)

    if brand == get_text(uid, 'cancel'):
        await start(update, context)
        return U_MAIN_CHOICE

    if brand not in db.data["brands"]:
        await update.message.reply_text("⚠️ Invalid Brand selection.")
        return U_BRAND_CHOICE

    context.user_data["selected_brand"] = brand
    
    # Show APKs for this brand
    apks = db.data["apks"].get(brand, [])
    if not apks:
        await update.message.reply_text(f"⚠️ No APKs available for *{brand}*.", parse_mode="Markdown")
        return U_BRAND_CHOICE

    kb = [[apk] for apk in apks]
    kb.append([get_text(uid, 'cancel')])
    await update.message.reply_text(
        get_text(uid, 'select_apk'),
        reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True),
        parse_mode="Markdown"
    )
    return U_APK_CHOICE

async def user_apk_choice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    apk = update.message.text
    uid = update.effective_user.id
    lang = db.get_user_language(uid)

    if apk == get_text(uid, 'cancel'):
        await start(update, context)
        return U_MAIN_CHOICE

    brand = context.user_data.get("selected_brand")
    apks = db.data["apks"].get(brand, [])
    
    if apk not in apks:
        await update.message.reply_text("⚠️ Invalid APK selection.")
        return U_APK_CHOICE

    context.user_data["selected_apk"] = apk
    
    # Show Hacks for this APK
    hacks = db.data["hacks"].get(apk, [])
    if not hacks:
        await update.message.reply_text(f"⚠️ No hacks available for *{apk}*.", parse_mode="Markdown")
        return U_APK_CHOICE

    kb = [[hack] for hack in hacks]
    kb.append([get_text(uid, 'cancel')])
    await update.message.reply_text(
        get_text(uid, 'select_hack'),
        reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True),
        parse_mode="Markdown"
    )
    return U_HACK_CHOICE

async def user_hack_choice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    hack = update.message.text
    uid = update.effective_user.id
    lang = db.get_user_language(uid)

    if hack == get_text(uid, 'cancel'):
        await start(update, context)
        return U_MAIN_CHOICE

    apk = context.user_data.get("selected_apk")
    hacks = db.data["hacks"].get(apk, [])
    
    if hack not in hacks:
        await update.message.reply_text("⚠️ Invalid Hack selection.")
        return U_HACK_CHOICE

    context.user_data["selected_hack"] = hack
    
    # Show Durations
    durations = db.data["durations"]
    kb = [[f"{d['hours']} Hours - ₹{d['price']}"] for d in durations]
    kb.append([get_text(uid, 'cancel')])
    await update.message.reply_text(
        get_text(uid, 'select_duration'),
        reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True),
        parse_mode="Markdown"
    )
    return U_DURATION_CHOICE

async def user_duration_choice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choice = update.message.text
    uid = update.effective_user.id
    lang = db.get_user_language(uid)

    if choice == get_text(uid, 'cancel'):
        await start(update, context)
        return U_MAIN_CHOICE

    brand = context.user_data.get("selected_brand")
    apk = context.user_data.get("selected_apk")
    hack = context.user_data.get("selected_hack")
    
    selected_duration = None
    for d in db.data["durations"]:
        if f"{d['hours']} Hours - ₹{d['price']}" == choice:
            selected_duration = d
            break

    if not selected_duration:
        await update.message.reply_text("⚠️ Invalid selection.")
        return U_DURATION_CHOICE

    order_id = f"ORD-{generate_id(5)}"
    context.user_data["current_order"] = {
        "order_id": order_id,
        "brand": brand,
        "apk": apk,
        "hack": hack,
        "amount": selected_duration["price"],
        "hours": selected_duration["hours"]
    }

    pay_text = (
        f"✨ *PAYMENT DETAILS*\n\n"
        f"• *Order ID:* `{order_id}`\n"
        f"• *Brand:* {brand}\n"
        f"• *APK:* {apk}\n"
        f"• *Hack:* {hack}\n"
        f"• *Duration:* {selected_duration['hours']} Hours\n"
        f"• *Amount:* ₹{selected_duration['price']}\n\n"
        f"📸 Scan the QR code below, make payment, and send the screenshot."
    )
    
    try:
        await context.bot.send_photo(
            chat_id=update.effective_chat.id,
            photo=db.data["settings"]["qr_url"],
            caption=pay_text,
            reply_markup=cancel_bottom_keyboard(uid),
            parse_mode="Markdown"
        )
    except Exception as e:
        await update.message.reply_text(
            f"{pay_text}\n\n⚠️ QR code not available. Please contact support.",
            reply_markup=cancel_bottom_keyboard(uid),
            parse_mode="Markdown"
        )
    
    return U_SCREENSHOT

async def user_screenshot_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    lang = db.get_user_language(uid)

    if update.message.text == get_text(uid, 'cancel'):
        await start(update, context)
        return U_MAIN_CHOICE

    if not update.message.photo:
        await update.message.reply_text(
            "⚠️ Please upload a payment screenshot photo.",
            reply_markup=cancel_bottom_keyboard(uid)
        )
        return U_SCREENSHOT

    order = context.user_data.get("current_order")
    if not order:
        await update.message.reply_text("⚠️ Order expired. Please start again.")
        await start(update, context)
        return U_MAIN_CHOICE

    photo_id = update.message.photo[-1].file_id
    order_id = order["order_id"]
    user = update.effective_user

    # Store payment request
    payment_request = {
        "order_id": order_id,
        "uid": uid,
        "username": user.username or "Unknown",
        "first_name": user.first_name or "",
        "brand": order["brand"],
        "apk": order["apk"],
        "hack": order["hack"],
        "amount": order["amount"],
        "hours": order["hours"],
        "status": "PENDING",
        "timestamp": datetime.now().isoformat(),
        "photo_id": photo_id
    }
    
    db.data["payment_requests"][order_id] = payment_request
    db.save()

    # Send to admin
    admin_text = (
        f"💰 *NEW PAYMENT REQUEST*\n\n"
        f"• *Order ID:* `{order_id}`\n"
        f"• *User:* {user.first_name}\n"
        f"• *Username:* @{user.username or 'N/A'}\n"
        f"• *User ID:* `{uid}`\n"
        f"• *Brand:* {order['brand']}\n"
        f"• *APK:* {order['apk']}\n"
        f"• *Hack:* {order['hack']}\n"
        f"• *Duration:* {order['hours']} Hours\n"
        f"• *Amount:* ₹{order['amount']}\n\n"
        f"Click 'Send Key' to manually enter and send the license key."
    )
    
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔑 Send Key", callback_data=f"send_key_{order_id}")],
        [InlineKeyboardButton("❌ Reject", callback_data=f"reject_pay_{order_id}")]
    ])
    
    try:
        await context.bot.send_photo(
            chat_id=ADMIN_ID,
            photo=photo_id,
            caption=admin_text,
            reply_markup=kb,
            parse_mode="Markdown"
        )
    except Exception as e:
        logger.error(f"Failed to send payment request to admin: {e}")
        await update.message.reply_text(
            "⚠️ Payment request submitted but there was an error. Please contact support.",
            reply_markup=user_bottom_keyboard(uid)
        )
        return U_MAIN_CHOICE

    await update.message.reply_text(
        get_text(uid, 'payment_received'),
        reply_markup=user_bottom_keyboard(uid),
        parse_mode="Markdown"
    )
    
    # Store order in context for later
    context.user_data["last_order_id"] = order_id
    return U_MAIN_CHOICE

async def user_redeem_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    code = update.message.text.strip()
    uid = update.effective_user.id
    uid_str = str(uid)
    lang = db.get_user_language(uid)

    if code == get_text(uid, 'cancel'):
        await start(update, context)
        return U_MAIN_CHOICE

    if code not in db.data["redeem_codes"]:
        await update.message.reply_text(
            get_text(uid, 'invalid_code'),
            reply_markup=user_bottom_keyboard(uid)
        )
        return U_MAIN_CHOICE

    rc = db.data["redeem_codes"][code]
    if len(rc["used_by"]) >= rc["limit"] or uid_str in rc["used_by"]:
        await update.message.reply_text(
            get_text(uid, 'code_used'),
            reply_markup=user_bottom_keyboard(uid)
        )
        return U_MAIN_CHOICE

    # Add to redeem history
    redeem_data = {
        "code": code,
        "brand": rc["brand"],
        "value": rc["value"],
        "timestamp": datetime.now().isoformat()
    }
    db.add_redeem_history(uid, redeem_data)
    
    # Mark as used
    rc["used_by"].append(uid_str)
    db.save()

    await update.message.reply_text(
        f"{get_text(uid, 'redeem_success')}\n\n"
        f"• *Code:* `{code}`\n"
        f"• *Value:* ₹{rc['value']}\n"
        f"• *Brand:* {rc['brand']}",
        reply_markup=user_bottom_keyboard(uid),
        parse_mode="Markdown"
    )
    return U_MAIN_CHOICE


# ================= ADMIN CONTROLLERS =================
async def admin_entry(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    await update.message.reply_text(
        "🛠 *ADMIN CONTROL PANEL*\n\n"
        "Select an option below:",
        reply_markup=admin_bottom_keyboard(),
        parse_mode="Markdown"
    )
    return A_MENU_CHOICE

async def admin_menu_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if update.effective_user.id != ADMIN_ID:
        return
    
    if text == "🔙 Exit Admin Panel":
        uid = update.effective_user.id
        await start(update, context)
        return U_MAIN_CHOICE

    if text == "➕ Add Brand":
        await update.message.reply_text("Enter brand name:", reply_markup=cancel_bottom_keyboard(ADMIN_ID))
        return A_BRAND_NAME
    
    elif text == "❌ Delete Brand":
        if not db.data["brands"]:
            await update.message.reply_text("No brands to delete.")
            return A_MENU_CHOICE
        kb = [[b] for b in db.data["brands"]]
        kb.append(["🔙 Cancel & Go Back"])
        await update.message.reply_text("Select brand to delete:", reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True))
        return A_DEL_BRAND

    elif text == "➕ Add APK":
        kb = [[b] for b in db.data["brands"]]
        kb.append(["🔙 Cancel & Go Back"])
        await update.message.reply_text("Select brand to add APK:", reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True))
        return A_APK_BRAND

    elif text == "❌ Delete APK":
        kb = [[b] for b in db.data["brands"]]
        kb.append(["🔙 Cancel & Go Back"])
        await update.message.reply_text("Select brand to delete APK:", reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True))
        return A_DEL_APK

    elif text == "➕ Add Hack":
        # Show all APKs
        all_apks = []
        for brand, apks in db.data["apks"].items():
            for apk in apks:
                all_apks.append(apk)
        kb = [[apk] for apk in all_apks]
        kb.append(["🔙 Cancel & Go Back"])
        await update.message.reply_text("Select APK to add hack:", reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True))
        return A_HACK_APK

    elif text == "❌ Delete Hack":
        # Show all APKs
        all_apks = []
        for brand, apks in db.data["apks"].items():
            for apk in apks:
                all_apks.append(apk)
        kb = [[apk] for apk in all_apks]
        kb.append(["🔙 Cancel & Go Back"])
        await update.message.reply_text("Select APK to delete hack:", reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True))
        return A_DEL_HACK

    elif text == "➕ Add Plan":
        kb = [[b] for b in db.data["brands"]]
        kb.append(["🔙 Cancel & Go Back"])
        await update.message.reply_text("Select brand to add plan:", reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True))
        return A_PLAN_BRAND

    elif text == "❌ Delete Plan":
        kb = [[b] for b in db.data["brands"]]
        kb.append(["🔙 Cancel & Go Back"])
        await update.message.reply_text("Select brand to delete plans:", reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True))
        return A_DEL_PLAN

    elif text == "➕ Add Redeem Code":
        await update.message.reply_text(
            "📝 *Generate Redeem Code*\n\n"
            "Send exactly: `Brand,Value`\n"
            "Example: `Rolex Mod,100`\n\n"
            "Then you'll be asked for device limit.",
            reply_markup=cancel_bottom_keyboard(ADMIN_ID),
            parse_mode="Markdown"
        )
        return A_RED_BRAND

    elif text == "❌ Delete Redeem Code":
        if not db.data["redeem_codes"]:
            await update.message.reply_text("No redeem codes available.")
            return A_MENU_CHOICE
        kb = [[c] for c in db.data["redeem_codes"].keys()]
        kb.append(["🔙 Cancel & Go Back"])
        await update.message.reply_text("Select redeem code to delete:", reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True))
        return A_DEL_RED

    elif text == "🖼 Change QR":
        await update.message.reply_text("Send QR image URL:", reply_markup=cancel_bottom_keyboard(ADMIN_ID))
        return A_QR

    elif text == "📹 Change Tutorial":
        await update.message.reply_text("Send tutorial video URL:", reply_markup=cancel_bottom_keyboard(ADMIN_ID))
        return A_TUTORIAL

    elif text == "📞 Change Support":
        await update.message.reply_text("Send support handle (e.g., @username):", reply_markup=cancel_bottom_keyboard(ADMIN_ID))
        return A_SUPPORT

    elif text == "📢 Broadcast":
        await update.message.reply_text("Send broadcast message:", reply_markup=cancel_bottom_keyboard(ADMIN_ID))
        return A_BROADCAST

    elif text == "📊 Stats & Users":
        users = db.data["users"]
        active_keys = sum(len(keys) for keys in db.data["keys"].values())
        pending_payments = len([p for p in db.data["payment_requests"].values() if p["status"] == "PENDING"])
        
        await update.message.reply_text(
            f"📊 *TELEMETRY STATISTICS*\n\n"
            f"• *Total Users:* {len(users)}\n"
            f"• *Active Keys:* {active_keys}\n"
            f"• *Brands:* {len(db.data['brands'])}\n"
            f"• *Pending Payments:* {pending_payments}\n"
            f"• *Redeem Codes:* {len(db.data['redeem_codes'])}",
            parse_mode="Markdown"
        )
        return A_MENU_CHOICE

    elif text == "💰 Payment Requests":
        pending = [p for p in db.data["payment_requests"].values() if p["status"] == "PENDING"]
        if not pending:
            await update.message.reply_text("No pending payment requests.")
            return A_MENU_CHOICE
        
        for p in pending:
            await update.message.reply_text(
                f"💰 *Payment Request*\n\n"
                f"• *Order ID:* `{p['order_id']}`\n"
                f"• *User:* {p['first_name']}\n"
                f"• *Username:* @{p['username']}\n"
                f"• *User ID:* `{p['uid']}`\n"
                f"• *Brand:* {p['brand']}\n"
                f"• *APK:* {p['apk']}\n"
                f"• *Hack:* {p['hack']}\n"
                f"• *Duration:* {p['hours']} Hours\n"
                f"• *Amount:* ₹{p['amount']}",
                parse_mode="Markdown"
            )
            # Forward the screenshot
            try:
                await context.bot.send_photo(
                    chat_id=update.effective_chat.id,
                    photo=p['photo_id'],
                    caption=f"Order ID: {p['order_id']}"
                )
                kb = InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔑 Send Key", callback_data=f"send_key_{p['order_id']}")],
                    [InlineKeyboardButton("❌ Reject", callback_data=f"reject_pay_{p['order_id']}")]
                ])
                await update.message.reply_text("Actions:", reply_markup=kb)
            except Exception as e:
                logger.error(f"Failed to forward screenshot: {e}")
        
        return A_MENU_CHOICE

    elif text == "👥 User List":
        users = db.data["users"]
        if not users:
            await update.message.reply_text("No users registered.")
            return A_MENU_CHOICE
        
        user_list = "👥 *USER LIST*\n\n"
        for uid, data in list(users.items())[:20]:  # Show first 20
            user_list += f"• *ID:* `{uid}`\n"
            user_list += f"  *Username:* {data.get('username', 'N/A')}\n"
            user_list += f"  *Language:* {data.get('language', 'en')}\n"
            user_list += f"  *Joined:* {data.get('joined', 'N/A')[:10]}\n\n"
        
        if len(users) > 20:
            user_list += f"\n... and {len(users) - 20} more users."
        
        await update.message.reply_text(user_list, parse_mode="Markdown")
        return A_MENU_CHOICE

    return A_MENU_CHOICE

# ================= ADMIN SAVE FUNCTIONS =================
async def admin_brand_save(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    if txt not in db.data["brands"]:
        db.data["brands"].append(txt)
        db.save()
    await update.message.reply_text(f"✅ Brand '{txt}' added.")
    return await admin_entry(update, context)

async def admin_brand_del(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    if txt in db.data["brands"]:
        db.data["brands"].remove(txt)
        db.save()
    await update.message.reply_text(f"✅ Brand '{txt}' removed.")
    return await admin_entry(update, context)

# Additional state constants for admin
A_APK_BRAND, A_APK_NAME, A_DEL_APK, A_HACK_APK, A_HACK_NAME, A_DEL_HACK = range(25, 31)

async def admin_apk_brand_sel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    context.user_data["adm_apk_brand"] = txt
    await update.message.reply_text("Enter APK name:", reply_markup=cancel_bottom_keyboard(ADMIN_ID))
    return A_APK_NAME

async def admin_apk_save(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    brand = context.user_data.get("adm_apk_brand")
    if brand not in db.data["apks"]:
        db.data["apks"][brand] = []
    if txt not in db.data["apks"][brand]:
        db.data["apks"][brand].append(txt)
        db.save()
    await update.message.reply_text(f"✅ APK '{txt}' added to {brand}.")
    return await admin_entry(update, context)

async def admin_apk_del(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    # Show APKs for this brand
    context.user_data["adm_del_apk_brand"] = txt
    apks = db.data["apks"].get(txt, [])
    if not apks:
        await update.message.reply_text("No APKs for this brand.")
        return await admin_entry(update, context)
    kb = [[apk] for apk in apks]
    kb.append(["🔙 Cancel & Go Back"])
    await update.message.reply_text("Select APK to delete:", reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True))
    return A_DEL_APK

async def admin_apk_delete_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    brand = context.user_data.get("adm_del_apk_brand")
    if brand in db.data["apks"] and txt in db.data["apks"][brand]:
        db.data["apks"][brand].remove(txt)
        db.save()
    await update.message.reply_text(f"✅ APK '{txt}' removed.")
    return await admin_entry(update, context)

async def admin_hack_apk_sel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    context.user_data["adm_hack_apk"] = txt
    await update.message.reply_text("Enter hack name:", reply_markup=cancel_bottom_keyboard(ADMIN_ID))
    return A_HACK_NAME

async def admin_hack_save(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    apk = context.user_data.get("adm_hack_apk")
    if apk not in db.data["hacks"]:
        db.data["hacks"][apk] = []
    if txt not in db.data["hacks"][apk]:
        db.data["hacks"][apk].append(txt)
        db.save()
    await update.message.reply_text(f"✅ Hack '{txt}' added to {apk}.")
    return await admin_entry(update, context)

async def admin_hack_del(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    context.user_data["adm_del_hack_apk"] = txt
    hacks = db.data["hacks"].get(txt, [])
    if not hacks:
        await update.message.reply_text("No hacks for this APK.")
        return await admin_entry(update, context)
    kb = [[h] for h in hacks]
    kb.append(["🔙 Cancel & Go Back"])
    await update.message.reply_text("Select hack to delete:", reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True))
    return A_DEL_HACK

async def admin_hack_delete_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    apk = context.user_data.get("adm_del_hack_apk")
    if apk in db.data["hacks"] and txt in db.data["hacks"][apk]:
        db.data["hacks"][apk].remove(txt)
        db.save()
    await update.message.reply_text(f"✅ Hack '{txt}' removed.")
    return await admin_entry(update, context)

async def admin_plan_brand_sel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    context.user_data["adm_plan_brand"] = txt
    await update.message.reply_text(
        "Send exactly: `Hours,Price` (e.g. `24,150`)",
        reply_markup=cancel_bottom_keyboard(ADMIN_ID)
    )
    return A_PLAN_DETAILS

async def admin_plan_details_save(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    try:
        hrs, prc = map(int, txt.split(","))
        br = context.user_data.get("adm_plan_brand")
        if br not in db.data["plans"]:
            db.data["plans"][br] = []
        db.data["plans"][br].append({"id": generate_id(3), "duration_hours": hrs, "price": prc})
        db.save()
        await update.message.reply_text("✅ Plan saved successfully.")
    except:
        await update.message.reply_text("⚠️ Invalid format. Use: Hours,Price")
    return await admin_entry(update, context)

async def admin_plan_del(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    if txt in db.data["plans"]:
        db.data["plans"][txt] = []
        db.save()
    await update.message.reply_text(f"✅ Plans deleted for {txt}.")
    return await admin_entry(update, context)

async def admin_red_brand_value(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    try:
        brand, value = txt.split(",")
        context.user_data["adm_red_brand"] = brand.strip()
        context.user_data["adm_red_value"] = int(value.strip())
        await update.message.reply_text(
            "📱 *Device Limit*\n\n"
            "How many devices can use this redeem code?\n"
            "Send a number (e.g., `5`):",
            reply_markup=cancel_bottom_keyboard(ADMIN_ID),
            parse_mode="Markdown"
        )
        return A_RED_DEVICES
    except:
        await update.message.reply_text("⚠️ Invalid format. Use: Brand,Value")
        return A_RED_BRAND

async def admin_red_devices_save(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    try:
        limit = int(txt)
        brand = context.user_data.get("adm_red_brand")
        value = context.user_data.get("adm_red_value")
        
        # Generate code
        code = f"RD-{generate_id(6)}"
        db.data["redeem_codes"][code] = {
            "brand": brand,
            "value": value,
            "limit": limit,
            "used_by": []
        }
        db.save()
        
        await update.message.reply_text(
            f"✅ *Redeem Code Generated!*\n\n"
            f"• *Code:* `{code}`\n"
            f"• *Brand:* {brand}\n"
            f"• *Value:* ₹{value}\n"
            f"• *Device Limit:* {limit}\n\n"
            f"Share this code with users.",
            parse_mode="Markdown"
        )
    except:
        await update.message.reply_text("⚠️ Please send a valid number for device limit.")
    return await admin_entry(update, context)

async def admin_red_del(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    if txt in db.data["redeem_codes"]:
        del db.data["redeem_codes"][txt]
        db.save()
    await update.message.reply_text("✅ Redeem code deleted.")
    return await admin_entry(update, context)

async def admin_qr_save(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    db.data["settings"]["qr_url"] = txt
    db.save()
    await update.message.reply_text("✅ QR Link updated.")
    return await admin_entry(update, context)

async def admin_tut_save(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    db.data["settings"]["tutorial_video"] = txt
    db.save()
    await update.message.reply_text("✅ Tutorial link updated.")
    return await admin_entry(update, context)

async def admin_sup_save(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    db.data["settings"]["support_user"] = txt
    db.save()
    await update.message.reply_text("✅ Support handle updated.")
    return await admin_entry(update, context)

async def admin_broadcast_save(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text.strip()
    if txt == "🔙 Cancel & Go Back":
        return await admin_entry(update, context)
    
    users = list(db.data["users"].keys())
    sent = 0
    failed = 0
    
    for u in users:
        try:
            await context.bot.send_message(
                chat_id=int(u),
                text=f"📢 *BROADCAST MESSAGE*\n\n{txt}",
                parse_mode="Markdown"
            )
            sent += 1
        except Exception as e:
            failed += 1
            logger.error(f"Failed to send broadcast to {u}: {e}")
    
    await update.message.reply_text(
        f"✅ *Broadcast Complete*\n\n"
        f"• Sent: {sent}\n"
        f"• Failed: {failed}\n"
        f"• Total: {len(users)}"
    )
    return await admin_entry(update, context)

async def admin_inline_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    uid = update.effective_user.id

    if uid != ADMIN_ID:
        await query.edit_message_text("⚠️ Unauthorized access.")
        return

    if data.startswith("send_key_"):
        order_id = data.replace("send_key_", "")
        context.user_data["current_payment_order"] = order_id
        
        payment = db.data["payment_requests"].get(order_id)
        if not payment:
            await query.edit_message_text("⚠️ Payment request not found.")
            return
        
        await query.edit_message_text(
            f"🔑 *Send License Key*\n\n"
            f"Order: `{order_id}`\n"
            f"User: {payment['first_name']} (@{payment['username']})\n"
            f"Brand: {payment['brand']}\n"
            f"APK: {payment['apk']}\n"
            f"Hack: {payment['hack']}\n"
            f"Duration: {payment['hours']} Hours\n\n"
            f"Send the license key as text message:",
            parse_mode="Markdown"
        )
        return A_SEND_KEY

    elif data.startswith("reject_pay_"):
        order_id = data.replace("reject_pay_", "")
        payment = db.data["payment_requests"].get(order_id)
        if payment:
            payment["status"] = "REJECTED"
            db.save()
            
            # Notify user
            try:
                await context.bot.send_message(
                    chat_id=payment["uid"],
                    text="❌ *Your payment request has been rejected.*\n\nPlease contact support for assistance.",
                    parse_mode="Markdown"
                )
            except:
                pass
            
            await query.edit_message_text("❌ Payment request rejected.")
        else:
            await query.edit_message_text("⚠️ Payment request not found.")

async def admin_send_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    key = update.message.text.strip()
    if update.effective_user.id != ADMIN_ID:
        return

    order_id = context.user_data.get("current_payment_order")
    if not order_id:
        await update.message.reply_text("⚠️ No active payment order found.")
        return await admin_entry(update, context)

    payment = db.data["payment_requests"].get(order_id)
    if not payment:
        await update.message.reply_text("⚠️ Payment request not found.")
        return await admin_entry(update, context)

    # Mark as approved
    payment["status"] = "APPROVED"
    payment["key_sent"] = key
    db.save()

    # Store key for user
    uid_str = str(payment["uid"])
    if uid_str not in db.data["keys"]:
        db.data["keys"][uid_str] = []
    db.data["keys"][uid_str].append({
        "brand": payment["brand"],
        "key": key,
        "status": "ACTIVE",
        "purchased": datetime.now().isoformat()
    })
    db.save()

    # Add to purchase history
    purchase_data = {
        "order_id": order_id,
        "brand": payment["brand"],
        "apk": payment["apk"],
        "hack": payment["hack"],
        "hours": payment["hours"],
        "amount": payment["amount"],
        "key": key,
        "timestamp": datetime.now().isoformat()
    }
    db.add_purchase_history(payment["uid"], purchase_data)

    # Send key to user
    try:
        await context.bot.send_message(
            chat_id=payment["uid"],
            text=f"🎉 *PURCHASE APPROVED!*\n\n"
                 f"Your license key for {payment['brand']}:\n\n"
                 f"🔑 `{key}`\n\n"
                 f"• *Duration:* {payment['hours']} Hours\n"
                 f"• *APK:* {payment['apk']}\n"
                 f"• *Hack:* {payment['hack']}\n\n"
                 f"Thank you for your purchase! 🚀",
            parse_mode="Markdown"
        )
    except Exception as e:
        logger.error(f"Failed to send key to user: {e}")

    # Confirm to admin
    await update.message.reply_text(
        f"✅ *Key Sent Successfully!*\n\n"
        f"• *Order ID:* `{order_id}`\n"
        f"• *Key:* `{key}`\n"
        f"• *User:* {payment['first_name']} (@{payment['username']})\n\n"
        f"The user has been notified.",
        parse_mode="Markdown"
    )

    context.user_data["current_payment_order"] = None
    return await admin_entry(update, context)


# ================= ORCHESTRATION PIPELINE ENGINE =================
def main():
    app = Application.builder().token(BOT_TOKEN).build()
    
    conv = ConversationHandler(
        entry_points=[
            CommandHandler("start", start),
            CommandHandler("admin", admin_entry)
        ],
        states={
            U_LANGUAGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, language_selection)],
            U_CHANNEL_CHECK: [MessageHandler(filters.TEXT & ~filters.COMMAND, channel_check)],
            U_MAIN_CHOICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, user_main_menu_handler)],
            U_BRAND_CHOICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, user_brand_choice_handler)],
            U_APK_CHOICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, user_apk_choice_handler)],
            U_HACK_CHOICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, user_hack_choice_handler)],
            U_DURATION_CHOICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, user_duration_choice_handler)],
            U_SCREENSHOT: [MessageHandler(filters.PHOTO | (filters.TEXT & ~filters.COMMAND), user_screenshot_handler)],
            U_REDEEM: [MessageHandler(filters.TEXT & ~filters.COMMAND, user_redeem_handler)],
            
            A_MENU_CHOICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_menu_choice)],
            A_BRAND_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_brand_save)],
            A_DEL_BRAND: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_brand_del)],
            A_APK_BRAND: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_apk_brand_sel)],
            A_APK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_apk_save)],
            A_DEL_APK: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_apk_delete_confirm)],
            A_HACK_APK: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_hack_apk_sel)],
            A_HACK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_hack_save)],
            A_DEL_HACK: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_hack_delete_confirm)],
            A_PLAN_BRAND: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_plan_brand_sel)],
            A_PLAN_DETAILS: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_plan_details_save)],
            A_DEL_PLAN: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_plan_del)],
            A_RED_BRAND: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_red_brand_value)],
            A_RED_DEVICES: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_red_devices_save)],
            A_DEL_RED: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_red_del)],
            A_QR: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_qr_save)],
            A_TUTORIAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_tut_save)],
            A_SUPPORT: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_sup_save)],
            A_BROADCAST: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_broadcast_save)],
            A_SEND_KEY: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_send_key)]
        },
        fallbacks=[
            CommandHandler("start", start),
            CommandHandler("admin", admin_entry)
        ]
    )
    
    app.add_handler(conv)
    app.add_handler(CallbackQueryHandler(admin_inline_callback, pattern="^(send_key_|reject_pay_)"))
    
    print("🚀 Bot started successfully with enhanced features!")
    app.run_polling()

if __name__ == "__main__":
    main()