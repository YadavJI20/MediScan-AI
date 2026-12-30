from datetime import date, datetime
import re

def parse_expiry(value):
    if not value:
        return None
    s = str(value).strip().replace(".", "/").replace("-", "/")
    parts = s.split("/")
    try:
        if len(parts) == 2:
            month, year = int(parts[0]), int(parts[1])
            if year < 100: year += 2000
            if 1 <= month <= 12:
                # Medicine packs generally mean valid through the end of the expiry month.
                if month == 12:
                    return date(year, 12, 31)
                from datetime import timedelta
                return date(year, month + 1, 1) - timedelta(days=1)
        if len(parts) == 3:
            a,b,c = map(int, parts)
            if c < 100: c += 2000
            if a > 12: day,month,year = a,b,c
            else: month,day,year = a,b,c
            return date(year, month, day)
    except (ValueError, TypeError):
        return None
    return None

def expiry_status(value):
    d = parse_expiry(value)
    if not d:
        return {"status":"unknown","days_left":None,"message":"Expiry date not detected"}
    days = (d - date.today()).days
    if days < 0: status, message = "expired", "Expired"
    elif days <= 30: status, message = "near_expiry", f"Expires in {days} day(s)"
    else: status, message = "valid", f"Valid for {days} more day(s)"
    return {"status":status,"days_left":days,"message":message}

def add_expiry_info(item):
    info = expiry_status(item.get("expiry_date"))
    return {**item, "expiry_status": info["status"], "expiry_days_left": info["days_left"], "expiry_message": info["message"]}
