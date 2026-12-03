import os
import json
import smtplib
import random
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(title="Aetheris Autonomous AI Marketing Agency")

with open("agents_config.json", "r", encoding="utf-8") as f:
    AGENTS = json.load(f)

INDUSTRIES = ["SaaS", "E-Commerce", "FinTech", "HealthTech", "Real Estate", "EdTech", "Cybersecurity", "Local Retail"]
PREFIXES = ["Nordic", "Apex", "Veloce", "Lumina", "Kinetix", "Stratos", "Aether", "Baltic", "Pulse", "Nova", "Vertex", "Horizon"]
SUFFIXES = ["Labs", "Cloud", "Commerce", "Systems", "Studio", "Digital", "Group", "Flow", "Dynamics", "Works"]

LEADS = []
for i in range(1, 1001):
    company = f"{random.choice(PREFIXES)} {random.choice(SUFFIXES)} #{i}"
    status = "Proposal Ready" if i <= 18 else ("Sent" if i <= 65 else "New Lead")
    plan_fit = random.choice(["Silver (€49)", "Gold (€149)", "Platinum (€349)"])
    LEADS.append({
        "id": f"LD-{1000 + i}",
        "company": company,
        "contact": f"founder@{company.lower().replace(' ', '').replace('#', '')}.io",
        "industry": random.choice(INDUSTRIES),
        "recommended_plan": plan_fit,
        "status": status,
        "proposal_subject": f"Scaling {company}'s Paid Acquisition with Autonomous AI Creative",
        "proposal_body": (
            f"Hi {company} Team,\n\n"
            f"Our Lead Research Agent identified high-growth potential in your {plan_fit.split()[0]} segment. "
            f"We propose deploying our 8-agent autonomous creative pod on the {plan_fit}/mo plan—delivering "
            f"scroll-stopping ad visuals, conversion copy, and short-form video reels within 24 hours.\n\n"
            f"Need quick bursts? Top up anytime at €5 per 3 custom AI graphics.\n\n"
            f"Best,\nAutonomous Growth Team"
        )
    })

CLIENT_PROFILE = {
    "setup_complete": False,
    "company_name": "Baltic Brew Coffee Co.",
    "industry": "E-Commerce / Specialty Beverage",
    "website": "https://balticbrew.example.com",
    "brand_tone": "Bold, minimalist, energetic",
    "brand_color": "#10B981",
    "plan": "Gold",
    "price_eur": 149,
    "billing_cycle": "Monthly (Renews Jan 3, 2027)",
    "quotas": {
        "images_used": 42, "images_total": 60,
        "copy_used": 29, "copy_total": 40,
        "videos_used": 3, "videos_total": 5
    },
    "deliverables": [
        {"id": "AST-101", "type": "Image", "title": "Winter Espresso Carousel (3 Variants)", "agent": "Kira (Designer)", "date": "Today, 11:20"},
        {"id": "AST-102", "type": "Copy", "title": "Meta & LinkedIn Ad Hook Pack (10 Angles)", "agent": "Julian (Copywriter)", "date": "Today, 09:45"},
        {"id": "AST-103", "type": "Video", "title": "15s Cold Brew Launch Reel (1080x1920)", "agent": "Kira (Video Producer)", "date": "Yesterday"}
    ],
    "brief_requests": [
        {"id": "BRF-01", "suggestion": "Focus next week's graphics on sustainable packaging + student discount.", "file_name": "new_pouch_mockup.png", "status": "Assigned to Clara & Nova"}
    ]
}

class ProposalUpdate(BaseModel):
    subject: str
    body: str
    send_now: bool = False

class ClientSetup(BaseModel):
    company_name: str
    industry: str
    website: str
    brand_tone: str
    brand_color: str
    plan: str

class ClientSuggestion(BaseModel):
    suggestion: str
    file_name: Optional[str] = "No file attached"

class TopUpRequest(BaseModel):
    pack_type: str

class DailyBriefRequest(BaseModel):
    recipient_email: str

