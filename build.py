# Builds index.html from src.html: injects logo, favicon, service sections and English dictionary.
import json, pathlib, html as H
root = pathlib.Path(__file__).parent
src = (root/"src.html").read_text(encoding="utf-8")
logo = (root/"logo.svg").read_text(encoding="utf-8").strip()
fav = pathlib.Path("/tmp/favicon.txt").read_text().strip() if pathlib.Path("/tmp/favicon.txt").exists() else (root/"favicon.txt").read_text().strip()

CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="12" cy="12" r="9" stroke-opacity=".35"/><path d="m8 12.5 2.6 2.6L16 9.5"/></svg>'
ICONS = {
 "internet":'<svg viewBox="0 0 24 24" fill="none" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c-4 5-4 13 0 18M12 3c4 5 4 13 0 18"/></svg>',
 "infra":'<svg viewBox="0 0 24 24" fill="none" stroke-width="1.8"><path d="M12 6 8 21M12 6l4 15M9.3 16h5.4M10.3 11.5h3.4"/><path d="M8 4.5a6 6 0 0 1 8 0M5.5 2.5a10 10 0 0 1 13 0"/></svg>',
 "cloud":'<svg viewBox="0 0 24 24" fill="none" stroke-width="1.8"><rect x="4" y="3" width="16" height="6" rx="1.5"/><rect x="4" y="11" width="16" height="6" rx="1.5"/><path d="M8 6h.01M8 14h.01M8 21h8"/></svg>',
 "security":'<svg viewBox="0 0 24 24" fill="none" stroke-width="1.8"><path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/></svg>',
}
ICONS["enterprise"]='<svg viewBox="0 0 24 24" fill="none" stroke-width="1.8"><rect x="9" y="2.5" width="6" height="5" rx="1"/><rect x="2.5" y="16.5" width="6" height="5" rx="1"/><rect x="15.5" y="16.5" width="6" height="5" rx="1"/><path d="M12 7.5v4.5M5.5 16.5V12h13v4.5"/></svg>'
EN = {}
SERVICES = [
 dict(id="internet", img="rooftop", alt=("هوائيات اتصال لاسلكي على سطح مبنى","Wireless antennas on a rooftop"),
  title=("حلول الإنترنت","Internet solutions"),
  intro=("اتصال إنترنت مخصّص للأعمال بسرعات مضمونة واتفاقيات مستوى خدمة واضحة، لمكتب واحد أو لعشرات الفروع. وإذا كان الاتصال لديك ضعيفًا أو متقطعًا، نشخّص السبب ونعالجه.",
         "Dedicated business internet with guaranteed speeds and clear service-level agreements, for a single office or dozens of branches. If your connection is slow or unstable, we find the cause and fix it."),
  items=[("دمج خطوط الإنترنت (Bandwidth Bonding)","عدة خطوط تعمل معًا كاتصال واحد أسرع وأكثر ثباتًا","Bandwidth bonding","Several lines combined into one faster, more stable connection"),
         ("موازنة الأحمال (Load Balancing)","توزيع حركة البيانات بحيث لا يتعطّل أي جهاز","Load balancing","Traffic distributed so no single device is overloaded"),
         ("موجّهات الجيلين الثالث والرابع (3G/4G)","اتصال بالإنترنت في أي موقع تتوفر فيه تغطية خلوية","3G / 4G routers","Internet access anywhere with cellular coverage"),
         ("نقاط الواي فاي العامة وللمؤسسات","الفنادق والمراكز التجارية والمطارات والمكاتب","Public & enterprise Wi-Fi hotspots","Hotels, shopping malls, airports and offices")],
  cta="quote"),
 dict(id="enterprise", img="dish", alt=("هوائي اتصال لاسلكي","Wireless antenna"),
  title=("الشبكات المؤسسية والتنقل اللاسلكي","Enterprise networking & WLAN mobility"),
  intro=("شبكات سلكية ولاسلكية ذكية لمقرّات العمل، تُدار مركزيًا وتمنح موظفيك وزوّارك اتصالًا آمنًا وسلسًا أينما تحركوا داخل المنشأة.",
         "Smart wired and wireless networks for your workplace, centrally managed to give staff and visitors secure, seamless connectivity wherever they move on site."),
  items=[("الشبكات المحلية (LAN)","تصميم شبكات المكاتب والمباني وتركيبها بأداء عالٍ","LAN solutions","High-performance networks designed and installed for offices and buildings"),
         ("الشبكات اللاسلكية والتنقل (WLAN & Mobility)","تغطية واي فاي شاملة مع تنقل سلس بين نقاط الوصول","WLAN & mobility","Full Wi-Fi coverage with seamless roaming between access points"),
         ("الشبكات المعرّفة بالبرمجيات (SD-Access و SD-WAN)","إدارة مركزية وسياسات أمان موحّدة لجميع الفروع","SD-Access & SD-WAN","Central management and unified security policies across all branches"),
         ("حلول Cisco Meraki","شبكات مُدارة سحابيًا تسهّل الإدارة وتمنحك رؤية كاملة وأمانًا قابلًا للتوسّع","Cisco Meraki solutions","Cloud-managed networking that simplifies management with full visibility and scalable security"),
         ("البنية التحتية السلبية (Passive Infrastructure)","الكابلات والخزائن ولوحات التوزيع وفق المعايير","Passive infrastructure","Cabling, racks and patch panels built to standard")],
  cta="quote"),
 dict(id="infra", img="tower-tech", alt=("فنيون يعملون على برج اتصالات","Technicians working on a telecom tower"),
  title=("الشبكات والبنية التحتية وأبراج الاتصالات","Networks, infrastructure & telecom towers"),
  intro=("روابط لاسلكية بين المواقع وبنية تحتية متكاملة للشبكات، من التمديدات داخل المباني إلى أبراج الاتصالات واختبارات التغطية.",
         "Wireless links between sites and complete network infrastructure, from in-building cabling to telecom towers and coverage testing."),
  items=[("ربط نقطة إلى نقطة (PTP)","رابط خاص ومؤمّن بين موقعين","Point-to-point (PTP)","A private, secure link between two sites"),
         ("ربط نقطة إلى عدة نقاط (PMP)","ربط عدة مواقع حيث يتعذّر تمديد الكابلات","Point-to-multipoint (PMP)","Connect multiple sites where cabling is not possible"),
         ("شبكات Mesh للمدن","تغطية للمدن ووسائل النقل العام والبلديات","Metro mesh networks","Coverage for cities, public transport and municipalities"),
         ("إنشاء أبراج الاتصالات وصيانتها","التركيب والصيانة والفحص الدوري","Telecom tower installation & maintenance","Installation, maintenance and routine inspections"),
         ("اختبارات التغطية الميدانية (Drive Test)","قياس جودة الشبكة الخلوية على أرض الواقع","Drive testing","Field measurement of cellular network quality"),
         ("الألياف الضوئية والكابلات الهيكلية","التمديد والفحص والتوثيق الكامل","Fiber optics & structured cabling","Deployment, testing and full documentation")],
  cta="quote"),
 dict(id="cloud", img="rack", alt=("مهندس يعمل على خزانة شبكات","Engineer working on a network rack"),
  title=("الخوادم والحوسبة السحابية ومراكز البيانات","Servers, cloud computing & data centers"),
  intro=("بيئات حوسبة موثوقة داخل مقرّك أو على السحابة أو بينهما، مع خطط للنسخ الاحتياطي والتعافي من الكوارث.",
         "Reliable computing on your premises, in the cloud or across both, with backup and disaster-recovery plans."),
  items=[("تصميم مراكز البيانات وتجهيزها","التبريد والطاقة الاحتياطية وخزائن الخوادم","Data center design & fit-out","Cooling, backup power and server racks"),
         ("الخوادم وأنظمة التخزين","التوريد والتركيب والمحاكاة الافتراضية","Servers & storage","Supply, installation and virtualization"),
         ("السحابة الخاصة والهجينة","ترحيل الأنظمة وإدارتها","Private & hybrid cloud","System migration and managed operations"),
         ("النسخ الاحتياطي والتعافي من الكوارث","خطط تعافٍ مُختبرة وموثّقة","Backup & disaster recovery","Tested, documented recovery plans")],
  cta="quote"),
 dict(id="security", img="control-room", alt=("غرفة مراقبة وتحكم","Monitoring and control room"),
  title=("الأمن السيبراني","Cyber security"),
  intro=("حماية شبكتك وبياناتك على جميع المستويات، مع مراقبة مستمرة واستجابة سريعة للحوادث.",
         "Protection for your network and data at every layer, with continuous monitoring and rapid incident response."),
  items=[("جدران الحماية من الجيل التالي","التصميم والإعداد والإدارة","Next-generation firewalls","Design, configuration and management"),
         ("مركز العمليات الأمنية (SOC)","رصد التهديدات على مدار الساعة","Security operations center (SOC)","Round-the-clock threat detection"),
         ("اختبار الاختراق وتقييم الثغرات","تقارير مفصّلة مع خطة معالجة","Penetration testing & vulnerability assessment","Detailed reports with a remediation plan"),
         ("المراقبة بالكاميرات اللاسلكية","ربط كاميرات IP حيث يصعب التمديد السلكي","Wireless video surveillance","IP cameras connected where wired CCTV is impractical")],
  cta="demo"),
]
def esc(s): return H.escape(s, quote=False)
parts=[]
for i,s in enumerate(SERVICES):
    k=s["id"]
    EN[f"{k}T"]=s["title"][1]; EN[f"{k}P"]=s["intro"][1]; EN[f"alt_{k}"]=s["alt"][1]
    lis=[]
    for j,(at,ad,et,ed) in enumerate(s["items"]):
        EN[f"{k}{j}"]=f"<b>{esc(et)}</b><small>{esc(ed)}</small>"
        lis.append(f'<li data-reveal style="transition-delay:{j*0.07:.2f}s">{CHECK}<span data-i18n="{k}{j}"><b>{esc(at)}</b><small>{esc(ad)}</small></span></li>')
    cta_key = "ctaDemo" if s["cta"]=="demo" else "ctaQuote"
    cta_ar = "اطلب عرضًا توضيحيًا" if s["cta"]=="demo" else "اطلب عرض سعر"
    flip = " flip" if i%2 else ""
    parts.append(f'''<section class="svc{flip}" id="{k}" aria-labelledby="{k}-h">
  <div class="wrap svc-grid">
    <div class="svc-media"><img src="img/{s["img"]}.webp" alt="{s["alt"][0]}" data-i18n-alt="alt_{k}" loading="lazy" width="992" height="606"><span class="num">{ICONS[k]}</span></div>
    <div data-reveal>
      <h2 id="{k}-h" data-i18n="{k}T">{esc(s["title"][0])}</h2>
      <p class="intro" data-i18n="{k}P">{esc(s["intro"][0])}</p>
      <ul>{"".join(lis)}</ul>
      <div class="more"><a class="btn btn-olive" href="#contact" data-form="{s["cta"]}" data-svc="{k}" data-i18n="{cta_key}">{cta_ar}</a></div>
    </div>
  </div>
</section>''')

