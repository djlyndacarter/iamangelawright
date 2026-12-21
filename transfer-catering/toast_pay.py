#!/usr/bin/env python3
"""Add the 4-day pay-now / approval rule to a venue catering page (the #whc block).

Usage: python3 toast_pay.py [--toast-url URL] catering/index.html [catering/thanks/index.html]

Rule (Angela, 2026-12-21), counted in Eastern calendar days:
  4+ days ahead  -> order and pay online through Toast.
  under 4 days   -> request form, approved or answered within 24 hours, nothing charged.
--toast-url is the venue's Toast Catering Online Ordering link (set Toast's own minimum
lead time to 4 days too). Without it, 4+ day orders use the form and the catering team
sends a Toast payment link. Re-running on a patched page only updates the Toast link.
"""
import html, re, sys

CSS = """<style id="whc-toast-css">
#whc .c-gate{padding:44px 0 0}
#whc .c-gate-box{max-width:900px;margin:0 auto;background:var(--panel);border:2px solid var(--acc);border-radius:var(--r);padding:26px 26px 24px;display:grid;gap:16px}
#whc .c-gate-box h2{font-size:clamp(24px,3.4vw,34px)}
#whc .c-gate-box label.c-f{max-width:320px}
#whc .c-gate-msg{border-top:1px solid var(--line);padding-top:16px;display:grid;gap:12px;justify-items:start}
#whc .c-gate-msg h3{font-size:22px}
#whc [hidden]{display:none !important}
#whc .c-link{background:none;border:0;padding:6px 0;color:var(--head);font:500 15px/1.4 var(--bf);text-decoration:underline;cursor:pointer;text-align:left}
#whc .c-banner{grid-column:1/-1;border-left:4px solid var(--acc);background:var(--field);color:var(--head);padding:12px 16px;font-size:15px}
#whc .c-banner a{color:var(--head);font-weight:600;text-decoration:underline}
#whc[data-toast-url] input[type=date]{color-scheme:@@SCHEME@@}
#whc.c-paynow .c-q,#whc.c-paynow .c-ch,#whc.c-paynow .c-bar,#whc.c-paynow .c-form-wrap{display:none !important}
</style>
"""

GATE = """<section class="c-gate" id="whc-when"><div class="c-w"><div class="c-gate-box">
  <h2>When do you need your food?</h2>
  <label class="c-f">Catering date<input type="date" id="whc-gate-date"></label>
  <p id="whc-gate-hint">4 or more days ahead: order and pay online. Less than 4 days: send a request and we'll answer within 24 hours.</p>
  <div class="c-gate-msg" id="whc-gate-msg" aria-live="polite" hidden></div>
 </div></div></section>
 """

STEPS = """<ol class="c-steps">
   <li><b><span>1</span>Pick your date</b>Tell us when you need your food. That decides how you order.</li>
   <li><b><span>2</span>4+ days ahead</b>@@PAYSTEP@@</li>
   <li><b><span>3</span>Under 4 days</b>Send a request. We approve it or get back to you within 24 hours.</li>
  </ol>"""
PAY_LINK = "Order and pay online through Toast, our secure checkout."
PAY_LATER = "Send your order and we'll reply with a secure Toast payment link."