def sync_to_google_sheet():
    creds_json = os.getenv("GOOGLE_SHEETS_CREDS_JSON")
    sheet_id = os.getenv("GOOGLE_SHEET_ID")
    if not creds_json or not sheet_id:
        return {"synced": False, "mode": "Local State (Add GOOGLE_SHEETS_CREDS_JSON & GOOGLE_SHEET_ID on Render for live Sheet sync)"}

    try:
        import gspread
        from oauth2client.service_account import ServiceAccountCredentials
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds_dict = json.loads(creds_json)
        creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
        client = gspread.authorize(creds)
        sheet = client.open_by_key(sheet_id).sheet1

        rows = [["Timestamp", "Agent ID", "Agent Name", "Pod", "Status", "Current Task", "Completed Today"]]
        now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
        for a in AGENTS:
            rows.append([now_str, a["id"], a["name"], a["pod"], a["status"], a["current_task"], a["completed_today"]])
        sheet.clear()
        sheet.update("A1", rows)
        return {"synced": True, "mode": f"Synced to Google Sheet ID {sheet_id[:8]}..."}
    except Exception as e:
        return {"synced": False, "mode": f"Sheet sync error: {str(e)}"}

@app.get("/api/state")
def get_dashboard_state():
    ready_proposals = sum(1 for l in LEADS if l["status"] == "Proposal Ready")
    sent_proposals = sum(1 for l in LEADS if l["status"] == "Sent")
    return {
        "agents": AGENTS,
        "metrics": {
            "total_leads": len(LEADS),
            "ready_proposals": ready_proposals,
            "sent_proposals": sent_proposals,
            "mrr_eur": 4820 + CLIENT_PROFILE["price_eur"]
        },
        "leads": LEADS[:120],
        "client": CLIENT_PROFILE
    }

@app.get("/api/leads/search")
def search_leads(q: str = "", status: str = "ALL"):
    results = LEADS
    if status != "ALL":
        results = [l for l in results if l["status"] == status]
    if q.strip():
        ql = q.lower()
        results = [l for l in results if ql in l["company"].lower() or ql in l["industry"].lower() or ql in l["id"].lower()]
    return {"total_matched": len(results), "leads": results[:100]}

@app.post("/api/leads/{lead_id}/proposal")
def update_or_send_proposal(lead_id: str, payload: ProposalUpdate):
    for lead in LEADS:
        if lead["id"] == lead_id:
            lead["proposal_subject"] = payload.subject
            lead["proposal_body"] = payload.body
            if payload.send_now:
                lead["status"] = "Sent"
                AGENTS[1]["completed_today"] += 1
            return {"ok": True, "lead": lead}
    raise HTTPException(status_code=404, detail="Lead not found")

@app.post("/api/agents/{agent_id}/run")
def trigger_agent_cycle(agent_id: str):
    for agent in AGENTS:
        if agent["id"] == agent_id:
            agent["completed_today"] += 1
            sheet_res = sync_to_google_sheet()
            return {"ok": True, "agent": agent, "sheet_status": sheet_res}
    raise HTTPException(status_code=404, detail="Agent not found")

@app.post("/api/client/setup")
def save_client_setup(payload: ClientSetup):
    plan_map = {
        "Silver": {"price": 49, "img": 15, "copy": 10, "vid": 1},
        "Gold": {"price": 149, "img": 60, "copy": 40, "vid": 5},
        "Platinum": {"price": 349, "img": 200, "copy": 999, "vid": 15}
    }
    selected = plan_map.get(payload.plan, plan_map["Gold"])
    CLIENT_PROFILE["setup_complete"] = True
    CLIENT_PROFILE["company_name"] = payload.company_name
    CLIENT_PROFILE["industry"] = payload.industry
    CLIENT_PROFILE["website"] = payload.website
    CLIENT_PROFILE["brand_tone"] = payload.brand_tone
    CLIENT_PROFILE["brand_color"] = payload.brand_color
    CLIENT_PROFILE["plan"] = payload.plan
    CLIENT_PROFILE["price_eur"] = selected["price"]
    CLIENT_PROFILE["quotas"] = {
        "images_used": 0, "images_total": selected["img"],
        "copy_used": 0, "copy_total": selected["copy"],
        "videos_used": 0, "videos_total": selected["vid"]
    }
    return {"ok": True, "client": CLIENT_PROFILE}

