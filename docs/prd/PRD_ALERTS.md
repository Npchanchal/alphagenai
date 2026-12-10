# Delivery alerts — email, SMS, and browser push

**Product:** CiteAlpha · **Legal entity:** Ocotillo Innovation Private Limited  
**Date:** 2026-12-09  
**Feature:** `alerts` (plan ∩ role). Desk, Enterprise, and One-Stop. Roles that already carry `alerts`: analyst, reviewer, pm, admin, owner.

This document specifies how a desk hears about a change in a stock or in one item on that stock. It extends Radar. It does not open a second feed, a second mailer, or a second webhook product.

## 1. The person

A portfolio manager or an IR-watch analyst already uses the GCI Screener rail (`GET /api/alerts`) when they are at the desk. They also leave. They want a short factual note when something they follow actually changes: a filing is stored, a published GCI is recorded, a reviewer accepts a guidance row, or a commitment moves.

They open **Account** (`/account#delivery`) and say what to follow and how to hear it. The next change is written once by the system that already owns that write. The note leaves by email, SMS, or a browser alert. The screener rail is still there the next morning, with the same misses and drops as before.

What they read in one glance on Account:

- Which names, the watchlist, the markets on the plan, or one item.
- Which channels are on: email, SMS, browser alert.
- The last notes that were sent, held, or could not be sent.
- One sentence: these notes describe the delivery record. They are not investment advice.

When the seat does not have `alerts`, Account still asks for an email, a mobile number, or a phone token, and for the companies that should get a daily or weekly note. A note on every change stays on a Desk plan. A daily or weekly note quotes a stored change, and says there was no change when the record did not move.

## 2. What this is not

- Not a price alert, a quote alert, or a news-wire alert.
- Not Buy, Hold, or Sell, and not a prompt to trade.
- Not a second copy of CiteAlpha Analyst. A new filing can still run a Monitor and post to Slack, Teams, or a signed webhook. That path stays `services/agent/monitors.py` and `services/agent/delivery.py`. Radar digest and Radar webhook routes stay retired (`410`, `moved_to` Analyst).
- Not a native iOS or Android app binary. A signed-in seat can paste the token that app shows. Android is sent when `FCM_SERVER_KEY` is set. iOS is stored and recorded as stubbed until HTTP/2 delivery is available. Browser push stays the Push API.
- Not a poll of the universe. Nothing diffs the score cache on a timer to invent a change. A note exists only because a write already happened.
- Not a place a published GCI is computed or edited. The text quotes the ledger row, the stored filing, or the reviewed item. It does not recalculate a level and it does not write one.

## 3. Event-driven path

```text
domain write (ledger append, new filing, accepted guidance row, commitment review)
    → notifications.emit          file only, no SMTP, no SMS, no push
    → match subscriptions
    → outbox row per channel
    → dispatch                     network here, outside the store lock
```

The store lock (`app/data/store_lock.py`) may be held by the writer. `emit` only reads the subscription file and appends outbox rows. Mail, SMS, and push run after that lock is released, on a short background thread, or when `python -m app.jobs.dispatch_notifications` drains anything still queued or failed.

The same event id is not enqueued twice. The id is a hash of kind, item, and source id (document id, ledger key, guidance row, or commitment id plus its new state).

A routine ledger row whose reason is `snapshot` is not an event. That row is the nightly record of an unchanged level.

A historical backfill of label-accept rows (`seed_hand_labeled_label_accepts`) does not emit. Those rows were already on the record.

## 4. Events

| Kind | When it is emitted | Item id | Sentence the desk reads |
|---|---|---|---|
| `filing.stored` | `doc_store.upsert_document` stored a new body. The same hash for that company returns the row already held and emits nothing. | `filing:{doc_id}` | "{Name} ({ticker}): {title}, dated {date}." If the filing is still `pending`: it was stored and is awaiting review. |
| `gci.published` | `score_ledger.append` wrote a new row and the reason is not `snapshot`. The same ledger key does not append and does not emit. | `gci:{company_id}` | "The published GCI for {Name} ({ticker}) is {level} as of {date} ({tier}), after {reason}." A row with no level says the published GCI was withdrawn. The level is the ledger's level. |
| `guidance.accepted` | A reviewer accept wrote a new `label_accept` audit row. | `guidance:{company_id}:{period}:{metric}` | "A reviewer accepted the {period} {metric phrase} row for {Name} ({ticker}) onto the delivery record." |
| `commitment.updated` | A commitment was accepted, rejected, or moved to a new state. | `commitment:{id}` | "A commitment for {Name} ({ticker}) was {state}: {subject}." |

Reasons in the GCI sentence are the ledger reasons in plain language: a methodology change, a data correction, a new filing, an audit-flag change, a display correction.

Every email and every SMS ends with: "This is a change in the delivery record. It is not investment advice."

