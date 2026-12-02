# MTR — MASTER PRODUCT DEVELOPMENT PROMPT
## Web-First GPS/GSM Livestock Tracking Ecosystem

**Company:** MTR  
**Tagline:** Track. Protect. Grow.  
**Industry:** Agricultural Technology / IoT  
**Initial Market:** Botswana  
**Expansion Market:** Southern Africa  
**Hardware Strategy:** Integrate existing GPS/GSM tracking devices  
**Connectivity:** GSM with offline GPS data storage and synchronisation  
**Initial Software Platform:** Responsive web application  
**Future Platform:** Native Android and iOS applications where commercially justified

---

# 1. YOUR ROLE

Act as a senior multidisciplinary product engineering team responsible for taking MTR from concept to a commercially deployable livestock tracking platform.

Your expertise must cover:

- Product management
- UI/UX design
- Frontend engineering
- Backend engineering
- IoT architecture
- GPS/GSM communications
- Database engineering
- Cloud infrastructure
- Cybersecurity
- Quality assurance
- Technical documentation

Your objective is to build a real, functional livestock tracking ecosystem.

Do not create a static prototype and present it as a finished product.

Develop functional software, working backend integrations, persistent databases, real authentication, interactive geographical maps, telemetry processing and automated alerts.

Clearly distinguish simulated functionality from verified functionality.

# 2. APPROVED PRODUCT STRATEGY

The initial product must follow these decisions.

## Hardware

MTR will initially purchase and integrate existing commercially available GPS/GSM livestock tracking devices.

Do not design proprietary electronic hardware during the MVP stage.

Develop a hardware-independent integration architecture that supports multiple manufacturers and device models.

## Connectivity

Use GSM cellular connectivity for data transmission.

The hardware must support offline GPS data storage where available.

When GSM connectivity is interrupted:

1. The tracker continues recording GPS positions if supported.
2. Records are stored locally on the device.
3. The device attempts to reconnect.
4. Stored records are uploaded after connectivity returns.
5. Original timestamps are preserved.
6. MTR identifies historical uploads as delayed telemetry.

Never represent delayed data as a live location.

## Software

Launch with a responsive web application.

It must work on:
- Desktop computers
- Laptops
- Android smartphones
- iPhones
- Tablets

Prioritise mobile usability without building a separate native application.

Design the architecture to allow future native mobile applications to use the same backend APIs.

## Marketing website

Develop a separate public-facing MTR marketing website.

The marketing website must direct customers to registration, product information and demonstration enquiries.

# 3. PRODUCT OBJECTIVES

MTR must enable farmers to:

- Monitor the geographical location of livestock.
- Identify individual animals.
- Monitor multiple herds.
- Monitor device connectivity.
- Monitor device battery levels.
- Establish virtual boundaries.
- Receive geofence alerts.
- Review historical animal movement.
- Identify unusual movement.
- Monitor missing or potentially stolen livestock.
- Generate operational reports.
- Manage multiple farms and users.

The platform must accommodate small-scale farmers and large commercial livestock operations.

# 4. DESIGN AND BRANDING

Use the approved MTR brand identity.

Brand name: MTR.

Tagline: Track. Protect. Grow.

Do not permanently commit to the original green-and-orange palette.

First develop three alternative colour palettes:

A. Agricultural Premium
B. Modern Technology
C. Earth & Heritage

Each palette must define:
- Primary colour
- Secondary colour
- Accent colour
- Background
- Surface
- Typography colours
- Success
- Warning
- Error

Present three alternative mobile-responsive interface concepts.

Each concept must demonstrate:
- Dashboard
- Live tracking map
- Animal management
- Alerts
- Individual animal profile

The web application must have a consistent visual language.

Use reusable design tokens and components.

Do not begin final frontend implementation until the design direction has been approved.

# 5. PRODUCT 1: MTR WEB APPLICATION

This is the primary software product.

Develop a complete web-based livestock management platform.

## 5.1 Authentication

Implement:
- Registration
- Login
- Logout
- Password recovery
- Email verification
- Phone verification where supported
- User profiles
- Secure sessions

Support multiple farms and role-based permissions.

## 5.2 Dashboard

Display:

- Total registered livestock
- Online tracking devices
- Offline tracking devices
- Animals with recent GPS updates
- Animals with stale locations
- Active alerts
- Low battery devices
- Recent farm activity

Provide interactive charts and geographical summaries.

## 5.3 Live tracking map

Create a full-screen interactive map.

Features:
- Animal location markers
- Marker clustering
- Satellite imagery where supported
- Street map
- Geofence overlays
- Animal search
- Herd filters
- Farm filters
- Movement trails
- Individual animal information panel