EN.update({
 "skip":"Skip to content","menu":"Menu","navHome":"Home","navAbout":"About us","navContact":"Contact us","navServices":"Our services",
 "topLoc":"Kingdom of Saudi Arabia","ctaQuote":"Request a quote","ctaDemo":"Request a demo","ctaServices":"Explore our services",
 "since":"Delivering internet and telecom solutions for over 15 years",
 "heroTitle":"Reliable wireless connectivity and complete infrastructure, from the tower to the cloud",
 "heroLead":"Your end-to-end technology partner: we design your infrastructure, build it, then run and protect it.",
 "t1":"Internet solutions","t2":"Networks, infrastructure & towers","t2s":"Networks & towers","t3":"Servers, cloud & data centers","t3s":"Cloud & data centers","t4":"Cyber security","t5":"Enterprise networking & WLAN mobility","t5s":"Enterprise networks","t3n":"Cloud & data centers","c5":"Smart wired and wireless networks for the workplace.",
 "c1":"Fast, stable business connectivity with backup links.","c2":"Wireless site-to-site links and telecom towers.","c3":"Servers, storage and cloud, with recovery plans.","c4":"Protection and monitoring around the clock.",
 "s1":"years of experience since 2011","s2":"integrated service practices","s3":"global technology partners","s4":"projects across the Middle East, Europe and Africa",
 "estShort":"Year founded","aboutEyebrow":"About us","aboutTitle":"One technology partner for your entire digital infrastructure",
 "about1":"Founded in 2011, 4N Telecommunication is headquartered in Saudi Arabia. We deliver wireless communication products and network solutions to clients across the Middle East, Europe and Africa, and our services now extend to infrastructure and telecom towers, servers and data centers, and cyber security.",
 "about2":"We are a one-stop provider: we design the network, install it, commission it and support it after handover. We serve enterprises, government entities, municipalities and service providers, for applications such as broadcasting, video, surveillance, online transactions and Internet / Intranet connectivity.",
 "visionT":"Our vision","visionP":"To be the region's most trusted technology partner for building connected, secure and scalable digital infrastructure.",
 "missionT":"Our mission","missionP":"To deliver integrated telecom and IT solutions to international standards, on schedule, backed by after-sales service that stays with you for the life of the project.",
 "goalsT":"Our goals","g1t":"Always-on connectivity","g1":"Fully redundant networks that keep your business running.",
 "g2t":"Secure by design","g2":"Protection is built into every solution, not bolted on later.",
 "g3t":"Scalability","g3":"Infrastructure that grows with your needs without a rebuild.",
 "g4t":"Transparent delivery","g4":"Clear timelines and regular reports at every stage.",
 "g5t":"Local talent","g5":"Training engineers in the Kingdom on the latest technologies.",
 "g6t":"Long-term partnership","g6":"Ongoing support, maintenance and monitoring after handover.",
 "probQ1":"Having network problems?","probQ2":"Is your internet too slow?","probP":"Our engineers diagnose the cause and fix it fast — whether it lies in coverage, equipment, cabling or your service provider.",
 "probCall":"Call us now","probWa":"Message us on WhatsApp",
 "procTitle":"How we deliver your project","procLead":"We follow the same proven method on every project, whatever its size.",
 "st1":"Study & site survey","st1p":"We visit the site to understand your needs and assess your current setup.","st2":"Design & planning","st2p":"An engineered solution design with drawings and technical specifications.",
 "st3":"Cost estimation & quotation","st3p":"Accurate cost estimates with a clear timeline.","st4":"Shop drawings & implementation","st4p":"Detailed shop drawings, delivered by certified field teams.","st5":"Acceptance testing & support","st5p":"Documented acceptance tests, then monitoring, maintenance and 24/7 support.",
 "partnersT":"Our technology partners","navClients":"Trusted by",
 "worldT":"We deliver telecom services anywhere in the world","worldP":"From city centers to remote sites, over wireless links, satellite and cellular networks.",
 "clEyebrow":"Our clients","clientsT":"Trusted by","clientsP":"Organizations across many sectors rely on 4N Telecom as their technology partner.","clNote":"Sample cards — to be replaced with client names and logos.",
 "cEyebrow":"We're here to help","cTitle":"Contact us","cLead":"Choose your request type and one of our engineers will get back to you within one business day.",
 "cMobile":"Phone / WhatsApp","cSales":"Sales","cInfo":"General enquiries","cAddr":"Headquarters","cAddrV":"Kingdom of Saudi Arabia","cWeb":"Website",
 "fContact":"Contact us","fDemo":"Request a demo","fQuote":"Request a quote",
 "lName":"Full name","lEmail":"Email","lPhone":"Phone number","lPhoneOpt":"Phone number <span>(optional)</span>","lMsg":"Your message","lCompany":"Company name",
 "lDemoSvc":"Solution you'd like to see","oChoose":"Choose…","lDate":"Preferred date","lMode":"Demo format","oOnline":"Online meeting","oOnsite":"Visit at your site","oOffice":"At our office",
 "lServices":"Services required","lSites":"Number of sites / branches","lTime":"Expected timeline","oAsap":"As soon as possible","o13":"Within 1–3 months","o3p":"After 3 months","oStudy":"Still exploring",
 "lDetails":"Project details","phDetails":"e.g. connect 5 branches to headquarters with a firewall and a backup internet line",
 "bSend":"Send message","bDemo":"Book the demo","bQuote":"Send quote request",
 "footAbout":"Reliable wireless products and solutions since 2011, from our headquarters in Saudi Arabia.","coName":"4N Telecommunication","rights":"All rights reserved.","est":"Established 2011",
 "altAbout":"Wireless telecom tower",
 "msgOk":"Thank you — your request has been sent. We'll reply within one business day.","msgMail":"Your email app has opened with the request filled in. Press send to finish.",
 "msgErr":"Please complete the highlighted fields.","msgFail":"The request could not be sent. Check your connection and try again, or email us directly.",
})
out = (src.replace("{{FAVICON}}", fav)
          .replace("{{LOGO}}", logo.replace("<svg ", '<svg class="logo" ', 1))
          .replace("{{LOGO_WHITE}}", logo.replace("<svg ", '<svg class="logo" ', 1).replace("#5E5E61", "#FFFFFF"))
          .replace("{{SERVICES}}", "\n".join(parts))
          .replace("{{EN_DICT}}", json.dumps(EN, ensure_ascii=False)))
assert "{{" not in out
(root/"index.html").write_text(out, encoding="utf-8")
print("built", len(out))