The browser alert title is the ticker and the kind. The body is the same fact, shortened. The click opens the company dossier.

No sentence contains a metric id, an algorithm id, a dataset version, or an instruction to buy, hold, or sell.

## 5. What a seat can follow

A subscription is one scope, one list of event kinds, and one or more channels. Fifty subscriptions per organisation.

| Scope | Follows | Needs |
|---|---|---|
| `company` | Every selected kind for that company | A company id the listing master or the dataset knows. The company must sit in the desk's markets (`market_not_in_plan` otherwise). |
| `watchlist` | Those kinds for companies on that seat's watchlist, still inside the desk's markets | A signed-in user. An API key cannot follow a watchlist. |
| `coverage` | Those kinds for every company inside the markets on the plan, using the grants stored when the seat subscribed | An explicit choice. It is not the default. |
| `item` | One item | `gci` plus a company, `guidance` plus company, period, and metric, or `commitment` plus the commitment id. |

Event kinds default to all four. The seat can turn kinds off.

Following "any stock" means a company subscription or a coverage subscription. Following "any item" means an item subscription. There is no silent subscription to the whole universe.

Channels:

| Channel | Address | Transport |
|---|---|---|
| `email` | The seat's account email. An API key names one address on the subscription (a shared desk inbox). | `services/mailer.py`. SMTP when `SMTP_HOST` is set, SES when `INTELLENS_MAIL_TRANSPORT=ses`, otherwise the mailer records a stub and does not open a socket. |
| `sms` | E.164 phone saved on the seat (`+`, then 8 to 15 digits). | `services/sms.py`. Twilio when `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, and `TWILIO_FROM` are set. Otherwise stubbed. Voice and WhatsApp are not channels. |
| `push` | A browser push subscription (endpoint plus `p256dh` and `auth`) saved for that seat. Up to ten browsers. | `services/web_push.py`. VAPID key under the data directory. Payload is `aes128gcm`. Without the `cryptography` package or a data directory, the row is stubbed and the account page says browser alerts are not configured on this server. |

India SMS needs a registered sender and a DLT template that matches this text. That registration is an operator step with the provider. A provider rejection is stored on the delivery row and retried. The product does not invent a sender id in code.

## 6. Fan-out rules

One matching subscription produces one outbox row per channel that is ready.

- Email with no address, SMS with no phone, or push with no browser: the row is `skipped` and says which address is missing. Nothing is sent to a stand-in address.
- The same filing kind, subscription, channel, and company, still queued inside fifteen minutes, is one note that lists each title. A level, an accepted guidance row, and a commitment are each their own note.
- A seat receives at most thirty channel sends an hour (email, SMS, and push counted apart). Later matches in that hour stay on Account with status `inbox`. They are not dropped and they are not released as a burst the next hour. `delivery.check` does not use this cap.
- A failed send is retried up to three times by the dispatch job. The domain write has already succeeded. A failed note never rolls it back.
- Dispatch does not follow HTTP redirects. Push endpoints must be `https`. Twilio is called only at `api.twilio.com`.

Statuses the seat can see: `queued`, `sent`, `stubbed`, `inbox`, `skipped`, `error`.

## 7. Delivery check

Account has **Send a delivery check**. It writes no filing, no ledger row, and no guidance row. The text is: "This is a delivery check for your CiteAlpha seat. No company record changed." It uses the same three transports so a desk can confirm the phone, the inbox, and the browser before relying on them.

## 8. API

Seat routes. Not in the public OpenAPI allowlist. Guests receive 401. GET and PUT preferences are any signed-in seat. The other routes need feature `alerts` and return 403 without it.

| Method | Path | Body / result |
|---|---|---|
| GET | `/api/notifications` | Contacts, daily and weekly companies, subscriptions, and the latest deliveries. Any signed-in seat. |
| PUT | `/api/notifications/preferences` | Email, mobile, iOS token, Android token, and `{company_id, cadence}` of `daily` or `weekly`. Any signed-in seat. Replaces that seat's list. A blank token leaves a saved phone token in place; `""` clears it. |
| PUT | `/api/notifications/profile` | `{phone}` E.164, or `null` to clear it. Requires `alerts`. |
| POST | `/api/notifications/subscriptions` | Scope, kinds, channels, and the item or company fields in §5. |
| DELETE | `/api/notifications/subscriptions/{id}` | Removes that subscription for this seat. |
| POST | `/api/notifications/push` | `{endpoint, p256dh, auth}` from `pushManager.subscribe`. |
| DELETE | `/api/notifications/push` | `{endpoint}` removes that browser. |
| POST | `/api/notifications/check` | `{channels: ["email","sms","push"]}`. Delivery check. No record changes. |

`GET /api/alerts` is unchanged. It remains the screener rail of misses, drops, flags, and drift.

The browser calls these only through `frontend/src/lib/api.ts`.

## 9. Account page

On `/account`, section **Delivery alerts** (`#delivery`).

