"""
Bhashini Multilingual AI Assistant Module ("SilverBot")
Powered by MeitY Bhashini / ULCA (National Language Translation Mission)
Supports 7 Indian Languages: English, Hindi, Gujarati, Marathi, Bengali, Tamil, Telugu
"""

import os
import re
import json
import urllib.request
import urllib.error

# Bhashini Dhruva / ULCA API Configuration
BHASHINI_PIPELINE_URL = "https://dhruva-api.bhashini.gov.in/services/inference/pipeline"
BHASHINI_USER_ID = os.environ.get("BHASHINI_USER_ID", "")
BHASHINI_API_KEY = os.environ.get("BHASHINI_API_KEY", "")
BHASHINI_PIPELINE_ID = os.environ.get("BHASHINI_PIPELINE_ID", "")

SUPPORTED_LANGUAGES = {
    'en': {'name': 'English', 'native': 'English'},
    'hi': {'name': 'Hindi', 'native': 'हिन्दी'},
    'gu': {'name': 'Gujarati', 'native': 'ગુજરાતી'},
    'mr': {'name': 'Marathi', 'native': 'मराठी'},
    'bn': {'name': 'Bengali', 'native': 'বাংলা'},
    'ta': {'name': 'Tamil', 'native': 'தமிழ்'},
    'te': {'name': 'Telugu', 'native': 'తెలుగు'}
}

