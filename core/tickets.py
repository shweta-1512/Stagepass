from io import BytesIO
import qrcode
from django.conf import settings
from django.core.signing import Signer,BadSignature
from django.http import HttpResponse,Http404
from django.shortcuts import get_object_or_404
from django.utils.timezone import now,localtime
from django.utils.html import format_html
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from rest_framework.decorators import api_view
from drf_spectacular.utils import extend_schema,OpenApiTypes
from .models import Booking

signer=Signer(salt="ticket-v1",sep=".")
def validate(request,token):
    try:pk=signer.unsign(token)
    except BadSignature:raise Http404
    b=get_object_or_404(Booking,pk=pk)
    state="Cancelled" if b.cancelled else "Event started" if b.event.starts<=now() else "Valid reservation"
    return HttpResponse(format_html('<meta name="viewport" content="width=device-width"><main style="font:20px Arial;margin:10%;color:#21192c"><b>Stagepass</b><h1>{}</h1><h2>{}</h2><p>{} tickets</p><p>{}</p></main>',state,b.event.title,b.quantity,localtime(b.event.starts).strftime("%d %b %Y %H:%M IST")),headers={"Cache-Control":"no-store"})

@extend_schema(responses={(200,"application/pdf"):OpenApiTypes.BINARY,(200,"image/png"):OpenApiTypes.BINARY})
@api_view(["GET"])
def download(request,pk,kind):
    rows=Booking.objects if request.user.is_staff else Booking.objects.filter(user=request.user)
    b=get_object_or_404(rows,pk=pk,cancelled=False)
    base=settings.PUBLIC_URL or request.build_absolute_uri("/").rstrip("/")
    url=base+"/verify/"+signer.sign(str(pk))+"/"
    png=BytesIO()
    qrcode.make(url).save(png,format="PNG")
    headers={"Cache-Control":"private, no-store"}
    if kind=="qr":return HttpResponse(png.getvalue(),content_type="image/png",headers=headers)
    if kind!="pdf":raise Http404
    stream=BytesIO()
    c=Canvas(stream,pagesize=(480,680))
    c.setTitle("Stagepass ticket")
    c.setFillColorRGB(.12,.09,.17)
    c.rect(0,540,480,140,fill=1,stroke=0)
    c.setFillColorRGB(1,.52,.32)
    c.setFont("Helvetica-Bold",19)
    c.drawString(28,633,"STAGEPASS    /    ADMISSION")
    def line(value,y,size):
        font="Helvetica-Bold"
        c.setFont(font,min(size,420*size/max(1,c.stringWidth(value,font,size))))
        c.drawString(28,y,value)
    c.setFillColorRGB(1,1,1)
    line(b.event.title,576,30)
    c.setFillColorRGB(.12,.09,.17)
    for i,value in enumerate([localtime(b.event.starts).strftime("%A, %d %B %Y   %H:%M IST"),b.event.venue,f"{b.quantity} ticket(s)   /   INR {b.total}",str(b.pk)]):
        line(value,498-35*i,16)
    c.setDash(4,5)
    c.line(28,365,452,365)
    c.drawImage(ImageReader(BytesIO(png.getvalue())),105,75,270,270)
    c.setFont("Helvetica",12)
    c.drawCentredString(240,49,"Scan to check reservation status")
    c.showPage()
    c.save()
    headers["Content-Disposition"]=f'attachment; filename="Stagepass-{pk}.pdf"'
    return HttpResponse(stream.getvalue(),content_type="application/pdf",headers=headers)