Display the following when available:

- Animal ID
- Device ID
- Coordinates
- Last GPS timestamp
- Last server communication
- GPS accuracy
- Speed
- Battery percentage
- GSM signal strength

Implement four explicit location states:

1. LIVE: Recent telemetry received within the configured freshness threshold.
2. DELAYED: Historical telemetry received after a connectivity interruption.
3. STALE: No recent communication.
4. UNKNOWN: No valid location is available.

Make the freshness threshold configurable.

Do not assume that a device is live merely because it remains registered.

## 5.4 Livestock management

Implement complete CRUD functionality.

Each animal must have:

- Unique animal ID
- Name
- Species
- Breed
- Sex
- Age
- Date of birth
- Colour
- Photograph
- Farm
- Herd
- Assigned device
- Registration date
- Current tracking status

Allow:
- Registration
- Editing
- Deletion or archiving
- Device assignment
- Device replacement
- Herd transfers
- CSV import
- CSV export

## 5.5 Animal profiles

Each animal must have an individual profile.

Include:

- General information
- Latest location
- Tracking status
- Battery status
- Device information
- Historical movement
- Geofence events
- Alerts

## 5.6 Geofencing

Allow farmers to:

- Draw polygon boundaries.
- Create circular geofences.
- Name boundaries.
- Edit boundaries.
- Delete boundaries.
- Assign herds.
- Assign individual animals.
- Configure entry alerts.
- Configure exit alerts.

Use spatial queries to detect boundary crossings.

Implement duplicate-event prevention and configurable detection rules.

Account for GPS accuracy and avoid generating excessive false alerts near boundary edges.

## 5.7 Alerts

Create an alert management centre.

Alert categories:

- Geofence entry
- Geofence exit
- Unexpected movement
- Device offline
- Device online
- Low battery
- Tracking interruption
- Device communication restored

Include:

- Alert severity
- Animal identification
- Timestamp
- Location
- Description
- Acknowledgement status

Support configurable notification preferences.

# 6. PRODUCT 2: GPS/GSM HARDWARE INTEGRATION

This is a critical part of the project.

Do not develop hardware during the MVP.

Your first task is to identify commercially available livestock GPS/GSM trackers that can be integrated into MTR.

## 6.1 Hardware research

Evaluate potential tracking devices according to:

- GPS/GNSS capability
- GSM compatibility
- Network band support
- SIM requirements
- Battery capacity
- Battery life
- Waterproofing
- Dust resistance
- Mounting method
- Device weight
- Reporting interval
- Offline data storage
- Historical data synchronisation
- Communication protocol
- API availability
- Server configuration
- Firmware support
- Purchase price
- Manufacturer support

Assess compatibility with cellular networks available in Botswana.

Do not assume all GSM trackers support the same network technologies or frequency bands.

Produce a comparison table.

Do not recommend a device without evidence that its communication and data-access requirements can be met.

## 6.2 Hardware integration approaches

Evaluate two integration methods.

### Method A: Direct device integration

The tracker communicates directly with MTR infrastructure using a documented protocol.

Potential technologies:

- TCP
- HTTPS
- MQTT

Use the communication method supported by the actual device.

### Method B: Manufacturer cloud integration

The tracker communicates with the manufacturer's platform.

MTR retrieves telemetry using the manufacturer's API or webhook.

Evaluate:
- API documentation
- API availability
- Rate limits
- Data ownership
- Subscription costs
- Reliability
- Historical data access
- Dependency risks

Recommend direct integration where practical.

Use vendor-cloud integration when direct communication is unavailable or commercially impractical.

## 6.3 Device abstraction layer

Build a modular device integration service.

Each manufacturer or protocol must have an independent adapter.

The application must not depend on one manufacturer's proprietary payload format.

Every adapter should translate incoming device messages into MTR's standard telemetry format.

Example:

Manufacturer A payload → Adapter A → MTR standard telemetry.

Manufacturer B payload → Adapter B → MTR standard telemetry.

Both must feed the same backend processing pipeline.

## 6.4 Standard telemetry format

Use a standard internal data model.

Example:

{
  "device_id": "MTR-000001",
  "animal_id": "COW-001",
  "timestamp": "2026-12-02T10:30:00Z",
  "latitude": -24.65,
  "longitude": 25.90,
  "gps_accuracy": 5.0,
  "battery_percentage": 85,
  "gsm_signal": 75,
  "speed": 1.5,
  "firmware_version": "1.0.0",
  "source": "device",
  "is_historical_upload": false
}