# Accurate, native multilingual responses aligned with Silvercare's Mappls pricing & India Stack features
MULTILINGUAL_KNOWLEDGE_BASE = {
    'en': {
        'greeting': "Hello! I am SilverBot, your multilingual travel assistant powered by Bhashini AI. Ask me about railway stations, hospitals, airports, banks, pricing, safety, or live tracking!",
        'railway': "Our verified companions assist seniors at railway stations with luggage/trolley handling, platform navigation, wheelchair support, and boarding their coach safely. Tap below to view nearest railway stations and book.",
        'hospital': "We provide patient, caring companions for hospital visits, OPD queues, wheelchair support, and pharmacy pickup. Tap below to pick a nearby hospital and book.",
        'airport': "For airport travel, companions help from home pickup up to the departure gate with heavy luggage, trolley, ID/ticket check, and smooth handoff to official airline wheelchair staff. Tap below to book.",
        'bank': "Our companions help elders at banks and government offices with queue waiting, form guidance, document handling, and safe return home. Tap below to pick a nearby branch and book.",
        'market': "Need help visiting local markets, pharmacies, or temples? Our verified companions provide calm walking support and carry bags safely. Tap below to book.",
        'safety': "Every Silvercare companion is verified via DigiLocker UIDAI Aadhaar e-KYC and a State Police Clearance Certificate. Families can inspect credentials anytime and follow live trip milestones.",
        'price': "Pricing is transparent via Mappls: ₹200 base fare covers the first 4 km, plus ₹18 per additional km. You pay only after safe drop-off via UPI QR, Razorpay, or Cash.",
        'tracking': "Once booked, families get a unique tracking ID (like SC-XXXXX). Companions update live milestones — Assigned, Arrived at Pickup, In Transit, and Safely Reached — which auto-refresh on your screen.",
        'payment': "Payment is always post-trip after safe drop-off! We support NPCI Dynamic UPI QR (GPay, PhonePe, Paytm, BHIM), Razorpay Checkout (Cards & Netbanking), and Cash Handover.",
        'sos': "For emergencies, tap the red 'SOS Alert' button in the top bar anytime. It lets you call 112 directly or send an instant 112 SOS SMS with live GPS location to family contacts.",
        'booking': "Booking takes less than a minute! Either the elder or a family member can book with 1-click nearby places and wheelchair/luggage checkboxes. Tap below to open the booking portal.",
        'default': "I can help with companion bookings for railway stations, hospitals, airports, banks, or markets — or answer questions about fares (₹200 base + ₹18/km), DigiLocker safety checks, live tracking, and payments."
    },
    'hi': {
        'greeting': "नमस्ते! मैं सिल्वरबॉट (SilverBot) हूँ, आपका बहुभाषी यात्रा सहायक। आप रेलवे स्टेशन, अस्पताल, एयरपोर्ट, बैंक, किराया, सुरक्षा या लाइव ट्रैकिंग के बारे में पूछ सकते हैं।",
        'railway': "हमारे सत्यापित साथी रेलवे स्टेशन पर बुजुर्गों को सामान संभालने, प्लेटफॉर्म नेविगेशन, व्हीलचेयर सहायता और ट्रेन सीट तक सुरक्षित बैठाने में मदद करते हैं। नीचे क्लिक करके नजदीकी स्टेशन चुनें और बुक करें।",
        'hospital': "हम अस्पताल चेकअप, ओपीडी लाइन, व्हीलचेयर सहायता और दवा लेने के लिए संवेदनशील साथी प्रदान करते हैं। नीचे क्लिक करके नजदीकी अस्पताल चुनें और बुक करें।",
        'airport': "हवाई अड्डे के लिए हमारे साथी घर से डिपार्चर गेट तक सामान, ट्रॉली, टिकट जाँच और एयरलाइन व्हीलचेयर स्टाफ को सुरक्षित हैंडओवर में मदद करते हैं।",
        'bank': "बैंक और सरकारी दफ्तरों में हमारे साथी लाइन में खड़े होने, फॉर्म भरने और सुरक्षित घर वापसी में बुजुर्गों की मदद करते हैं।",
        'market': "बाज़ार, मेडिकल स्टोर या दैनिक कामों के लिए हमारे साथी आराम से चलने और सामान उठाने में पूरी मदद करते हैं।",
        'safety': "हर सिल्वरकेयर साथी डिजिलॉकर (DigiLocker) आधार e-KYC और राज्य पुलिस सत्यापन से प्रमाणित होता है। परिवार कभी भी उनके प्रमाणपत्र देख सकते हैं।",
        'price': "Mappls द्वारा पारदर्शी किराया: पहले 4 किमी के लिए ₹200 बेस किराया, उसके बाद ₹18 प्रति किमी। भुगतान सुरक्षित पहुँचने के बाद UPI, Razorpay या कैश से करें।",
        'tracking': "बुकिंग के बाद परिवार को एक ट्रैकिंग आईडी मिलती है। साथी हर चरण (Assigned, Pickup, In Transit, Safely Reached) अपडेट करते हैं जो लाइव दिखाई देता है।",
        'payment': "भुगतान यात्रा सुरक्षित पूरी होने के बाद होता है — आप UPI QR (GPay, PhonePe, Paytm), Razorpay (कार्ड/नेटबैंकिंग) या कैश से भुगतान कर सकते हैं।",
        'sos': "आपातकाल में ऊपर दिए लाल 'SOS Alert' बटन को दबाएं। इससे सीधे 112 पर कॉल और परिवार को लाइव GPS लोकेशन के साथ SOS SMS भेजा जाता है।",
        'booking': "बुकिंग बहुत आसान है — बुजुर्ग खुद या परिवार के सदस्य 1-क्लिक में नजदीकी जगह और व्हीलचेयर/सामान सहायता चुनकर बुक कर सकते हैं।",
        'default': "मैं रेलवे स्टेशन, अस्पताल, एयरपोर्ट, बैंक या बाज़ार के लिए सत्यापित साथी बुक करने, किराया (₹200 बेस + ₹18/किमी), सुरक्षा और लाइव ट्रैकिंग में मदद कर सकता हूँ।"
    },
    'gu': {
        'greeting': "નમસ્તે! હું સિલ્વરબોટ (SilverBot) છું, તમારો મુસાફરી સહાયક. તમે રેલ્વે સ્ટેશન, હોસ્પિટલ, એરપોર્ટ, બેંક, ભાડું, સુરક્ષા કે લાઈવ ટ્રેકિંગ વિશે પૂછી શકો છો.",
        'railway': "અમારા વેરિફાઇડ સાથીઓ રેલ્વે સ્ટેશન પર વડીલોને સામાન, પ્લેટફોર્મ માર્ગદર્શન, વ્હીલચેર અને ટ્રેનની સીટ સુધી સુરક્ષિત બેસાડવામાં મદદ કરે છે. નીચે ક્લિક કરીને નજીકનું સ્ટેશન પસંદ કરો.",
        'hospital': "હોસ્પિટલ ઓપીડી, લાઈનમાં ઊભા રહેવા, વ્હીલચેર સહાય અને દવા લેવા માટે અમે કાળજી રાખનાર સાથી પૂરા પાડીએ છીએ. નીચે ક્લિક કરીને નજીકની હોસ્પિટલ પસંદ કરો.",
        'airport': "એરપોર્ટ માટે અમારા સાથી ઘરથી ડિપાર્ચર ગેટ સુધી સામાન, ટ્રોલી, ટિકિટ તપાસ અને એરલાઈન વ્હીલચેર સ્ટાફને સુરક્ષિત સોંપણીમાં મદદ કરે છે.",
        'bank': "બેંક અને સરકારી કચેરીઓમાં ફોર્મ ભરવા, લાઈનમાં મદદ અને સુરક્ષિત ઘરે પાછા લાવવા માટે અમારા સાથી સાથે રહે છે.",
        'market': "બજાર, મેડિકલ સ્ટોર કે રોજિંદા કામ માટે અમારા સાથી શાંતિથી ચાલવામાં અને સામાન ઊંચકવામાં મદદ કરે છે.",
        'safety': "દરેક સિલ્વરકેર સાથી DigiLocker આધાર e-KYC અને પોલીસ ક્લિયરન્સ સર્ટિફિકેટ દ્વારા ચકાસાયેલ છે. પરિવાર ગમે ત્યારે તેમના પ્રમાણપત્ર જોઈ શકે છે.",
        'price': "Mappls મુજબ પારદર્શક ભાડું: પ્રથમ 4 કિમી માટે ₹200 બેઝ ભાડું, ત્યારબાદ ₹18 પ્રતિ કિમી. મુસાફરી પૂર્ણ થયા પછી UPI QR, Razorpay અથવા કેશથી ચૂકવણી કરો.",
        'tracking': "બુકિંગ પછી તમને ટ્રેકિંગ કોડ મળે છે. સાથી દરેક તબક્કો (Assigned, Pickup, In Transit, Safely Reached) અપડેટ કરે છે જે પરિવારને લાઈવ દેખાય છે.",
        'payment': "સુરક્ષિત પહોંચ્યા પછી જ પેમેન્ટ કરવાનું રહે છે — UPI QR (GPay, PhonePe, Paytm), Razorpay (કાર્ડ/નેટબેંકિંગ) અથવા રોકડ (Cash) ઉપલબ્ધ છે.",
        'sos': "કટોકટીમાં ઉપર આપેલું લાલ 'SOS Alert' બટન દબાવો. તેનાથી સીધો 112 કોલ અને પરિવારને લાઈવ GPS લોકેશન સાથે SOS SMS મોકલાય છે.",
        'booking': "વડીલો પોતે અથવા પરિવારના સભ્યો 1-ક્લિકમાં નજીકનું સ્થળ અને વ્હીલચેર/સામાન મદદ પસંદ કરીને બુક કરી શકે છે.",
        'default': "હું રેલ્વે સ્ટેશન, હોસ્પિટલ, એરપોર્ટ, બેંક કે બજાર માટે સાથી બુક કરવામાં, ભાડું (₹200 બેઝ + ₹18/કિમી), DigiLocker સુરક્ષા અને લાઈવ ટ્રેકિંગમાં મદદ કરું છું."
    },
    'mr': {
        'greeting': "नमस्कार! मी सिल्व्हरबॉट (SilverBot) आहे. तुम्ही रेल्वे स्थानक, हॉस्पिटल, विमानतळ, बँक, भाडे, सुरक्षितता किंवा लाइव्ह ट्रॅकिंगबद्दल विचारू शकता.",
        'railway': "आमचे पडताळणी केलेले सहकारी रेल्वे स्थानकावर सामान व्यवस्थापन, प्लॅटफॉर्म मार्गदर्शन, व्हीलचेअर आणि ट्रेनच्या डब्यापर्यंत मदत करतात.",
        'hospital': "हॉस्पिटल तपासणी, रांगेत थांबणे, व्हीलचेअर आणि औषधे घेण्यासाठी आम्ही काळजीवाहू सहकारी देतो.",
        'airport': "विमानतळावर घरापासून डिपार्चर गेटपर्यंत सामान, ट्रॉली आणि एअरलाइन व्हीलचेअर स्टाफकडे सुरक्षित सुपूर्द करण्यात आमचे सहकारी मदत करतात.",
        'bank': "बँक आणि सरकारी कार्यालयांमध्ये फॉर्म भरणे, रांग आणि सुरक्षित प्रवासासाठी आमचे सहकारी मदत करतात.",
        'market': "बाजार किंवा दैनंदिन खरेदीसाठी आमचे सहकारी शांतपणे चालायला आणि सामान उचलायला मदत करतात.",
        'safety': "प्रत्येक सहकारी DigiLocker आधार e-KYC आणि पोलीस पडताळणी प्रमाणपत्राद्वारे तपासलेला आहे.",
        'price': "Mappls नुसार पारदर्शक दर: पहिल्या 4 किमी साठी ₹200 बेस भाडे, नंतर ₹18 प्रति किमी. प्रवास सुरक्षित पूर्ण झाल्यावर UPI, Razorpay किंवा रोख पेमेंट करा.",
        'tracking': "बुकिंगनंतर कुटुंबाला लाइव्ह ट्रॅकिंग कोड मिळतो, ज्यावर प्रवासाचा प्रत्येक टप्पा रिअल-टाइम दिसतो.",
        'payment': "प्रवास पूर्ण झाल्यावर UPI QR, Razorpay (कार्ड/नेटबँकिंग) किंवा रोख रकमेद्वारे सुरक्षित पेमेंट करता येते.",
        'sos': "आपत्कालीन परिस्थितीत वरील लाल 'SOS Alert' बटण दाबा — लगेच 112 कॉल आणि कुटुंबाला लाइव्ह GPS SMS जातो.",
        'booking': "ज्येष्ठ नागरिक स्वतः किंवा कुटुंबीय 1-क्लिकमध्ये जवळचे ठिकाण आणि व्हीलचेअर/सामान मदत निवडून बुक करू शकतात.",
        'default': "मी रेल्वे, हॉस्पिटल, विमानतळ, बँक किंवा बाजारासाठी सहकारी बुक करण्यात तसेच दर (₹200 बेस + ₹18/किमी) आणि सुरक्षिततेबद्दल मदत करू शकतो."
    },
    'bn': {
        'greeting': "নমস্কার! আমি সিলভারবট (SilverBot)। রেলওয়ে স্টেশন, হাসপাতাল, এয়ারপোর্ট, ব্যাংক, ভাড়া, নিরাপত্তা বা লাইভ ট্র্যাকিং সম্পর্কে আমাকে জিজ্ঞাসা করুন।",
        'railway': "আমাদের ভেরিফাইড সঙ্গীরা রেলওয়ে স্টেশনে লাগেজ, প্ল্যাটফর্ম নেভিগেশন, হুইলচেয়ার এবং ট্রেনের সিটে উঠতে সাহায্য করেন।",
        'hospital': "হাসপাতাল চেকআপ, ডাক্তারের লাইন, হুইলচেয়ার এবং ওষুধ সংগ্রহের জন্য আমরা যত্নশীল সঙ্গী প্রদান করি।",
        'airport': "এয়ারপোর্টে বাড়ি থেকে ডিপারচার গেট পর্যন্ত লাগেজ, ট্রলি ও এয়ারলাইন হুইলচেয়ার স্টাফের কাছে নিরাপদে হস্তান্তরে আমাদের সঙ্গীরা সাহায্য করেন।",
        'bank': "ব্যাংক ও সরকারি অফিসে ফর্ম পূরণ, লাইনে দাঁড়ানো এবং নিরাপদে বাড়ি ফেরার জন্য আমাদের সঙ্গীরা পাশে থাকেন।",
        'market': "বাজার বা দৈনন্দিন কাজের জন্য আমাদের সঙ্গীরা শান্তভাবে হাঁটা ও ব্যাগ বহনে সাহায্য করেন।",
        'safety': "প্রতিটি সঙ্গী DigiLocker আধার e-KYC এবং পুলিশ ক্লিয়ারেন্স সার্টিফিকেট দ্বারা যাচাইকৃত।",
        'price': "Mappls অনুযায়ী স্বচ্ছ ভাড়া: প্রথম ৪ কিমির জন্য ₹২০০ বেস ভাড়া, তারপর প্রতি কিমি ₹১৮। নিরাপদে পৌঁছানোর পর UPI, Razorpay বা ক্যাশে পেমেন্ট করুন।",
        'tracking': "বুকিংয়ের পর পরিবার একটি ট্র্যাকিং কোড পায় এবং প্রতিটি ধাপ লাইভ দেখতে পারে।",
        'payment': "ভ্রমণ নিরাপদে শেষ হওয়ার পর UPI QR, Razorpay বা ক্যাশ হ্যান্ডওভারের মাধ্যমে পেমেন্ট করা যায়।",
        'sos': "জরুরি অবস্থায় উপরের লাল 'SOS Alert' বোতামে ক্লিক করুন — সাথে সাথে 112 কল এবং লাইভ GPS সহ পরিবারের কাছে SMS পাঠানো হয়।",
        'booking': "প্রবীণরা নিজে বা পরিবারের সদস্যরা ১-ক্লিকে কাছাকাছি স্থান নির্বাচন করে বুক করতে পারেন।",
        'default': "রেলওয়ে স্টেশন, হাসপাতাল, এয়ারপোর্ট, ব্যাংক, ভাড়া (₹২০০ বেস + ₹১৮/কিমি) বা নিরাপত্তা সম্পর্কে যেকোনো প্রশ্ন করুন।"
    },
    'ta': {
        'greeting': "வணக்கம்! நான் சில்வர்பாட் (SilverBot). ரயில் நிலையம், மருத்துவமனை, விமான நிலையம், வங்கி, கட்டணம், பாதுகாப்பு அல்லது நேரலை கண்காணிப்பு பற்றி கேளுங்கள்.",
        'railway': "ரயில் நிலையங்களில் லக்கேஜ், பிளாட்பார்ம் வழிநடத்துதல், சக்கர நாற்காலி மற்றும் ரயிலில் ஏற எங்கள் சரிபார்க்கப்பட்ட தோழர்கள் உதவுகிறார்கள்.",
        'hospital': "மருத்துவமனை பரிசோதனை, வரிசை, சக்கர நாற்காலி மற்றும் மருந்து வாங்க கனிவான தோழர்களை வழங்குகிறோம்.",
        'airport': "விமான நிலையத்திற்கு வீட்டிலிருந்து புறப்பாடு வாயில் வரை லக்கேஜ் மற்றும் ஏர்லைன் சக்கர நாற்காலி ஊழியர்களிடம் ஒப்படைக்க எங்கள் தோழர்கள் உதவுகிறார்கள்.",
        'bank': "வங்கி மற்றும் அரசு அலுவலகங்களில் படிவ உதவி மற்றும் வரிசையில் நிற்க எங்கள் தோழர்கள் துணை நிற்கிறார்கள்.",
        'market': "சந்தை அல்லது தினசரி தேவைகளுக்கு எங்கள் தோழர்கள் பாதுகாப்பாக உடன் வருகிறார்கள்.",
        'safety': "ஒவ்வொரு தோழரும் DigiLocker ஆதார் e-KYC மற்றும் காவல்துறை சான்றிதழ் மூலம் சரிபார்க்கப்பட்டவர்கள்.",
        'price': "Mappls வெளிப்படையான கட்டணம்: முதல் 4 கி.மீக்கு ₹200 அடிப்படை கட்டணம், பிறகு கி.மீக்கு ₹18. பயணம் முடிந்த பிறகே UPI, Razorpay அல்லது பணமாக செலுத்தலாம்.",
        'tracking': "முன்பதிவு செய்த பிறகு குடும்பத்தினர் நேரலை கண்காணிப்பு மூலம் ஒவ்வொரு நிலையையும் பார்க்கலாம்.",
        'payment': "பாதுகாப்பாக சென்றடைந்த பிறகு UPI QR, Razorpay அல்லது நேரடி பணம் மூலம் செலுத்தலாம்.",
        'sos': "அவசர நிலையில் மேலே உள்ள சிவப்பு 'SOS Alert' பொத்தானை அழுத்தவும் — உடனே 112 அழைப்பு மற்றும் GPS SMS குடும்பத்திற்கு செல்லும்.",
        'booking': "மூத்த குடிமக்கள் அல்லது குடும்பத்தினர் 1-கிளிக்கில் அருகிலுள்ள இடத்தைத் தேர்ந்தெடுத்து முன்பதிவு செய்யலாம்.",
        'default': "ரயில் நிலையம், மருத்துவமனை, விமான நிலையம், வங்கி, கட்டணம் (₹200 + ₹18/கி.மீ) அல்லது பாதுகாப்பு பற்றி என்னிடம் கேளுங்கள்."
    },
    'te': {
        'greeting': "నమస్కారం! నేను సిల్వర్‌బాట్ (SilverBot). రైల్వే స్టేషన్, ఆసుపత్రి, విమానాశ్రయం, బ్యాంకు, ఛార్జీలు, భద్రత లేదా లైవ్ ట్రాకింగ్ గురించి అడగండి.",
        'railway': "రైల్వే స్టేషన్లలో లగేజీ, ప్లాట్‌ఫారమ్ మార్గదర్శకత్వం, వీల్‌చైర్ మరియు రైలు ఎక్కడానికి మా వెరిఫైడ్ సహచరులు సహాయం చేస్తారు.",
        'hospital': "హాస్పిటల్ చెకప్‌లు, క్యూ, వీల్‌చైర్ సహాయం మరియు మందులు తీసుకోవడంలో మా సహచరులు అండగా ఉంటారు.",
        'airport': "విమానాశ్రయానికి ఇంటి నుండి డిపార్చర్ గేట్ వరకు లగేజీ మరియు ఎయిర్‌లైన్ వీల్‌చైర్ సిబ్బందికి సురక్షితంగా అప్పగించడంలో సహాయం చేస్తాము.",
        'bank': "బ్యాంకులు మరియు ప్రభుత్వ కార్యాలయాలలో ఫారమ్ సహాయం మరియు క్యూలలో మా సహచరులు తోడుంటారు.",
        'market': "మార్కెట్ లేదా రోజువారీ పనుల కోసం మా సహచరులు సురక్షితంగా తోడుగా వస్తారు.",
        'safety': "ప్రతి సహచరుడు DigiLocker ఆధార్ e-KYC మరియు పోలీస్ క్లియరెన్స్ సర్టిఫికేట్ ద్వారా ధృవీకరించబడినవారు.",
        'price': "Mappls పారదర్శక ధర: మొదటి 4 కి.మీలకు ₹200 బేస్ ఛార్జీ, ఆపై కి.మీకు ₹18. సురక్షితంగా చేరుకున్న తర్వాతే UPI, Razorpay లేదా నగదు ద్వారా చెల్లించండి.",
        'tracking': "బుకింగ్ తర్వాత కుటుంబానికి ట్రాకింగ్ ఐడీ లభిస్తుంది, ప్రయాణ స్థితిని లైవ్‌లో చూడవచ్చు.",
        'payment': "ప్రయాణం సురక్షితంగా పూర్తయిన తర్వాత UPI QR, Razorpay లేదా నగదు ద్వారా చెల్లించవచ్చు.",
        'sos': "అత్యవసర పరిస్థితిలో పైనున్న ఎరుపు 'SOS Alert' బటన్ నొక్కండి — వెంటనే 112 కాల్ మరియు లైవ్ GPS SMS కుటుంబానికి వెళ్తుంది.",
        'booking': "సీనియర్ సిటిజన్లు లేదా కుటుంబ సభ్యులు 1-క్లిక్‌తో సమీప ప్రదేశాన్ని ఎంచుకుని బుక్ చేసుకోవచ్చు.",
        'default': "రైల్వే స్టేషన్, ఆసుపత్రి, విమానాశ్రయం, బ్యాంకు, ధరలు (₹200 + ₹18/కి.మీ) లేదా భద్రత గురించి అడగండి."
    }
}

