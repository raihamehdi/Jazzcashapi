# payments/views.py
import hmac
import hashlib
from datetime import datetime
from django.conf import settings
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse

def generate_secure_hash(data):
    """Generates an alpha-sorted secure HMAC string using your integrity salt."""
    sorted_keys = sorted(data.keys())
    string_to_hash = settings.JAZZCASH_INTEGRITY_SALT
    for key in sorted_keys:
        if data[key] != "" and key != "pp_SecureHash":
            string_to_hash += f"&{data[key]}"
            
    key = bytes(settings.JAZZCASH_INTEGRITY_SALT, 'utf-8')
    message = bytes(string_to_hash, 'utf-8')
    return hmac.new(key, message, hashlib.sha256).hexdigest().upper()

def initiate_payment(request):
    """Prepares payload metadata and sends the client to the checkout form."""
    current_time = datetime.now()
    txn_date_str = current_time.strftime('%Y%m%d%H%M%S')
    
    payload = {
        "pp_Version": "1.1",
        "pp_TxnType": "MWALLET",
        "pp_Language": "EN",
        "pp_MerchantID": settings.JAZZCASH_MERCHANT_ID,
        "pp_Password": settings.JAZZCASH_PASSWORD,
        "pp_TxnRefNo": f"TXN{txn_date_str}",
        "pp_Amount": "10000",  # 100.00 PKR
        "pp_TxnCurrency": "PKR",
        "pp_TxnDateTime": txn_date_str,
        "pp_BillReference": "bill123",
        "pp_Description": "Boilerplate Test Transaction",
        "pp_ReturnURL": settings.JAZZCASH_RETURN_URL,
    }
    
    payload["pp_SecureHash"] = generate_secure_hash(payload)
    payload["api_url"] = settings.JAZZCASH_API_URL
    
    return render(request, "payments/checkout.html", {"payload": payload})

@csrf_exempt
def mock_jazzcash_gateway(request):
    """Simulates the JazzCash Secure Web Portal interface locally."""
    if request.method == "POST":
        incoming_data = request.POST.dict()
        return render(request, "payments/mock_portal.html", {"incoming_data": incoming_data})
    return HttpResponse("Gateway requires POST delivery method.", status=400)

@csrf_exempt
def payment_callback(request):
    """Receives returning response payload updates directly from JazzCash endpoints."""
    if request.method == "POST":
        response_data = request.POST.dict()
        response_code = response_data.get("pp_ResponseCode")
        response_message = response_data.get("pp_ResponseMessage")
        
        if response_code == "000":
            return HttpResponse(f"<h1>Payment Status: Success!</h1><p>Message: {response_message}</p>")
        else:
            return HttpResponse(f"<h1>Payment Status: Failed</h1><p>Reason: {response_message}</p>")
            
    return HttpResponse("Invalid request method applied.", status=400)