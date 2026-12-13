# noticesync
AI-powered academic notice intelligence platform built using AWS

### APP DEMO URL:
[Click here to view NoticeSync](https://main.d2fb82oib1okrd.amplifyapp.com/)

### PROJECT VIDEO
[Click here to view Project Video](https://drive.google.com/file/d/1FwFSsdH8ZpGAl3LnISOWAlm-NSJ2yEtv/view?usp=drivesdk)
# Notice Sync

> Deadlines and room changes shouldn't get buried in group chats. Notice Sync turns messy announcements into structured, dated, targeted alerts, with a human approving everything before it is sent.

![AWS](https://img.shields.io/badge/Built%20on-AWS-FF9900?logo=amazonaws&logoColor=white)
![Serverless](https://img.shields.io/badge/Architecture-Serverless-blueviolet)


---

## Problem

Important notices such as assignment deadlines, exam schedules and room changes are scattered across WhatsApp groups, emails and physical notice boards. Students miss them, class representatives re-type and forward the same message again and again, and faculty can't tell whether a change actually reached everyone.
Non-teaching staff also face difficulties keeping track of duty schedules, shift changes, administrative announcements, maintenance responsibilities and event-related assignments.

Fragmented communication can lead to missed duties, scheduling conflicts and operational delays

**Who it affects:** students, class representatives, club members, faculty and non-teaching staff, including administrative, laboratory, maintenance and support personnel.

## Our Solution

Notice Sync is a notice hub. A class rep, faculty member or club lead **pastes text or uploads a photo/PDF** of a notice. The system:

1. **Extracts** the key details (type, date, time, room, subject/club, target audience) using AI.
2. Asks a **human to review and approve** the draft.
3. **Schedules reminders** and sends them **only to the groups concerned**.
4. If a room or deadline changes later, sends an **urgent change alert** and shows **who has seen it**.

### Key Features

-  **Paste-a-notice reminders:** a dated reminder goes only to the relevant classes and clubs
-  **Personal feed:** one feed per student, built from the clubs and classes they follow
-  **Change alerts:** when a room or deadline moves, everyone affected is told what changed (e.g. `Room 204 → Lab 3`)
-  **Seen-by tracking:** a "Got it" tap lets reps see who has and hasn't acknowledged a change
-  **Human-in-the-loop:** nothing is sent until a person approves it
-  **Bilingual alerts:** Bilingual versions via Amazon Translate [English/Hindi]
-  **Photo/PDF support:** read notices from images and scanned documents

## Architecture

```

notice-sync (AWS architecture)
├── frontend
│   ├── CloudFront                 # HTTPS delivery
│   └── S3                         # Hosts React PWA
│       ├── manifest.webmanifest   # Installable app metadata
│       └── service-worker.js      # Receives and displays notifications
├── auth-and-api
│   ├── Cognito                    # Login + roles
│   ├── API Gateway                # REST API
│   └── Lambda                     # Submit, approve, subscribe, acknowledge
├── notice-processing
│   ├── S3                         # Uploaded notices
│   ├── Textract                   # Reads photos and scanned PDFs
│   └── Bedrock                    # Extracts structured notice data
├── scheduling-and-delivery
│   ├── EventBridge Scheduler      # Triggers reminders
│   └── Lambda                     # Finds recipients and sends Web Push
│       └── Web Push + VAPID       # Browser push delivery protocol
├── database
│   └── DynamoDB
│       ├── Notices
│       ├── Groups
│       ├── Subscriptions
│       ├── PushSubscriptions      # Device push endpoints and keys
│       └── Acknowledgements
└── monitoring
    └── CloudWatch                 # Logs and monitoring

```

## AWS Services Used

| Service | Role in Notice Sync |
|---|---|
| **Amazon S3** | Stores uploaded notices and hosts the frontend |
| **Amazon CloudFront** | Delivers the front over HTTPS |
| **Amazon API Gateway** | REST API for the web app endpoints |
| **Amazon Lambda** | Business logic: submit, approve, acknowledge |
| **Amazon Bedrock** | Extracts structured data from notices, drafts reminder text, summarises changes |
| **Amazon DynamoDB** | Stores notices, versions, groups, subscriptions and acknowledgements |
| **EventBridge Scheduler** | Creates one-time reminders at exact times |
| **S3** | Stores uploaded notices and hosts the frontend |
| **Amazon Textract** | Reads photos of notice boards and scanned PDFs |
| **Step Functions** | Orchestrates extract → approval → schedule → send, with a wait-for-approval step |
| **Amazon Cognito** | Handling authentication with roles (student, rep, faculty) |
| **React** | Builds the frontend interface |
| **Progressive Web App(PWA)** | Makes Notice Sync installable on supported devices |
| **Service Worker** | Receives background push events and display notifications |
| **Web App Manifest** | Defines the app name, icons and installation metadata |
| **Web Push API** | Allows users to subscribe to push notifications |
| **Notifications API** | Displays notifications on supported devices |
| **VAPID** | Authenticates the application when sending Web  |
| **SES** | Email reminders and weekly digests |
| **Comprehend** | Language detection and entity hints |
| **Translate** | Bilingual language alerts |
| **CloudFront + WAF** | Fast, protected frontend delivery |
| **CloudWatch / X-Ray** | Monitoring and tracing |
| **KMS** | Encryption of stored notices |

## How It Works

1. **Submit a notice:** A representative or faculty member pastes announcement text or uploads a notice image/PDF. Uploaded files are stored in Amazon S3.
2. **Extract:** TAmazon Textract reads text from images and scanned PDFs. Amazon Bedrock processes the extracted content and returns structured information such as the notice type, date, time, room, subject and intended audience.
3. **Approve:** An authorized person reviews the extracted information alongside the original notice. Uncertain or potentially misread fields are highlighted for manual verification.
4. **Schedule:** Once approved, Amazon EventBridge Scheduler creates scheduled reminder events, such as three days, one day and two hours before a deadline.
5. **Subscribe to Notifications:** Students grant notification permission through the PWA. Their browser creates a Web Push subscription containing an endpoint and encryption keys, which are stored in DynamoDB.
6. **Deliver Notifications:** When a scheduled reminder is triggered, Lambda retrieves the relevant recipients and sends Web Push notifications using VAPID credentials. The service worker receives the push event and displays the notification on the student's device
7. **Detect changes:** When an updated notice matches an existing notice, the system stores it as a new version and highlights the differences. An urgent notification is sent to affected students.
8. **Track:** each alert contains a link, and tapping "Got it" writes an acknowledgement to DynamoDB.

### Data Model

| Table | Key Attributes |
|---|---|
| Users | `userId`, `name`, `role`, `department`, `semester`, `section` |
| Notices | `noticeId`, `version`, `title`, `type`, `description`, `dateTime`, `endDateTime` (optional), `venue` (optional), `audienceGroups`, `status`, `sourceFile`, `eventCategory` |
| Groups | `groupId`, `name` |
| Permissions | `userId`, `groupIds` (controls group access and personalized feeds) |
| BrowserNotifications | `userId`, `endpoint`, `encryptionKeys` |
| Acknowledgements | `noticeId#version`, `userId`, `acknowledgedAt` |
| StaffSchedules | `scheduleId`, `staffId`, `duty`, `startDateTime`, `endDateTime`, `location` |

## Table Responsibilities

| Table | Function |
|---|---|
| Users | Stores user profiles and roles. |
| Notices | Stores announcements, event information, approval status and revision history. |
| Groups | Organizes students and staff into classes, departments and clubs. |
| Permissions | Determines which groups and notices a user can access. |
| BrowserNotifications | Stores browser registration details required for push notifications. |
| Acknowledgements | Tracks which users have acknowledged each notice version. |
| StaffSchedules | Stores assigned staff duties, timings and locations. |

## User Roles

| Role | Login Portal |
|---|---|
| Student | Student |
| Teaching Staff | Faculty |
| Non-Teaching Staff | Rep |

Semester and section attributes apply to students, while duty schedules apply to staff. Access is controlled through user roles and group permissions.

## Priority-Based Notification Scheduling

| Event Category | Notification Lead Time | Notification Frequency | Total Reminders |
|---|---|---|---|
| NORMAL | 60 minutes | 60 minutes | 1 |
| URGENT | 180 minutes | 60 minutes | 3 |

EventBridge Scheduler triggers AWS Lambda, which retrieves authorized recipients and delivers browser push notifications using Web Push and VAPID.

- **NORMAL:** Notification one hour before the event.
- **URGENT:** Notifications three hours, two hours and one hour before the event.

Reminder intervals are defined in the backend rather than stored separately in DynamoDB.

If an event is rescheduled or cancelled, outdated notification schedules are updated or removed.

All notices, event categories and extracted timings require human approval before publication and notification scheduling.


## Project Structure

```
NoticeSync/
│
├── frontend/
│   ├── index.html          # Main application structure and UI
│   ├── style.css           # Styling, layout and responsive design
│   └── script.js           # Frontend logic and interactions
│
backend/
│
├── config.py
├── requirements.txt
│
├── functions/
│   ├── acknowledge/
│   │   └── handler.py
│   ├── approve/
│   │   └── handler.py
│   ├── getAcknowledgments/
│   │   └── handler.py
│   ├── getEvents/
│   │   └── handler.py
│   ├── getNotices/
│   │   └── handler.py
│   ├── getUser/
│   │   └── handler.py
│   ├── managePermissions/
│   │   └── handler.py
│   ├── manageStaffSchedules/
│   │   └── handler.py
│   ├── registerBrowser/
│   │   └── handler.py
│   ├── reject/
│   │   └── handler.py
│   ├── reviseNotice/
│   │   └── handler.py
│   ├── sendNotification/
│   │   └── handler.py
│   └── submit/
│       └── handler.py
│
├── shared/
│   ├── authorization.py
│   ├── bedrock.py
│   ├── database.py
│   ├── notification.py
│   ├── response.py
│   ├── scheduler.py
│   └── validation.py
│
├── tests/
│
└── workflows/
│   ├── noticeProcessing.asl.json
│   └── noticeRevision.asl.json
├── .gitignore
├── infra/                 # AWS CDK
├── prompts/               # Bedrock extraction prompts
├── docs/                  # Architecture diagrams and screenshots
└── README.md
```

## Getting Started

### Prerequisites

- An AWS account with access to **Amazon Bedrock** (enable the model you use in the Bedrock console)
- [AWS CLI](https://aws.amazon.com/cli/) configured (`aws configure`)
- Node.js 18+ and npm
- AWS CDK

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

## Team Members & Contributions

NoticeSync was developed collaboratively as part of AWS CodeQuest 2026.

| Team Member | Contributions | GitHub |
|-------------|---------------|---|
| Aaryan Aditya Das | Backend Development | [@aarx09](https://github.com/aarx09) |
| Shreya Mondal | Backend Development | [@shreya-mondal26](https://github.com/shreya-mondal26) |
| Aakanksha Kishore | Backend Development, Frontend Design & Development | [@Aakanksha-2025](https://github.com/Aakanksha-2025) |
| Hemakshi Rout | Backend Development, Frontend Design & Development |  [@hemakshii15](https://github.com/hemakshii15) |

### Backend Development
*Aaryan Aditya Das, Shreya Mondal, Hemakshi Rout and Aakanksha Kishore*

- Backend architecture and business logic
- Python and AWS Lambda development
- Database management
- API development and integration
- Authentication and authorization
- Notice processing and management

### Frontend Design & Development
*Aakanksha Kishore and Hemakshi Rout*

- User interface and user experience design
- Responsive website development
- Role-based dashboards
- Interactive components and navigation
- Notice management interface

---

<p align="center">>Track 2: Notice Radar</strong></p>
<p align="center">Built collaboratively with innovation, creativity and teamwork for AWS CodeQuest 2026.</strong></p>
