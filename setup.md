# SMS → Claude → Notion Link Organizer
## Setup Guide

---

## What You're Building

Text any link to a phone number → Claude reads the page, writes a summary, picks a category → new row appears in your Notion database automatically.

**Total setup time: ~25 minutes**  
**Monthly cost: ~$1–2 (Twilio number only)**

---

## Step 1: Create Your Notion Database

1. Open Notion and create a new page called **"Reading List"**
2. Add a database (full page) with these exact properties:

| Property Name | Type |
|---|---|
| Title | Title (default) |
| URL | URL |
| Summary | Text |
| Category | Select |
| Date Saved | Date |
| Source | Text |

3. Pre-populate the **Category** select options:
   - AI / Tech
   - Business
   - Science
   - Politics
   - Culture
   - Finance
   - Health
   - Other

4. Get your **Notion Integration Token**:
   - Go to [notion.so/my-integrations](https://notion.so/my-integrations)
   - Click **New Integration** → name it "Link Organizer"
   - Copy the **Internal Integration Token** (starts with `secret_...`)
   - Back in your database, click **...** → **Add connections** → select your integration

5. Get your **Database ID**:
   - Open the database in your browser
   - The URL looks like: `notion.so/[workspace]/[DATABASE_ID]?v=...`
   - Copy the 32-character string before the `?`

---

## Step 2: Get a Twilio Number

1. Sign up at [twilio.com](https://twilio.com) (free trial gives you ~$15 credit)
2. Go to **Phone Numbers → Buy a Number**
3. Search for a US number with SMS capability → Buy it (~$1/month)
4. Note down:
   - Your **Twilio Account SID**
   - Your **Twilio Auth Token**
   - Your **Twilio Phone Number**

---

## Step 3: Set Up Make (Integromat)

Sign up free at [make.com](https://make.com)

### Create a new Scenario with these 3 modules:

---

### Module 1: Twilio — Watch Incoming SMS

1. Add module → search **Twilio** → select **Watch Incoming Messages**
2. Connect your Twilio account (paste Account SID + Auth Token)
3. Select your Twilio phone number
4. This creates a webhook URL — copy it
5. In Twilio dashboard: go to your phone number → **Messaging** → set "A message comes in" webhook to this URL

---

### Module 2: HTTP — Call Claude API

1. Add module → search **HTTP** → select **Make a Request**
2. Configure:

**URL:**
```
https://api.anthropic.com/v1/messages
```

**Method:** POST

**Headers:**
```
x-api-key: [YOUR ANTHROPIC API KEY]
anthropic-version: 2023-06-01
content-type: application/json
```

**Body (Raw / JSON):**
```json
{
  "model": "claude-sonnet-4-20250514",
  "max_tokens": 1000,
  "messages": [
    {
      "role": "user",
      "content": "You are a reading list assistant. The user has texted you this URL: {{1.body}}\n\nFetch the page and return ONLY a JSON object with NO additional text, no markdown, no backticks. The JSON must have exactly these fields:\n{\n  \"title\": \"Article title\",\n  \"summary\": \"One sentence (max 25 words) describing what this article is about\",\n  \"category\": \"One of: AI / Tech, Business, Science, Politics, Culture, Finance, Health, Other\"\n}\n\nIf the URL is not accessible, use the URL itself to infer title and category, and set summary to 'Could not fetch page content.'"
    }
  ]
}
```

> **Note:** `{{1.body}}` is Make's variable for the SMS text content from Module 1.

3. Parse the response:
   - After the HTTP module, add a **JSON → Parse JSON** module
   - Input: `{{2.data.content[].text}}` (the text block from Claude's response)

---

### Module 3: Notion — Create a Database Item

1. Add module → search **Notion** → select **Create a Database Item**
2. Connect Notion (paste your Integration Token)
3. Select your **Reading List** database
4. Map the fields:

| Notion Field | Value |
|---|---|
| Title | `{{3.title}}` |
| URL | `{{1.body}}` |
| Summary | `{{3.summary}}` |
| Category | `{{3.category}}` |
| Date Saved | `{{now}}` |
| Source | `SMS` |

---

## Step 4: Test It

1. Click **Run Once** in Make
2. Text any article URL to your Twilio number
3. Check your Notion database — a new row should appear within ~15 seconds

---

## Step 5: Turn It On

1. In Make, toggle the scenario to **Active**
2. Set the schedule to **Instantly** (watches for new SMS in real time)

---

## Tips

- **Add context in your text:** You can text `[URL] save for later` and the message body will still work — Claude will extract the URL from it. Or keep the prompt simple and just send raw URLs.
- **Multiple links at once:** The current setup handles one link per SMS. For batches, paste them here in Claude chat and I'll organize them for you into a table you can paste into Notion.
- **Notion views:** Set up a filtered view by Category so you can browse just "AI / Tech" or "Business" articles.
- **Weekly digest:** Once you have 20+ links saved, come back to Claude and say "summarize my Notion reading list" — I can pull it and give you a digest.

---

## Your API Keys Checklist

- [ ] Anthropic API key → [console.anthropic.com](https://console.anthropic.com)
- [ ] Notion Integration Token
- [ ] Notion Database ID
- [ ] Twilio Account SID + Auth Token + Phone Number

---

*Built with Make + Claude API + Twilio + Notion*
