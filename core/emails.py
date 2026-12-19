from html import escape
from django.conf import settings
from django.utils.timezone import localtime


def render_email(title, body, *, user=None, code=None, purpose=None, booking=None):
    base = settings.PUBLIC_URL or "http://127.0.0.1:8000"
    name = (user.first_name.strip() or user.username) if user else ""
    if name.islower():
        name = name.capitalize()
    greeting = f"Hello {name}," if name else "Hello,"
    heading, label, route = title, "Open Stagepass", "login"
    details = []
    if title == "Welcome":
        heading, label, route = "Welcome to Stagepass!", "Explore Events", "events"
        body = ("Your email has been successfully verified, and your account is now ready.\n\n"
                "Discover exciting events, explore new experiences, and book your favourite shows effortlessly.")
    elif code:
        heading = "Reset your password" if purpose == "reset" else "Verify your email"
        body = ("We received a request to reset your Stagepass password. Enter this code on the reset page to choose a new password." if purpose == "reset"
                else "Enter this code on Stagepass to finish creating your account.")
        label = None
    elif booking:
        label, route = "View my bookings", "bookings"
        body = ("Your booking has been cancelled." if title == "Booking cancelled"
                else "Your booking is confirmed. Show your QR ticket at the entrance.")
        details = [("Event", booking.event.title),
                   ("When", localtime(booking.event.starts).strftime("%d %b %Y, %H:%M IST")),
                   ("Venue", booking.event.venue), ("Tickets", booking.quantity),
                   ("Booking total", f"INR {booking.total}"), ("Booking ID", booking.pk)]
    elif title == "Password changed":
        heading = "Password reset successful"
        body = "Your Stagepass password has been updated. You can now sign in with your new password."
        label, route = "Sign in to Stagepass", "login"
    text = [greeting, heading, body]
    panel = ""
    if code:
        note = "This code expires in 10 minutes. Never share it. If you didn’t request it, ignore this email."
        if purpose == "reset":
            note = "This code expires in 10 minutes. Never share it with anyone. If you didn’t request a reset, ignore this email. Your password is unchanged."
        text.extend([code, note])
        panel = f'<div style="background:#fff1e9;padding:20px 4px;text-align:center;border-radius:12px;font:bold 32px monospace;letter-spacing:5px;color:#191921">{escape(code)}</div><p>{note}</p>'
    if details:
        panel = '<div style="border:1px dashed #cfc7bf;border-radius:12px;padding:16px">'
        for key, val in details:
            text.append(f"{key}: {val}")
            panel += f'<div style="font-size:12px;color:#686471">{key}</div><div style="word-break:break-word;margin-bottom:9px"><b>{escape(str(val))}</b></div>'
        panel += '</div>'
    if label:
        url = f"{base}/#{route}"
        text.append(f"{label} — {url}")
        panel += f'<p style="margin:24px 0"><a href="{escape(url)}" style="display:inline-block;padding:13px 22px;background:#ff7043;color:#191921;font-weight:bold;text-decoration:none;border-radius:9px">{label} &#8594;</a></p>'
    if title == "Password changed":
        warning = "If you didn’t make this change, reset your password immediately and contact Stagepass support."
        text.append(warning)
        panel += f'<div style="padding:16px;background:#fff1e9;border-left:3px solid #f15028;border-radius:6px;font-size:15px"><b>Didn’t reset your password?</b><br>{warning}</div>'
    if title == "Welcome":
        closing = "We’re excited to have you with us!"
        text.append(closing)
        panel += f"<p>{closing}</p>"
    text.append("Warm regards,\nTeam Stagepass\nMoments worth experiencing.")
    paragraphs = "".join(f"<p>{escape(line)}</p>" for line in body.split("\n\n"))
    html = f"""<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;background:#faf9f6;font:16px/1.55 Arial,sans-serif;color:#191921">
<div style="padding:20px 10px"><table role="presentation" width="100%" cellspacing="0" cellpadding="0" align="center" style="max-width:540px;background:white;border:1px solid #ebe6de;border-radius:18px">
<tr><td style="background:#191921;border-radius:18px 18px 0 0;padding:20px 24px;font:bold 23px Arial;color:white"><img src="{escape(base)}/static/stagepass.png" alt="" width="42" height="42" style="vertical-align:middle;border:0"> Stagepass</td></tr>
<tr><td style="padding:26px 24px;font:16px/1.55 Arial,sans-serif;color:#292733">
{escape(greeting)}<h1 style="font-size:26px;line-height:1.2;margin:12px 0">{escape(heading)}</h1>
{paragraphs}{panel}<p style="margin:24px 0 0">Warm regards,<br><b>Team Stagepass</b><br><i style="font-size:14px;color:#625f68">Moments worth experiencing.</i></p></td></tr>
<tr><td style="border-top:1px dashed #ded9d3;padding:16px 24px;font:13px Arial;color:#625f68">Need help? <a style="color:#a93714" href="{escape(base)}/#contact">Contact Stagepass</a></td></tr>
</table></div></body></html>"""
    return "\n\n".join(text), html
