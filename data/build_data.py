"""Builds the synthetic 'Northwind Care' company dataset (all fictional)."""
import json, pathlib
D = pathlib.Path(__file__).parent

people = [
 {"id":"PER-01","name":"Dana Whitfield","role":"VP Customer Success","team":"Customer Success","manager":None},
 {"id":"PER-02","name":"Marcus Lee","role":"Account Executive","team":"Sales","manager":"PER-07"},
 {"id":"PER-03","name":"Priya Natarajan","role":"Customer Success Manager","team":"Customer Success","manager":"PER-01"},
 {"id":"PER-04","name":"Tom Okafor","role":"Customer Success Manager","team":"Customer Success","manager":"PER-01"},
 {"id":"PER-05","name":"Elena Garcia","role":"Support Engineer","team":"Support","manager":"PER-08"},
 {"id":"PER-06","name":"Jake Brennan","role":"Support Engineer","team":"Support","manager":"PER-08"},
 {"id":"PER-07","name":"Rachel Kim","role":"VP Sales","team":"Sales","manager":None},
 {"id":"PER-08","name":"Victor Osei","role":"Head of Support","team":"Support","manager":None},
 {"id":"PER-09","name":"Lena Fischer","role":"Staff Engineer, Integrations","team":"Engineering","manager":"PER-10"},
 {"id":"PER-10","name":"Sam Patel","role":"VP Engineering","team":"Engineering","manager":None},
]

accounts = [
 {"id":"ACC-101","name":"Lakeside Clinics","tier":"Enterprise","arr_usd":420000,"renewal_date":"2027-01-15","owner":"PER-03","health":"at risk"},
 {"id":"ACC-102","name":"Riverbend Health","tier":"Enterprise","arr_usd":610000,"renewal_date":"2027-03-30","owner":"PER-04","health":"healthy"},
 {"id":"ACC-103","name":"Summit Pediatrics","tier":"Mid-Market","arr_usd":95000,"renewal_date":"2026-12-20","owner":"PER-03","health":"healthy"},
 {"id":"ACC-104","name":"Harbor Family Medicine","tier":"Mid-Market","arr_usd":120000,"renewal_date":"2027-01-28","owner":"PER-04","health":"at risk"},
 {"id":"ACC-105","name":"Pinecrest Orthopedics","tier":"SMB","arr_usd":30000,"renewal_date":"2027-06-01","owner":"PER-02","health":"healthy"},
 {"id":"ACC-106","name":"Cedar Valley Hospital","tier":"Enterprise","arr_usd":880000,"renewal_date":"2027-01-05","owner":"PER-04","health":"healthy"},
 {"id":"ACC-107","name":"Bayview Urgent Care","tier":"SMB","arr_usd":24000,"renewal_date":"2027-02-14","owner":"PER-02","health":"churn risk"},
 {"id":"ACC-108","name":"Northgate Cardiology","tier":"Mid-Market","arr_usd":150000,"renewal_date":"2027-04-10","owner":"PER-03","health":"at risk"},
]

tickets = [
 {"id":"TKT-2001","account_id":"ACC-101","priority":"P1","status":"open","title":"HL7 feed dropping ADT messages after upgrade","created":"2026-11-28","assignee":"PER-05"},
 {"id":"TKT-2002","account_id":"ACC-101","priority":"P3","status":"closed","title":"Report export shows wrong timezone","created":"2026-10-02","assignee":"PER-06"},
 {"id":"TKT-2003","account_id":"ACC-102","priority":"P2","status":"open","title":"Bulk patient data export times out over 50k rows","created":"2026-11-20","assignee":"PER-06"},
 {"id":"TKT-2004","account_id":"ACC-103","priority":"P3","status":"open","title":"Request: custom logo on patient portal","created":"2026-11-25","assignee":"PER-06"},
 {"id":"TKT-2005","account_id":"ACC-104","priority":"P1","status":"open","title":"SSO login loop for clinicians on Safari","created":"2026-11-30","assignee":"PER-05"},
 {"id":"TKT-2006","account_id":"ACC-106","priority":"P2","status":"closed","title":"Scheduling sync delay with EHR","created":"2026-09-14","assignee":"PER-05"},
 {"id":"TKT-2007","account_id":"ACC-106","priority":"P1","status":"closed","title":"Outage: care-plan service 503 errors","created":"2026-11-10","assignee":"PER-06"},
 {"id":"TKT-2008","account_id":"ACC-107","priority":"P2","status":"open","title":"Billing invoices duplicated in November","created":"2026-11-18","assignee":"PER-06"},
 {"id":"TKT-2009","account_id":"ACC-108","priority":"P1","status":"open","title":"Lab results not appearing in care timeline","created":"2026-11-29","assignee":"PER-05"},
 {"id":"TKT-2010","account_id":"ACC-105","priority":"P3","status":"closed","title":"Password reset email delayed","created":"2026-08-03","assignee":"PER-06"},
]

