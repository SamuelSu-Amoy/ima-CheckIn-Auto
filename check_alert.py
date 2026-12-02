#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查今天是否签到，未签到则发邮件告警（纯标准库）"""
import os, json, smtplib
from datetime import datetime, timezone, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

TZ8 = timezone(timedelta(hours=8))
def today_str():
    return datetime.now(TZ8).strftime("%Y-%m-%d")

def check_history():
    path = "history.jsonl"
    if not os.path.exists(path):
        return False, "history.jsonl 不存在"
    today, last = today_str(), None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                if str(rec.get("time", "")).startswith(today):
                    return True, rec
                last = rec
            except json.JSONDecodeError:
                continue
    return False, last if last else "无任何记录"

def send_mail(subject, body):
    host = os.environ["IMA_SMTP_HOST"]
    port = int(os.environ.get("IMA_SMTP_PORT", "465"))
    user = os.environ["IMA_SMTP_USER"]
    pwd  = os.environ["IMA_SMTP_PASS"]
    to   = os.environ.get("IMA_MAIL_TO") or user
    msg = MIMEMultipart()
    msg["From"] = user
    msg["To"] = to
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain", "utf-8"))
    with smtplib.SMTP_SSL(host, port) as s:
        s.login(user, pwd)
        s.send_message(msg)

if __name__ == "__main__":
    ok, info = check_history()
    today = today_str()
    if ok:
        print(f"[{today}] 今天已签到，无需告警")
    else:
        print(f"[{today}] 今天未签到！最后记录: {info}")
        send_mail(
            f"⚠️ ima 断签告警 - {today}",
            f"今天（{today}）未检测到 ima 签到记录。\n\n"
            f"最后一条记录：\n{json.dumps(info, ensure_ascii=False)}\n\n"
            f"请检查 Actions 是否正常运行：\n"
            f"https://github.com/SamuelSu-Amoy/ima-CheckIn-Auto/actions\n\n"
            f"如凭证失效，请运行「ima 凭证恢复（扫码）」重新授权。"
        )
        print("告警邮件已发送")