JS = """<script id="whc-toast-js">
(function(){
 var root=document.getElementById('whc'); if(!root) return;
 var LEAD=4, URL_=root.getAttribute('data-toast-url')||'';
 var form=document.getElementById('whc-form'), fd=form.querySelector('[name=date]'), gd=document.getElementById('whc-gate-date');
 var msg=document.getElementById('whc-gate-msg'), type=form.querySelector('[name=order_type]'), subj=form.querySelector('[name=subject]');
 var btn=form.querySelector('.c-submit button'), note=form.querySelector('.c-submit p'), ban=document.getElementById('whc-banner');
 function today(){ return new Intl.DateTimeFormat('en-CA',{timeZone:'America/Detroit',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date()); }
 function days(v){ return Math.round((Date.parse(v+'T00:00:00Z')-Date.parse(today()+'T00:00:00Z'))/864e5); }
 gd.min=fd.min=today();
 if(!URL_) document.getElementById('whc-gate-hint').textContent="4 or more days ahead: send your order and we'll email a secure Toast payment link. Less than 4 days: we'll approve it or get back to you within 24 hours.";
 function payButton(){ return '<a class="c-b" href="'+URL_.replace(/&/g,'&amp;').replace(/"/g,'&quot;')+'">Order &amp; Pay with Toast</a>'; }
 function update(viaForm){
  var v=fd.value, d=v?days(v):NaN, ok=!isNaN(d)&&d>=0, early=ok&&d>=LEAD;
  root.classList.toggle('c-paynow',early&&!!URL_&&!viaForm);
  msg.hidden=!ok; ban.hidden=!ok;
  if(!ok){ type.value='Date not set'; btn.textContent='Send Catering Request'; note.textContent=note.getAttribute('data-d'); return; }
  if(early&&URL_){
   type.value='4+ days ahead - customer sent a request instead of paying online';
   msg.innerHTML='<h3>You can order and pay now</h3><p>Choose your items and pay on our secure Toast checkout. Select the same date there.</p>'+payButton()+'<button type="button" class="c-link" id="whc-custom">Need something custom? Send a request instead</button>';
   ban.innerHTML='Your date is 4 or more days away, so you can <a href="'+URL_.replace(/&/g,'&amp;').replace(/"/g,'&quot;')+'">order and pay now with Toast</a>, or finish this request for a custom order.';
   btn.textContent='Send Catering Request';
   note.textContent="Sending a request does not charge you. We'll contact you to confirm details and pricing.";
  } else if(early){
   type.value='4+ days ahead - send Toast payment link';
   msg.innerHTML='<h3>You have time to lock it in</h3><p>Add your items below and send your order. We\\'ll email you a secure Toast payment link.</p><a class="c-b" href="#whc-menu-top">Choose Your Food</a>';
   ban.textContent="Your date is 4 or more days away. Send your order and we'll email you a secure Toast payment link.";
   btn.textContent='Send My Order';
   note.textContent='You are not charged on this page. Your order is confirmed once you pay through the Toast link we email you.';
  } else {
   type.value='UNDER 4 DAYS - needs approval within 24 hours';
   msg.innerHTML='<h3>This one needs our approval</h3><p>Your date is less than 4 days away. Add your items below and send a request. We\\'ll approve it or get back to you within 24 hours. You won\\'t be charged unless it\\'s approved.</p><a class="c-b" href="#whc-menu-top">Choose Your Food</a>';
   ban.textContent="Your date is less than 4 days away, so this order needs approval. We'll answer within 24 hours. You won't be charged unless it's approved.";
   btn.textContent='Send for Approval';
   note.textContent='Your order is not confirmed until we approve it. We answer within 24 hours.';
  }
 }
 gd.addEventListener('change',function(){ fd.value=gd.value; update(false); });
 fd.addEventListener('change',function(){ gd.value=fd.value; update(true); });
 root.addEventListener('click',function(e){
  if(e.target.id!=='whc-custom') return;
  update(true); document.getElementById('whc-menu-top').scrollIntoView({behavior:'smooth'});
 });
 // Runs after the page's own submit handler, which writes the base subject line.
 form.addEventListener('submit',function(){
  update(true);
  if(/^UNDER/.test(type.value)) subj.value='APPROVAL NEEDED (under 4 days) - '+subj.value;
  else if(/payment link$/.test(type.value)) subj.value='SEND PAYMENT LINK (4+ days) - '+subj.value;
 });
 update(true);
})();
</script>
"""


def once(s, old, new):
    if s.count(old) != 1:
        raise SystemExit(f"expected exactly one {old[:60]!r}, found {s.count(old)}")
    return s.replace(old, new)


def patch(s, url):
    pay = PAY_LINK if url else PAY_LATER
    attr = f'<div id="whc" data-toast-url="{html.escape(url)}">'
    if 'id="whc-toast-js"' in s:
        s, n = re.subn(r'<div id="whc" data-toast-url="[^"]*">', lambda m: attr, s)
        if n != 1:
            raise SystemExit("patched page has no data-toast-url")
        return once(s, PAY_LATER if PAY_LATER in s else PAY_LINK, pay) if (PAY_LATER in s or PAY_LINK in s) else s
    s = once(s, '<div id="whc">', CSS.replace('@@SCHEME@@', 'dark' if '--field:#0f0f0f' in s else 'light') + attr)
    s, n = re.subn(r'<ol class="c-steps">.*?</ol>', lambda m: STEPS.replace("@@PAYSTEP@@", pay), s, count=1, flags=re.S)
    if n != 1:
        raise SystemExit("steps list not found")
    s = once(s, 'href="#whc-request">Start a Catering Request</a>', 'href="#whc-when">Start Your Order</a>')
    i = s.index('<section class="c-sec"')
    s = s[:i] + GATE + s[i:]
    s = once(s, '<input type="hidden" name="estimated_food_total" value="">',
             '<input type="hidden" name="estimated_food_total" value="">\n   <input type="hidden" name="order_type" value="">')
    s = once(s, '<div class="c-submit"><button', '<div class="c-banner" id="whc-banner" role="status" hidden></div>\n   <div class="c-submit"><button')
    s = re.sub(r'(<div class="c-submit">.*?)<p>(.*?)</p>', lambda m: f'{m[1]}<p data-d="{html.escape(m[2])}">{m[2]}</p>', s, count=1, flags=re.S)
    j = s.index("</script>", s.index("getElementById('whc-form')")) + len("</script>\n")
    return s[:j] + JS + s[j:]


OLD_THANKS = "Our team will reach out to confirm availability, your menu and your final quote."
NEW_THANKS = ("If your date is less than 4 days away, we'll approve it or get back to you within 24 hours. "
              "Your order is confirmed once it's approved and paid.")

if __name__ == "__main__":
    a = sys.argv[1:]
    url = ""
    if a and a[0] == "--toast-url":
        url, a = a[1], a[2:]
        if not url.startswith("https://"):
            raise SystemExit("--toast-url must be an https link")
    for f in a:
        s = open(f, encoding="utf-8").read()
        out = patch(s, url) if "whc-form" in s else s.replace(OLD_THANKS, NEW_THANKS)
        if "whc-form" not in s and NEW_THANKS not in out:
            raise SystemExit(f"{f}: thanks text not found")
        open(f, "w", encoding="utf-8").write(out)
        print("ok", f)