messages = [
 {"id":"MSG-301","channel":"#cs-escalations","author":"PER-03","date":"2026-11-28","account_id":"ACC-101","text":"Lakeside's CIO says the ADT feed issue (TKT-2001) is a renewal blocker. They want a fix plan before their Jan 15 renewal."},
 {"id":"MSG-302","channel":"#eng-integrations","author":"PER-09","date":"2026-11-29","account_id":"ACC-101","text":"Root cause for TKT-2001: the v4.2 HL7 parser rejects messages with empty PV1 segments. Hotfix v4.2.1 is scheduled for Dec 3."},
 {"id":"MSG-303","channel":"#eng-integrations","author":"PER-10","date":"2026-11-21","account_id":"ACC-102","text":"Decision on Riverbend export timeouts (TKT-2003): we will move bulk exports to an async job with email delivery instead of raising the timeout. Target: Dec 12."},
 {"id":"MSG-304","channel":"#sales","author":"PER-02","date":"2026-11-19","account_id":"ACC-107","text":"Bayview is unhappy about the duplicated invoices and is evaluating a competitor. Offered one month credit pending finance approval."},
 {"id":"MSG-305","channel":"#cs-escalations","author":"PER-04","date":"2026-11-30","account_id":"ACC-104","text":"Harbor Family Medicine clinicians can't log in on Safari (TKT-2005). Workaround shared: use Chrome until fix ships."},
 {"id":"MSG-306","channel":"#cs-escalations","author":"PER-01","date":"2026-11-30","account_id":None,"text":"Reminder: any P1 open more than 24 hours at an Enterprise or Mid-Market account needs a VP Customer Success update to the customer exec sponsor."},
 {"id":"MSG-307","channel":"#support","author":"PER-08","date":"2026-11-29","account_id":"ACC-108","text":"Northgate lab results issue (TKT-2009) traced to a mapping change in the lab vendor feed. Elena is pairing with Integrations on it."},
 {"id":"MSG-308","channel":"#general","author":"PER-10","date":"2026-11-15","account_id":None,"text":"Care-plan service outage on Nov 10 is fully resolved; postmortem is in the wiki under Incident 2026-11-10."},
]

wiki = {
 "WIKI-401_escalation_policy.md": """# Escalation Policy (WIKI-401)
- P1 = patient-facing workflow down or data loss risk. Response within 1 hour, updates every 4 hours.
- P2 = degraded workflow with a workaround. Response within 4 business hours.
- P3 = minor issue or request. Response within 2 business days.
- Any P1 open more than 24 hours at an Enterprise account must be escalated to the VP Engineering and the VP Customer Success.
- Any P1 open more than 24 hours at a Mid-Market account must be escalated to the Head of Support.
""",
 "WIKI-402_renewal_playbook.md": """# Renewal Playbook (WIKI-402)
- Renewals are reviewed 90 days before the renewal date.
- An account is "renewal at risk" if health is "at risk" or "churn risk", or if it has an open P1 ticket.
- At-risk renewals need an executive sponsor call scheduled by the account owner within 2 weeks.
- Discounts above 10% require VP Sales approval.
""",
 "WIKI-403_incident_2026-11-10.md": """# Incident 2026-11-10: Care-plan service outage (WIKI-403)
- Impact: 503 errors on the care-plan service for 47 minutes, affecting Cedar Valley Hospital (TKT-2007).
- Root cause: database connection pool exhausted after a config change.
- Fix: rolled back config; added a pool-size alert.
- Follow-up: load test before any connection-pool change.
""",
 "WIKI-404_release_v4_2.md": """# Release Notes v4.2 (WIKI-404)
- New HL7 v2 parser with stricter segment validation.
- Bulk export limit remains 50,000 rows per request.
- Safari 18 support for SSO is listed as a known issue, fix planned for v4.3.
""",
 "WIKI-405_support_oncall.md": """# Support On-call (WIKI-405)
- December 2026 primary on-call: Elena Garcia. Secondary: Jake Brennan.
- On-call engineers own all new P1 tickets until handoff.
""",
}

(D/"people.json").write_text(json.dumps(people, indent=1))
(D/"accounts.json").write_text(json.dumps(accounts, indent=1))
(D/"tickets.json").write_text(json.dumps(tickets, indent=1))
(D/"messages.json").write_text(json.dumps(messages, indent=1))
for fn, txt in wiki.items(): (D/"wiki"/fn).write_text(txt)
print("data written")
