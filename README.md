# noticesync
AI-powered academic notice intelligence platform built using AWS
# Notice Sync

> Deadlines and room changes shouldn't get buried in group chats. Notice Sync turns messy announcements into structured, dated, targeted alerts, with a human approving everything before it is sent.

![AWS](https://img.shields.io/badge/Built%20on-AWS-FF9900?logo=amazonaws&logoColor=white)
![Serverless](https://img.shields.io/badge/Architecture-Serverless-blueviolet)
![Status](https://img.shields.io/badge/Status-In%20Development-yellow)

---

## 📌 Problem

Important notices such as assignment deadlines, exam schedules and room changes are scattered across WhatsApp groups, emails and physical notice boards. Students miss them, class representatives re-type and forward the same message again and again, and faculty can't tell whether a change actually reached everyone.

**Who it affects:** students, class representatives, club members and faculty.

## 💡 Our Solution

Notice Sync is a notice hub. A class rep, faculty member or club lead **pastes text or uploads a photo/PDF** of a notice. The system:

1. **Extracts** the key details (type, date, time, room, subject/club, target audience) using AI.
2. Asks a **human to review and approve** the draft.
3. **Schedules reminders** and sends them **only to the groups concerned**.
4. If a room or deadline changes later, sends an **urgent change alert** and shows **who has seen it**.

### Key Features

- 📝 **Paste-a-notice reminders:** a dated reminder goes only to the relevant classes and clubs
- 📰 **Personal feed:** one feed per student, built from the clubs and classes they follow
- 🚨 **Change alerts:** when a room or deadline moves, everyone affected is told what changed (e.g. `Room 204 → Lab 3`)
- 👀 **Seen-by tracking:** a "Got it" tap lets reps see who has and hasn't acknowledged a change
- ✅ **Human-in-the-loop:** nothing is sent until a person approves it
- 🌐 **Multi-language alerts:** regional-language versions via Amazon Translate
- 🖼️ **Photo/PDF support:** read notices from images and scanned documents

## 🏗️ Architecture

```
notice-sync (AWS architecture)
├── frontend
│   ├── CloudFront + WAF          # fast, protected delivery
│   └── S3                        # hosts the React app
├── auth-and-api
│   ├── Cognito                   # login + roles (student, rep, faculty, admin)
│   ├── API Gateway               # REST API for the web app
│   └── Lambda                    # submit, approve, subscribe, acknowledge
├── workflow                      # orchestrated by Step Functions
│   ├── 1-extract
│   │   ├── S3                    # stores uploaded notices
│   │   ├── Textract              # reads photos and scanned PDFs
│   │   ├── Comprehend            # language + entity detection
│   │   └── Bedrock (Claude)      # structured data + confidence score
│   ├── 2-approve                 # human reviews and approves the draft
│   ├── 3-schedule
│   │   └── EventBridge Scheduler # reminders at exact times
│   └── 4-deliver
│       ├── SNS                   # group-wise SMS/push fan-out
│       ├── SES                   # email reminders and digests
│       └── Translate             # regional-language alerts
├── database
│   └── DynamoDB
│       ├── Notices
│       ├── Groups
│       ├── Subscriptions
│       └── Acknowledgements
└── security-and-monitoring
    ├── KMS                       # encryption of stored notices
    └── CloudWatch / X-Ray        # monitoring and tracing
```

> 📎 *Replace this with an exported architecture diagram image in `/docs` once finalised.*

## ☁️ AWS Services Used

| Service | Role in Notice Sync |
|---|---|
| **API Gateway** | REST API for the web app |
| **Lambda** | Business logic: submit, approve, subscribe, acknowledge |
| **Amazon Bedrock** | Extracts structured data from notices, drafts reminder text, summarises changes |
| **DynamoDB** | Stores notices, versions, groups, subscriptions and acknowledgements |
| **EventBridge Scheduler** | Creates one-time reminders at exact times |
| **S3** | Stores uploaded notices and hosts the frontend |
| **Textract** | Reads photos of notice boards and scanned PDFs |
| **Step Functions** | Orchestrates extract → approval → schedule → send, with a wait-for-approval step |
| **Cognito** | Authentication with roles (student, rep, faculty, admin) |
| **SNS** | Group-wise fan-out of SMS/push notifications |
| **SES** | Email reminders and weekly digests |
| **Comprehend** | Language detection and entity hints |
| **Translate** | Regional-language alerts |
| **CloudFront + WAF** | Fast, protected frontend delivery |
| **CloudWatch / X-Ray** | Monitoring and tracing |
| **KMS** | Encryption of stored notices |

## 🔄 How It Works

1. **Submit:** a rep pastes text or uploads a notice (image/PDF/email). Files are stored in S3.
2. **Extract:** Textract reads images/PDFs, Comprehend detects the language, and Bedrock returns structured data with a confidence score.
3. **Approve:** a person reviews the extracted draft next to the original notice. Uncertain dates are highlighted.
4. **Schedule:** EventBridge Scheduler creates reminders (e.g. 3 days, 1 day and 2 hours before a deadline).
5. **Deliver:** SNS topics (one per class/club) fan out to subscribers; SES sends email; Translate adds language versions.
6. **Detect changes:** a new notice matching an existing one (same course and type) is stored as a new version, the difference is shown, and an urgent alert is sent.
7. **Track:** each alert contains a link, and tapping "Got it" writes an acknowledgement to DynamoDB.

## 🗄️ Data Model

| Table | Key attributes |
|---|---|
| **Notices** | `noticeId`, `version`, `type`, `dateTime`, `room`, `audienceGroups`, `status` (draft/approved), `sourceFile` |
| **Groups** | `groupId`, `name` (e.g. "CSE-3A", "Robotics Club") |
| **Subscriptions** | `userId` → `groupIds` (builds the personal feed) |
| **Acknowledgements** | `noticeId#version`, `userId`, `seenAt` |

## 🛡️ Responsible Design

- **A human approves every notice before it is sent.** AI can misread dates (e.g. `03/04` vs `04/03`), so low-confidence fields are flagged for the reviewer.
- **No private chat access.** Notice Sync only processes notices that someone explicitly pastes or uploads.
- Stored notices are encrypted with KMS, and access is controlled by Cognito roles.

## 📁 Project Structure

```
notice-sync/
├── frontend/          # Web app (hosted on S3 + CloudFront)
├── backend/
│   ├── functions/     # Lambda handlers (submit, approve, subscribe, acknowledge)
│   └── workflows/     # Step Functions state machine definition
├── infra/             # IaC (AWS CDK / SAM / CloudFormation)
├── prompts/           # Bedrock extraction and summary prompts
├── docs/              # Architecture diagram, screenshots
└── README.md
```

> ✏️ *Adjust this to match your actual folder layout.*

## 🚀 Getting Started

### Prerequisites

- An AWS account with access to **Amazon Bedrock** (enable the model you use in the Bedrock console)
- [AWS CLI](https://aws.amazon.com/cli/) configured (`aws configure`)
- Node.js 18+ and npm
- AWS CDK or SAM CLI (whichever your `infra/` uses)

### Installation

```bash
# Clone the repository
git clone https://github.com/<your-username>/notice-sync.git
cd notice-sync

# Install dependencies
npm install

# Deploy the backend
cd infra
npm install
cdk bootstrap   # first time only
cdk deploy

# Run the frontend locally
cd ../frontend
npm install
npm start
```

### Configuration

Create a `.env` file in `frontend/` with the values printed after deployment:

```
REACT_APP_API_URL=<API Gateway URL>
REACT_APP_USER_POOL_ID=<Cognito User Pool ID>
REACT_APP_USER_POOL_CLIENT_ID=<Cognito App Client ID>
REACT_APP_REGION=<AWS region>
```

> ⚠️ Never commit `.env` files or AWS credentials.

## 🗺️ Roadmap

- [x] Project idea and architecture
- [ ] **Phase 1:** paste text → Lambda + Bedrock extraction → DynamoDB → review screen
- [ ] **Phase 2:** approve → EventBridge Scheduler → SNS/SES delivery
- [ ] **Phase 3:** Cognito login, group subscriptions, personal feed
- [ ] **Phase 4:** versioning, change diff, seen-by tracking
- [ ] **Phase 5:** Textract (photos/PDFs), Step Functions workflow, Translate, `.ics` calendar export
- [ ] **Phase 6:** CloudFront + WAF, monitoring, demo data

## 👥 Team

| Name | Role | GitHub |
|---|---|---|
| _Your Name_ | _e.g. Backend / AWS_ | [@username](https://github.com/username) |
| _Teammate_ | _e.g. Frontend_ | [@username](https://github.com/username) |
| _Teammate_ | _e.g. AI / Prompts_ | [@username](https://github.com/username) |

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

<p align="center">Built with ☁️ on AWS for <strong>Track 2: Notice Radar</strong></p>
