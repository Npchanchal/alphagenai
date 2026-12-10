/** Public HubSpot form ids for CiteAlpha (portal na2). Safe to ship — embeds are public. */

export const HUBSPOT_PORTAL_ID = "248266031";
export const HUBSPOT_REGION = "na2";

/** Opt-in research brief — marketing subscription only after HubSpot consent fields. */
export const HUBSPOT_FORM_RESEARCH_BRIEF = "1a0717ae-9bac-4d8d-b545-eb8f199d157a";

/** Desk walkthrough interest (CRM + sales notify). */
export const HUBSPOT_FORM_DESK_DEMO = "0d7f9359-fd36-4549-aba0-568729086aa3";

/** Do not embed for pilot intake — native `/pilot` form owns that path (no marketing lists). */
export const HUBSPOT_FORM_PILOT_REQUEST = "94523507-3a65-4aa7-a01d-237a096adf25";

export const HUBSPOT_FORMS_SCRIPT = `https://js-${HUBSPOT_REGION}.hsforms.net/forms/embed/v2.js`;