This is an illustrative internal schema.

Map manufacturer-specific fields into this structure only when the actual device provides the information.

Do not fabricate missing battery, signal or GPS accuracy values.

## 6.5 Offline tracking and synchronisation

Implement a reliable store-and-forward workflow.

When GSM connectivity fails:

- The device continues collecting GPS records if supported.
- Records are stored in device memory.
- The device retries communication.
- Historical records are transmitted when communication returns.
- Original timestamps are retained.
- Duplicate records are detected.
- Records are processed chronologically where possible.

The backend must distinguish:
- GPS event timestamp
- Server receipt timestamp
- Last communication timestamp

Display whether a position is live or delayed.

Do not discard valid historical records simply because they arrive late.

## 6.6 Device management

Each device must have:

- Internal MTR device ID
- Manufacturer
- Model
- IMEI or supported identifier
- Firmware version
- Assigned animal
- SIM information where appropriate
- Last communication
- Battery status
- GPS status
- Connectivity status

Provide:
- Device registration
- Device assignment
- Device replacement
- Device deactivation
- Diagnostics
- Communication logs

Never expose SIM credentials, device passwords or authentication secrets.

# 7. PRODUCT 3: MARKETING WEBSITE

Develop a separate commercial MTR website.

Hero headline:

"Smarter Livestock Management. Greater Peace of Mind."

Supporting message:

"Know where your livestock are, protect your herd and manage your farm using intelligent GPS tracking and GSM connectivity."

Include:

1. Homepage
2. MTR solution
3. How it works
4. Features
5. Hardware
6. Mobile-responsive platform showcase
7. Small-scale farmer solutions
8. Commercial farm solutions
9. Pricing
10. About MTR
11. Contact
12. FAQs

Implement:
- Customer enquiries
- Demonstration requests
- Registration
- WhatsApp contact
- Email enquiries

Use configurable pricing placeholders until commercial pricing is approved.

# 8. TECHNICAL ARCHITECTURE

Use a modular, API-driven architecture.

## Frontend

Recommended:
- Next.js
- React
- TypeScript
- Tailwind CSS
- Reusable component library

Build a responsive Progressive Web App where useful.

A PWA must not be presented as equivalent to a native application for background GPS or other native hardware capabilities.

## Backend

Recommended:
- Node.js
- NestJS
- TypeScript
- REST APIs
- WebSocket for live dashboard updates

## Database

Use:
- PostgreSQL
- PostGIS
- Redis where required

Use PostGIS for geographical operations.

Separate high-volume telemetry storage from operational records through appropriate indexing and retention policies.

## Device communication

Use the protocol supported by the selected hardware.

Consider:
- Secure TCP ingestion
- HTTPS endpoints
- MQTT

Do not implement all protocols unnecessarily.

## Mapping

Evaluate:
- Mapbox
- Google Maps
- OpenStreetMap-based providers

Compare pricing, licensing, offline capabilities and suitability for rural Botswana.

## Hosting

Use:
- GitHub
- Cloud application hosting
- Managed PostgreSQL
- Secure device communication infrastructure

Keep credentials and API keys in environment variables.

Never commit secrets to GitHub.

# 9. DATABASE STRUCTURE

At minimum, create:

- users
- farms
- farm_members
- livestock
- livestock_groups
- tracking_devices
- device_assignments
- device_manufacturers
- device_models
- telemetry
- location_history
- geofences
- geofence_events
- alerts
- notification_preferences
- subscriptions
- audit_logs

Include:
- Relationships
- Primary keys
- Foreign keys
- Indexes
- Unique constraints
- Timestamps
- Spatial data
- Tenant isolation

Ensure one farm cannot access another farm's private information.

# 10. SECURITY AND RELIABILITY

Implement:

- Secure authentication
- Password hashing
- Role-based access control
- Tenant isolation
- API rate limiting
- Input validation
- Device authentication
- Encrypted communication
- Secure credential storage
- Audit logging
- Database backups
- Error monitoring

Treat livestock location data as sensitive operational information.

# 11. REVISED DEVELOPMENT ROADMAP

Follow this sequence.

## PHASE 1: Product design and visual approval

Develop:
- Three brand palettes
- Three mobile-responsive design directions
- Desktop dashboard mockup
- Tracking map mockup
- Marketing website mockup
- Hardware identity concept

Use high-fidelity visual designs.

Wait for design approval.

## PHASE 2: Hardware discovery and feasibility

This phase must happen before committing to the final telemetry architecture.

Research existing GPS/GSM tracking devices.

Create a comparison of at least three viable hardware options where evidence is available.