Every signed-in seat, including a seat without `alerts`, sees:

1. Email, as an address they can set.
2. Mobile number for SMS, with the country code.
3. An iOS token and an Android token. Either, both, or neither. A blank field keeps a token already saved.
4. Companies, each marked daily or weekly. One note per cadence covers every company on that cadence. If a company had no stored change in the window, the sentence says there was no change in the delivery record. It does not invent a GCI.
5. The latest deliveries.

A seat with `alerts` also sees the immediate path:

1. Browser alerts. Turning them on registers `/sw.js`, asks for permission, and posts the subscription. The service worker only shows the alert and opens the dossier. It does not intercept page loads.
2. A form: follow a company, the watchlist, every name in the plan's markets, or one item. Kinds as checkboxes. Save, and a list with Remove.
3. Send a delivery check.

Saving companies with no email, no mobile number, and no phone token is refused. Channels the seat did not register are not used.

The GCI Screener alerts rail, for a signed-in seat, links here. The rail itself is not replaced.

Copy is the delivery record in plain finance English. No metric ids. No "signal". The disclaimer in §4 is on the page.

## 10. Roles

| Actor | Can |
|---|---|
| Guest, signed out | Nothing on these routes. 401. |
| Signed-in seat whose plan ∩ role lacks `alerts` | Can save contacts and daily or weekly companies. Cannot open an immediate subscription. 403 on that route. Account says a note on every change stays on a Desk plan. |
| Analyst, reviewer, pm, admin, owner on Desk, Enterprise, or One-Stop | Subscribe, set a phone, register a browser, read their deliveries, send a check. |
| API key for an organisation with `alerts` | The same, as one shared subscriber for that organisation (`api:{org}`). Watchlist scope is refused. Email is the one address on the subscription. |
| Another seat in the same organisation | Does not see this seat's phone, browser endpoints, or deliveries. |

Market scope is the same gate as the other seat tools. A company outside the plan cannot be followed. Coverage scope only matches companies inside the grants saved on the subscription.

## 11. Privacy and secrets

- The phone, the iOS and Android tokens, the push endpoint, and the push keys are stored under `{INTELLENS_DATA_DIR}/notifications.json`. The VAPID private key is `{INTELLENS_DATA_DIR}/vapid.json`. Neither file is a public response. The preferences response shows that a phone is registered and the last four characters of the token, not the token. Delivery lists show the channel and the sentence. Logs use the last four digits of a phone number and the last four characters of a token.
- Without `INTELLENS_DATA_DIR`, subscriptions still have a file path only when a seat saves one. A process with no data directory keeps an ephemeral VAPID key and does not write it into the repository.
- Provider secrets stay in the environment: `SMTP_*`, `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM`, optional `FCM_SERVER_KEY`, optional `INTELLENS_VAPID_SUBJECT` (default `mailto:sales@citealpha.com`).

## 12. Acceptance

1. A new ledger row with reason `methodology` for a followed company enqueues email, SMS, and push. The level in the sentence is the appended level. A second append of the same key enqueues nothing.
2. A ledger row with reason `snapshot` enqueues nothing.
3. A new document enqueues a filing note. Storing the same text again does not.
4. A guidance accept and a commitment decision enqueue a note for a subscription on that item, and do not enqueue it for a different item.
5. A watchlist subscription matches a company on the watchlist and ignores a company that is not.
6. The thirty-an-hour cap leaves the overflow as `inbox`.
7. With no SMTP host and no Twilio credentials, dispatch records `stubbed` and does not open a network connection. A test sender can stand in for each channel.
8. Guest and a seat without `alerts` cannot create a subscription.
9. The delivery check does not write a ledger row, a document, or a guidance row.
10. `GET /api/alerts` still returns the screener rail.
11. No user-visible sentence tells the reader to buy, hold, or sell.
12. A signed-in seat can save an email, a mobile number, an iOS token, and a mix of daily and weekly companies. The first job run sends one note per cadence. The same window does not send again. A company with no stored change is described as no change, not given a new GCI. A guest receives 401. A seat without `alerts` still cannot create an immediate subscription.

## 13. Owners

| Job | Owner |
|---|---|
| Event, subscription, outbox, match, dispatch | `backend/app/services/notifications.py` |
| Email | `backend/app/services/mailer.py` |
| SMS | `backend/app/services/sms.py` |
| Browser push | `backend/app/services/web_push.py` |
| iOS and Android token send | `backend/app/services/device_push.py` |
| Routes | `backend/app/api/notify_routes.py` |
| Retry job | `python -m app.jobs.dispatch_notifications` |
| Screener rail | `repository.list_alerts` · `GET /api/alerts` |
| Analyst memo on a new filing | `services/agent/monitors.py` |

A filing walk that stores a document the store already has does not emit. That is the same `already stored` rule as the rest of ingest.