def translate_with_bhashini(text, source_lang, target_lang):
    """
    Calls MeitY Bhashini Dhruva / ULCA Inference Pipeline API for NMT (Translation).
    Falls back gracefully if credentials are not configured.
    """
    if not (BHASHINI_USER_ID and BHASHINI_API_KEY and BHASHINI_PIPELINE_ID):
        return None

    try:
        payload = {
            "pipelineTasks": [
                {
                    "taskType": "translation",
                    "config": {
                        "language": {
                            "sourceLanguage": source_lang,
                            "targetLanguage": target_lang
                        }
                    }
                }
            ],
            "inputData": {
                "input": [{"source": text}]
            }
        }

        req = urllib.request.Request(
            BHASHINI_PIPELINE_URL,
            data=json.dumps(payload).encode('utf-8'),
            headers={
                "Content-Type": "application/json",
                "userID": BHASHINI_USER_ID,
                "ulcaApiKey": BHASHINI_API_KEY,
                "pipelineId": BHASHINI_PIPELINE_ID
            }
        )

        with urllib.request.urlopen(req, timeout=5) as response:
            res_data = json.loads(response.read().decode('utf-8'))
            return res_data['pipelineResponse'][0]['output'][0]['target']
    except Exception as e:
        print(f"Bhashini API call notice: {e}")
        return None