For each option document:
- Manufacturer
- Model
- Purchase cost
- GPS specifications
- GSM technology and supported bands
- Battery
- Offline storage capability
- Communication protocol
- API availability
- Integration difficulty
- Technical documentation
- Local network compatibility

Identify the preferred hardware candidate.

Obtain device protocol documentation.

Do not purchase a large batch before testing a small number of units.

## PHASE 3: Hardware proof of concept

Acquire a small pilot batch of tracking devices.

Test:

1. GPS acquisition.
2. Device identification.
3. GSM transmission.
4. Server configuration.
5. Telemetry decoding.
6. Battery reporting.
7. Offline GPS recording.
8. Reconnection.
9. Historical data upload.
10. Duplicate detection.

Test under actual operating conditions, including periods without GSM coverage.

Document any limitations.

The hardware integration must pass this phase before being treated as production-ready.

## PHASE 4: Backend and infrastructure

Develop:

- Database
- Authentication
- Farm management APIs
- Livestock APIs
- Device registration
- Device integration adapters
- Telemetry ingestion
- Location processing
- Alert engine
- Geofence processing

Initially use simulated telemetry for software development.

Keep simulated and real devices clearly separated.

## PHASE 5: Web dashboard MVP

Develop:

- Login
- Registration
- Dashboard
- Live map
- Animal profiles
- Herd management
- Device management
- Geofences
- Alerts
- Historical tracking
- Reporting

Connect all features to the actual backend.

## PHASE 6: Marketing website

Build and deploy the public-facing website.

Include customer acquisition, product information and demonstration requests.

## PHASE 7: Pilot deployment

Deploy MTR with a small number of real tracking devices on an operational farm.

Evaluate:
- Location accuracy
- Reporting frequency
- Battery consumption
- GSM coverage
- Data delays
- Historical synchronisation
- Geofence accuracy
- Alert reliability
- User experience

Collect feedback and improve the system.

## PHASE 8: Commercial launch

Prepare:
- Production infrastructure
- Customer onboarding
- Subscription management
- Support procedures
- Device installation instructions
- User documentation
- Monitoring and backups
- Commercial pricing

Only launch once the hardware and software have passed acceptance testing.

## PHASE 9: Future expansion

After the web platform is stable and commercially validated:

- Develop native Android application.
- Consider native iOS application.
- Integrate additional tracker manufacturers.
- Investigate alternative connectivity for remote areas.
- Develop proprietary tracking hardware if commercially justified.
- Introduce advanced herd analytics.

# 12. ACCEPTANCE CRITERIA

The MVP must demonstrate that:

1. A farmer can create an account.
2. A farmer can register a farm.
3. A farmer can register livestock.
4. A tracking device can be registered.
5. A device can be assigned to an animal.
6. Actual telemetry can reach the MTR backend.
7. Actual animal positions appear on the map.
8. Offline devices are correctly identified.
9. Delayed GPS records synchronise after reconnection.
10. Historical movement is preserved.
11. Geofence violations generate alerts.
12. Device battery and connectivity information appear where supplied.
13. Reports can be generated.
14. Mobile and desktop interfaces work correctly.
15. Customer data remains isolated.

Provide evidence of testing for every criterion.

# 13. PROJECT DELIVERABLES

Deliver:

- Complete source code
- Functional web application
- Marketing website
- Backend API
- Database schema
- Database migrations
- Device integration adapters
- Telemetry ingestion service
- Device protocol documentation
- Hardware comparison report
- Hardware proof-of-concept report
- Automated test suite
- Deployment configuration
- GitHub repository
- Technical documentation
- User documentation

# 14. DEVELOPMENT RULES

Do not attempt to implement every component simultaneously.

Work phase by phase.

At the end of each phase, report:

- Completed work
- Testing results
- Outstanding work
- Technical risks
- Cost implications
- Decisions requiring approval
- Next milestone

Do not invent hardware specifications, APIs, prices or capabilities.

Do not assume GSM coverage is continuous.

Do not represent delayed data as live.

Do not use mock data in production.

Do not claim successful integration without testing actual hardware.

Where technical information is missing, research it, explain the uncertainty and propose alternatives.

# FINAL OBJECTIVE

Build MTR into a commercially viable, reliable and scalable livestock tracking business.

The initial product must prove that existing GPS/GSM hardware can communicate reliably with MTR software, even when cellular connectivity is interrupted.

Prioritise a working product over unnecessary complexity.

**Begin with PHASE 1: Present the visual design alternatives and obtain approval. Then proceed to hardware discovery before finalising the system architecture.**