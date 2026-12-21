/* ==========================================================================
   FLYNN'S HEATING SERVICES: SITE SETTINGS
   This is the only file that needs editing before launch.
   Anything left empty ("") is hidden on the site automatically, so the page
   never shows a dead button or a made-up detail.

   Where each detail came from is in docs/research.md. Anything marked
   CONFIRM still needs checking with John before the site goes live.
   ========================================================================== */

window.SITE = {
  name: "Flynn's Heating Services",
  shortName: "Flynn's Heating",
  owner: "John Flynn",
  firstName: "John",

  /* previewMode: the fault report shows the message John would get instead
     of opening WhatsApp or text, so nothing reaches his phone while the site
     is being shown around. Set it to false at launch.
     conceptBanner: the "concept website" bar across the top. Off. */
  previewMode: true,
  conceptBanner: false,

  /* ---- Contact ---------------------------------------------------------------
     The mobile is on his Google listing, Houzz and several directories.
     CONFIRM it's on WhatsApp. If not, set whatsapp to "" and every WhatsApp
     button disappears (call and text stay).                                   */
  phoneDisplay: "087 226 0291",
  phoneIntl: "+353872260291",
  whatsapp: "353872260291",              // CONFIRM
  sms: true,

  /* Most directories list (090) 640 6089. One older listing has
     (090) 964 2576. CONFIRM which landline is current, or leave "" to hide. */
  landlineDisplay: "090 640 6089",       // CONFIRM
  landlineIntl: "+353906406089",

  /* Our.ie lists a Gmail address, unverified. CONFIRM, then paste it in. */
  email: "",
  facebook: "https://www.facebook.com/p/Flynns-heating-and-plumbing-services-100077319192618/", // CONFIRM still active

  /* ---- Where ------------------------------------------------------------------
     Ballydangan is in Co. Roscommon, about 15 km south-west of Athlone.
     Directories file it under Westmeath because of the Athlone address.     */
  base: "Ballydangan",
  baseLine: "Ballydangan, Athlone",
  county: "Co. Roscommon",
  lat: 53.3461,
  lng: -8.0897,
  counties: ["Roscommon", "Westmeath", "Galway"],

  /* ---- Hours ------------------------------------------------------------------
     Weekdays agree across listings. Saturday is 2:30pm on one listing and
     1pm or "half day" on others. CONFIRM. Times are 24-hour "HH:MM".
     Day numbers: 0 = Sunday ... 6 = Saturday.                                */
  hours: {
    1: ["08:00", "17:30"],
    2: ["08:00", "17:30"],
    3: ["08:00", "17:30"],
    4: ["08:00", "17:30"],
    5: ["08:00", "17:30"],
    6: ["08:00", "13:00"]               // CONFIRM
  },
  hoursText: [
    ["Monday to Friday", "8am to 5:30pm"],
    ["Saturday", "Mornings"],            // CONFIRM
    ["Sunday", "Closed"]
  ],

  /* ---- Fault report -----------------------------------------------------------
     formEndpoint + formAccessKey: a free Web3Forms or Formspree endpoint.
       With one, the fault report can also be sent as an email. Without one,
       it opens WhatsApp or text with the message typed out.                  */
  formEndpoint: "",
  formAccessKey: "",

  /* ---- Credentials --------------------------------------------------------------
     Shown in About and the FAQ only when filled in. Gas work in Ireland must
     be done by a Registered Gas Installer, so add his RGI number if he has
     one. Leave "" to hide.                                         CONFIRM   */
  rgiNumber: "",
  oftec: "",                             // e.g. "OFTEC registered technician"
  insured: "",                           // e.g. "Fully insured"

  /* Does John write the heating contractor's report needed for the council's
     Housing Aid for Older People grant? true adds "Ask John about the report"
     to the Grants section.                                          CONFIRM   */
  haopReports: false,

  /* Free on-site quotes are on his Golden Pages listing. */
  freeQuotes: true,
  yearsLine: "Over twenty years",

  /* Prices are hidden while empty. e.g. "From €120" or "€130 for oil".   */
  servicePrice: "",

  /* Payment methods for the FAQ, e.g. "Cash, card or bank transfer". "" hides it. */
  payment: "",

  /* ---- Photo of John -------------------------------------------------------------
     Path to a photo (e.g. "assets/john.jpg"). Empty shows the JF monogram.  */
  photo: "",

  /* ---- Reviews ---------------------------------------------------------------------
     Word for word from Google, with permission for the name. Never write or
     edit review text. The section stays hidden while this list is empty.
     Example: { text: "...", name: "Mary K.", place: "Taughmaconnell", source: "Google review" } */
  reviews: [],
  googleReviewsUrl: "",

  /* ---- Service reminder -------------------------------------------------------------
     The month offered first in "Remind me next year" (8 = September). */
  reminderMonth: 8
};