def _has_any(msg_lower, keywords, word_boundary=False):
    for k in keywords:
        if word_boundary:
            if re.search(r'\b' + re.escape(k) + r'\b', msg_lower):
                return True
        else:
            if k in msg_lower:
                return True
    return False


def process_bhashini_chat(message, language='en'):
    """
    Processes chat message in chosen Indian language using Bhashini pipeline or native multilingual engine.
    Supports English, Hindi, Gujarati, Marathi, Bengali, Tamil, and Telugu keywords.
    """
    lang = (language or 'en').strip().lower()
    if lang not in SUPPORTED_LANGUAGES:
        lang = 'en'

    msg_lower = (message or '').strip().lower()

    # Determine intent (ordered from specific to general)
    intent = 'default'
    if not msg_lower:
        intent = 'greeting'
    elif _has_any(msg_lower, ['sos', 'emergency', '112', 'helpline', 'आपातकाल', 'કટોકટી', 'आपत्कालीन', 'জরুরি', 'அவசர', 'అత్యవసర']):
        intent = 'sos'
    elif _has_any(msg_lower, [
        'railway', 'train', 'station', 'platform', 'coach',
        'रेल', 'ट्रेन', 'स्टेशन', 'રેલ્વે', 'ટ્રેન', 'સ્ટેશન',
        'ரயில்', 'రైలు', 'রেল'
    ]):
        intent = 'railway'
    elif _has_any(msg_lower, [
        'hospital', 'doctor', 'clinic', 'opd', 'pharmacy', 'medicine', 'checkup', 'medical',
        'अस्पताल', 'डॉक्टर', 'दवा', 'હોસ્પિટલ', 'ડોક્ટર', 'દવા', 'रुग्णालय',
        'హాస్పిటల్', 'ఆసుపత్రి', 'மருத்துவமனை', 'হাসপাতাল'
    ]):
        intent = 'hospital'
    elif _has_any(msg_lower, [
        'airport', 'flight', 'terminal', 'boarding',
        'हवाई', 'विमान', 'एयरपोर्ट', 'એરપોર્ટ', 'ફ્લાઇટ',
        'விமானம்', 'విమానం', 'বিমান'
    ]):
        intent = 'airport'
    elif _has_any(msg_lower, [
        'bank', 'govt', 'government', 'office', 'pension', 'paperwork', 'form',
        'बैंक', 'सरकारी', 'બેંક', 'સરકારી', 'बँक', 'ব্যাংক', 'வங்கி', 'బ్యాంకు'
    ]):
        intent = 'bank'
    elif _has_any(msg_lower, [
        'market', 'bazaar', 'grocery', 'shop', 'temple', 'mandir', 'errand',
        'बाज़ार', 'बाजार', 'બજાર', 'મંદિર', 'বাজার', 'சந்தை', 'మార్కెట్'
    ]):
        intent = 'market'
    elif _has_any(msg_lower, [
        'safe', 'safety', 'verify', 'verified', 'police', 'trust', 'digilocker', 'aadhaar', 'aadhar', 'badge', 'background', 'kyc',
        'सुरक्षा', 'सत्यापित', 'पुलिस', 'સુરક્ષા', 'પોલીસ', 'સુરક્ષિત', 'सुरक्षितता', 'போலீஸ்', 'రక్షణ', 'নিরাপত্তা'
    ]):
        intent = 'safety'
    elif _has_any(msg_lower, [
        'price', 'cost', 'fare', 'rate', 'charge', 'charges', 'rupee', 'km', 'money', 'how much', 'kitna', 'bhada',
        'पैसा', 'किराया', 'दाम', 'ભાડું', 'કિંમત', 'પૈસા', 'भाडे', 'दर', 'రూపాయలు', 'ధర', 'கட்டணம்', 'টাকা', 'ভাড়া'
    ]):
        intent = 'price'
    elif _has_any(msg_lower, [
        'track', 'tracking', 'live', 'milestone', 'location', 'gps', 'status', 'where',
        'ट्रैक', 'लाइव', 'ટ્રેકિંગ', 'લાઈવ', 'ট্র্যাকিং', 'கண்காணிப்பு', 'ట్రాకింగ్'
    ]):
        intent = 'tracking'
    elif _has_any(msg_lower, [
        'pay', 'payment', 'upi', 'gpay', 'phonepe', 'paytm', 'razorpay', 'cash', 'card', 'qr', 'netbanking',
        'भुगतान', 'पेमेंट', 'ચૂકવણી', 'પેમેન્ટ', 'पेमेंट', 'পেমেন্ট', 'பணம்', 'చెల్లింపు'
    ]):
        intent = 'payment'
    elif _has_any(msg_lower, [
        'book', 'booking', 'schedule', 'companion', 'wheelchair', 'luggage', 'help my', 'parents',
        'बुक', 'साथी', 'બુક', 'સાથી', 'बुक', 'বুক', 'முன்பதிவு', 'బుక్'
    ]):
        intent = 'booking'
    elif _has_any(msg_lower, ['hi', 'hello', 'hey', 'hii', 'namaste', 'namaskar', 'good morning', 'good afternoon', 'good evening'], word_boundary=True) or _has_any(msg_lower, ['नमस्ते', 'નમસ્તે', 'नमस्कार', 'নমস্কার', 'வணக்கம்', 'నమస్కారం']):
        intent = 'greeting'

    # Check if live Bhashini API can translate
    live_translation = None
    if BHASHINI_API_KEY and lang != 'en':
        base_en_reply = MULTILINGUAL_KNOWLEDGE_BASE['en'].get(intent, MULTILINGUAL_KNOWLEDGE_BASE['en']['default'])
        live_translation = translate_with_bhashini(base_en_reply, 'en', lang)

    if live_translation:
        reply = live_translation
    else:
        lang_dict = MULTILINGUAL_KNOWLEDGE_BASE.get(lang, MULTILINGUAL_KNOWLEDGE_BASE['en'])
        reply = lang_dict.get(intent, lang_dict['default'])

    # Smart contextual action buttons
    action_route = None
    action_type = None
    action_asst = None
    action_label = None

    if intent == 'railway':
        action_route = 'book'
        action_type = 'Railway Station'
        action_asst = 'Luggage Support, Wheelchair Assistance, Ticket Guidance'
        action_label = 'Book for Railway Station'
    elif intent == 'hospital':
        action_route = 'book'
        action_type = 'Hospital'
        action_asst = 'Wheelchair Assistance, Walking Support'
        action_label = 'Book for Hospital'
    elif intent == 'airport':
        action_route = 'book'
        action_type = 'Airport'
        action_asst = 'Luggage Support, Wheelchair Assistance'
        action_label = 'Book for Airport'
    elif intent == 'bank':
        action_route = 'book'
        action_type = 'Bank'
        action_asst = 'Ticket Guidance, Walking Support'
        action_label = 'Book for Bank / Office'
    elif intent == 'market':
        action_route = 'book'
        action_type = 'Market'
        action_asst = 'Walking Support, Luggage Support'
        action_label = 'Book for Market Visit'
    elif intent == 'booking' or intent == 'price':
        action_route = 'book'
        action_label = 'Open Booking Portal'
    elif intent == 'safety':
        action_route = 'companions_list'
        action_label = 'View Verified Companions'
    elif intent == 'tracking':
        action_route = 'track'
        action_label = 'Track Live Trip'

    return {
        'reply': reply,
        'intent': intent,
        'language': lang,
        'language_name': SUPPORTED_LANGUAGES[lang]['name'],
        'action_route': action_route,
        'action_type': action_type,
        'action_asst': action_asst,
        'action_label': action_label
    }
