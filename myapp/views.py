import json
import requests
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render
from datetime import datetime
from django.core.mail import send_mail
from django.conf import settings

# ---------------- ডেটা স্টোর ----------------
chart_data = []
latest_data = {"temperature": None, "humidity": None}

# ---------------- অ্যালার্ট সেটিং ----------------
TEMP_LIMIT = 27
alert_sent = False

# ---------------- TELEGRAM CONFIG ----------------
TELEGRAM_TOKEN = "7446821047:AAEqCPLJKHmF6TAP4PsT-EelOh3AVl77uDE"
TELEGRAM_CHAT_ID = "-1003318533843"


# ---------------- TELEGRAM ALERT ----------------
def send_telegram_alert(message):

    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"

    requests.post(url, data={
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message
    })


# ---------------- সেন্সর API ----------------
@csrf_exempt
def sensor_api(request):
    global latest_data, chart_data, alert_sent

    if request.method == "POST":
        data = json.loads(request.body.decode("utf-8"))

        temp = data.get("temperature")
        hum = data.get("humidity")

        # সর্বশেষ ডেটা আপডেট
        latest_data["temperature"] = temp
        latest_data["humidity"] = hum

        # চার্ট হিস্ট্রি যোগ
        chart_data.append({
            "time": datetime.now().strftime("%H:%M:%S"),
            "temperature": temp,
            "humidity": hum
        })

        # সর্বশেষ ২০টি ডেটা রাখুন
        if len(chart_data) > 20:
            chart_data.pop(0)

        # ---------------- ALERT CHECK ----------------
        if temp is not None and temp > TEMP_LIMIT and not alert_sent:

            msg = f"🚨 Temperature Alert!\nCurrent Temp: {temp}°C"

            send_email_alert(msg)
            send_telegram_alert(msg)

            alert_sent = True

        # limit নিচে গেলে reset
        if temp is not None and temp <= TEMP_LIMIT and alert_sent:
            alert_sent = False

        return JsonResponse({"status": "ok"})

    return JsonResponse({"error": "POST only"})


# ---------------- ড্যাশবোর্ড ----------------
def dashboard(request):
    return render(request, "dashboard.html")


# ---------------- চার্ট ডেটা API ----------------
def chart_api(request):
    return JsonResponse(chart_data, safe=False)


# ---------------- ইমেইল অ্যালার্ট ----------------
def send_email_alert(message):

    recipient_list = [
        "basish74@gmail.com",
        "asishbcc24@gmail.com",
         "tamim.hassan.bcc@gmail.com",
    ]

    send_mail(
        subject="🚨 IoT Temperature Alert",
        message=message,
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=recipient_list,
        fail_silently=False,
    )
