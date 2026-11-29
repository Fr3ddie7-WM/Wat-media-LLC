# WAT Media — mobile-first pass, November 4, 2026

This keeps the approved desktop hero, brand colors, typography and homepage section order. Primary CTAs now request a free strategy call through a short form. The homepage contact section uses the same form, and the calendar is optional on the call next-steps page.

## Pages to review

- `/system/` — how the plan works, deliverables, setup sequence and responsibilities
- `/work/` — real footage and the four supplied client projects
- `/work/davis-roofing/` — actual creative and scope; verified results and approved quote pending
- `/guarantee/` — qualifying inquiries, exclusions, requirements and management-fee pause
- `/about/` — Freddie’s supplied founder draft and real photo
- `/book/` — form-first strategy-call request
- `/thank-you/` — strategy-call next steps
- `/audit/` and `/audit-thanks/` — focused audit landing page and next steps
- `/free-mockup/` and `/mockup-thanks/` — standalone homepage-concept offer; the earlier Meta ad is no longer running
- `/privacy/` and `/terms/` — explicitly marked drafts
- `/404.html` — custom not-found page

All supporting pages inherit the homepage’s typography, charcoal floating nav, warm ivory, soft gradients and lime primary buttons. The two offer landing pages use a logo-only header. No service pricing, invented reviews or invented performance figures have been added. The ad-budget minimum appears only on the Guarantee page.

## Integrations and remaining work

**Contact flow:** the homepage and `/book/` lead with a four-field request: name, business, phone and email. The provided calendar is available as an optional link on `/thank-you/`. No calendar iframe or booking-provider script loads on the native request page or homepage. Requests are not described as confirmed appointments.

**Mobile changes:** `assets/css/mobile.css` provides readable service tabs instead of a scaled dashboard, single-column phone forms, phone/email/URL keyboards, autofill, 16px inputs, 44–54px main controls, larger supporting text, safe-area padding and keyboard-aware sticky actions. Native zoom, document scrolling and text selection remain available. Existing hover effects are capability-gated during the build, and preview cycling starts paused in the compact layout. Videos wait for a user action; the Work reel keeps its native 9:16 framing. The audit and mockup pages each use one form plus a return link rather than duplicated forms. A mockup request permits no existing website.

**Requests:** Freddie chose GoHighLevel and will supply the audit, mockup and callback form embeds. Until then, the native request forms clearly prepare an email which the visitor must send. They do not silently submit to Formspree or claim a request has been received. In `_build/site_config.json`, put each HTTPS form URL (the iframe’s `src`, not the complete iframe HTML) in `forms.embeds.audit`, `mockup` and `call`, then rebuild. Configure provider-side redirects to the corresponding confirmation pages. Confirm the form consent copy and follow-up workflows in GoHighLevel.

**Analytics:** confirmed GA4 ID `G-L7QL14T2RQ` is configured across the site. It loads only after analytics consent and is disabled in `file:` previews. The footer reopens analytics choices. No Meta Pixel ID has been supplied, so the pixel remains off. Primary CTA, phone, SMS and reel interactions are wired for measurement when consented. Main-content CTA locations now distinguish hero, bottom, form and content actions rather than defaulting to footer.

**Lead measurement:** opening a thank-you URL alone does not create a lead. The native direct-submit adapter uses a recent success receipt to prevent false or duplicate events. The chosen GoHighLevel iframe forms and calendar still need a verified provider success signal/server event before their conversions can be measured reliably. A provider redirect alone is deliberately insufficient. Do not mark `generate_lead` or Meta Lead reporting complete until those integrations have been connected and checked. No live forms or bookings were submitted during development.

**Content review:** supply checked Davis campaign results and Jordan’s approved quote. Review the About draft, the intended guarantee/service agreement, client presentation permissions and the legal drafts. Setup is shown as an agreed sequence rather than an unconfirmed week-by-week promise. No audit or mockup turnaround time is promised. The Google Business Profile link can be added when available.

**Verification:** static checks cover all 15 pages, internal targets, form labels, keyboard metadata, safe-area viewports and unchanged desktop hero content. In-memory behavior checks cover submissions, consent, sticky-action visibility, typing focus, menus and CTA reporting. Browser rendering and Lighthouse were not run because this session cannot inspect local-file pages. A physical iPhone/Android check is still needed for keyboard, notch, menu and scroll behavior. Nothing has been deployed or pushed.

## Editing and building

Run from this project:

```sh
python3 _build/site.py
```

No packages are required. `_build/build.py` builds the homepage from its existing source; `_build/pages.py` builds supporting pages from `_build/page-content/*.html`, sharing the current homepage theme; `_build/export.py` writes a curated `dist/` directory. Edit `assets/css/pages.css` for supporting-page layouts, `assets/css/mobile.css` for the mobile and request experience, and `_build/site_config.json` for integrations. `_build/components.py` owns the shared form. The homepage’s inline styles are preserved with hover rules gated for mouse/trackpad input by `_build/css_tools.py`.

`netlify.toml` now builds with that command and publishes `dist/`. This keeps build sources, historical backups and unrelated legacy assets out of the published site. CSS and scripts revalidate instead of staying permanently cached under unversioned names.

## Earlier URLs

Legacy contact and policy URLs redirect to their new pages. Old service URLs redirect to the appropriate stage on `/system/`. The old free-video URL temporarily points to booking; the deferred blog temporarily points to the homepage. These are reversible 302s, with no old offer or blog content deleted from the pre-change backup. Local HTML redirect stubs also make earlier file-preview URLs usable.

The sitemap includes the homepage, System, Work, Davis, Guarantee and About. Offer landing pages, confirmations, Book and policy drafts are noindex. `404.html` sets a root base for hosted deep-path errors while retaining working relative links in local previews.