@app.post("/api/client/suggestion")
def submit_client_suggestion(payload: ClientSuggestion):
    new_brief = {
        "id": f"BRF-0{len(CLIENT_PROFILE['brief_requests']) + 1}",
        "suggestion": payload.suggestion,
        "file_name": payload.file_name or "raw_brand_asset.png",
        "status": "Queued with Agent 03 (Clara)"
    }
    CLIENT_PROFILE["brief_requests"].insert(0, new_brief)
    AGENTS[2]["completed_today"] += 1
    return {"ok": True, "brief": new_brief}

@app.post("/api/client/topup")
def buy_micro_topup(payload: TopUpRequest):
    if payload.pack_type == "images_3_for_5eur":
        CLIENT_PROFILE["quotas"]["images_total"] += 3
        msg = "Added +3 AI Images (€5.00 micro-pack)"
    else:
        CLIENT_PROFILE["quotas"]["videos_total"] += 1
        msg = "Added +1 AI Promo Video (€12.00 micro-pack)"
    AGENTS[3]["completed_today"] += 1
    return {"ok": True, "message": msg, "quotas": CLIENT_PROFILE["quotas"]}

@app.post("/api/pm/daily-brief")
def send_pm_daily_brief(payload: DailyBriefRequest):
    sheet_status = sync_to_google_sheet()
    ready_count = sum(1 for l in LEADS if l["status"] == "Proposal Ready")
    sent_count = sum(1 for l in LEADS if l["status"] == "Sent")

    brief_text = (
        f"SENTINEL (AGENT 08 - PROJECT MANAGER) — DAILY EXECUTIVE BRIEF\n"
        f"Date: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}\n"
        f"Google Sheet Sync: {sheet_status['mode']}\n"
        f"------------------------------------------------------------\n"
        f"1. PIPELINE SNAPSHOT:\n"
        f"   - Total Leads in Pool: 1,000\n"
        f"   - Proposals Ready for Boss Review: {ready_count}\n"
        f"   - Proposals Sent: {sent_count}\n"
        f"   - Active Client ({CLIENT_PROFILE['company_name']}): {CLIENT_PROFILE['plan']} Plan (€{CLIENT_PROFILE['price_eur']}/mo)\n\n"
        f"2. AGENT POD PERFORMANCE TODAY:\n"
    )
    for a in AGENTS:
        brief_text += f"   - [{a['status']}] {a['name']} ({a['pod']}): {a['completed_today']} tasks done | Now: {a['current_task']}\n"

    smtp_host = os.getenv("SMTP_HOST")
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASS")

    email_sent = False
    email_note = "Preview generated (Configure SMTP_HOST, SMTP_USER, SMTP_PASS on Render to dispatch real email)"
    if smtp_host and smtp_user and smtp_pass:
        try:
            msg = MIMEMultipart()
            msg["From"] = smtp_user
            msg["To"] = payload.recipient_email
            msg["Subject"] = f"[Daily Agency Brief] 8/8 Agents Active | {ready_count} Proposals Ready"
            msg.attach(MIMEText(brief_text, "plain"))
            with smtplib.SMTP(smtp_host, int(os.getenv("SMTP_PORT", "587"))) as server:
                server.starttls()
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)
            email_sent = True
            email_note = f"Dispatched via SMTP to {payload.recipient_email}"
        except Exception as e:
            email_note = f"SMTP error: {str(e)}"

    return {
        "ok": True,
        "email_sent": email_sent,
        "email_note": email_note,
        "sheet_status": sheet_status,
        "brief_preview": brief_text
    }

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def serve_index():
    return FileResponse("static/index.html")
