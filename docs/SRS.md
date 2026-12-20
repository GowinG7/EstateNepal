# Estate Nepal
## Software Requirements Specification and Phase 1 System Design

- **Academic context:** BCA, Eighth Semester, Project III
- **Institution:** Tribhuvan University, Faculty of Humanities and Social Sciences; Department of Computer Application, Birendra Multiple Campus
- **Source baseline:** *Estate Nepal — Project III Proposal Report*, submitted 2083/08/02
- **Document status:** Phase 1 draft for review; implementation approval not granted
- **Version:** 1.0

> This specification is grounded in the supplied approved proposal. Requirements traceable to that report are tagged **P**. The previously requested map-coordinate search is recorded separately as a stakeholder enhancement (**E**) and is not represented as a requirement in the proposal. Items requiring a decision are listed in Section 12.

## 1. Purpose and scope

Estate Nepal is a web-based real-estate management system intended to centralize property discovery and listing management in Nepal. It supports customers, property owners/agents, and administrators through property search, listing review, customer inquiries and viewing requests, reservations, payment tracking, featured listings, recommendations, price estimation, and administrative reporting.

The system is an academic prototype, not a property-title verification service, legal conveyancing service, valuation guarantee, escrow service, or payment provider. Listing/document review is an administrative workflow; the proposal does not define a legal verification standard.

### 1.1 Goals

- Provide a single, consistent catalogue of approved and available properties.
- Give owners/agents a controlled workflow to submit and manage their own listings.
- Let customers discover properties and contact listing owners/agents in the platform.
- Track reservation and promotion payment status, including verification.
- Demonstrate recommendation, multiple-linear-regression price estimation, and featured-property ranking.
- Provide role-based administration, reports, and statistics.

### 1.2 In-scope

Registration and login; role-controlled screens and actions; listing submission and review; property images and supporting documents; property search and details; recommendations and price analysis; inquiries and viewing requests; reservations; eSewa and offline payment records and verification; featured-listing requests; administrative role management, reports, and payment monitoring.

### 1.3 Out of scope unless approved

Legal ownership/title certification, binding purchase/rental contracts, escrow or fund custody, automated loan/insurance processing, native mobile applications, third-party CRM integrations, real-time chat, and guaranteed market valuations. These are not specified in the proposal.

## 2. Source and traceability conventions

The proposal is the controlling scope reference. Page numbers below are the printed page numbers in the supplied report; section numbers refer to that report.

| Tag | Proposal source |
|---|---|
| P1 | Introduction, p. 1 |
| P2 | Problem Statement, p. 1 |
| P3 | Objectives, pp. 2–3 |
| P4 | Functional Requirements, pp. 5–6; use-case diagram, p. 6 |
| P5 | Non-Functional Requirements, pp. 7–8 |
| P6 | Feasibility Study, pp. 8–9 |
| P7 | Iterative methodology, flowchart, and working mechanism, pp. 10–12 |
| P8 | Recommendation, regression, and featured-ranking algorithms, pp. 12–14 |
| P9 | Gantt chart and expected outcomes, pp. 14–15 |
| E1 | Earlier stakeholder request in this conversation: search by latitude/longitude using Leaflet |
| E2 | Stakeholder quality expectation: professional presentation and reliable, error-checked operation |
| E3 | Stakeholder request: provide a distinct administrator dashboard rather than sharing the public/user-facing site layout |
| E4 | Stakeholder architecture decision: independently runnable admin and public Django projects, sharing domain apps and one database |

## 3. Users and operating environment

### 3.1 Roles

- **Customer:** searches and views available listings, uses discovery/analysis features, submits inquiries/viewing requests, and requests reservations.
- **Owner/Agent:** submits supporting documents and listings, manages their own listings, responds to inquiries, and requests featured promotion. The proposal treats owner and agent as one operational role; whether they need distinct permissions is unresolved.
- **Administrator:** reviews listings and documents, approves or rejects with a reason, manages roles, views reports/statistics, and checks payment records.
- **External service:** eSewa is the proposed online payment provider. It is not a human system role.

### 3.2 Technology and deployment basis

The proposal specifies a browser-based UI using HTML, CSS, Bootstrap, and JavaScript; Python and Django for server-side logic; and MySQL for persistence. The logical design below follows that stack. Hosting environment, supported browsers, deployment topology, and backup schedule have not been specified and require confirmation. Payment integration depends on eSewa merchant test credentials and official API documentation (P6).

## 4. Functional requirements

“Shall” denotes a required system behavior. Every requirement has a proposal trace; where it is supplementary it is explicitly marked.

| ID | Requirement | Priority | Trace |
|---|---|---:|---|
| FR-01 | The system shall allow a user to register, log in, and access functions permitted by their assigned role. | Must | P4, P7 |
| FR-02 | The system shall provide Customer, Owner/Agent, and Administrator role capabilities and prevent one role from using another role’s restricted actions. | Must | P4, P5, P7 |
| FR-03 | Customers shall be able to search and filter properties using agreed criteria and view matching available listings. | Must | P2, P3, P4 |
| FR-04 | The system shall display property details, including title, description, location, type, price, photographs, and availability when supplied. | Must | P4 |
| FR-05 | The system shall display only administratively approved listings as publicly discoverable listings; unavailable listings shall not be presented as available. | Must | P4, P7 |
| FR-06 | Customers shall be able to receive content-based property recommendations based on their supplied preferences and available property attributes. | Must | P4, P8, P9 |
| FR-07 | The system shall provide a multiple-linear-regression price estimate using property attributes and a documented training dataset. It shall label the result as an estimate, not a guaranteed market valuation. | Must | P4, P8, P9 |
| FR-08 | Customers shall be able to submit an inquiry about a property and a request for a property viewing. | Must | P3, P4 |
| FR-09 | Owners/Agents shall be able to view and respond to inquiries concerning their own listings. | Must | P4, P7 |
| FR-10 | Customers shall be able to submit a reservation request for a property. | Must | P3, P4, P7 |
| FR-11 | For a reservation that requires payment, the system shall support the selected eSewa or offline payment route and record payment references and status. | Must | P4, P7 |
| FR-12 | A reservation shall not be marked confirmed until its applicable payment has been verified by the authorized process. | Must | P4, P7 |
| FR-13 | Owners/Agents shall be able to submit property listings and supporting documents; a new submission shall enter Pending Review. | Must | P3, P4, P7 |
| FR-14 | Owners/Agents shall be able to view and manage their own listings, subject to the listing review and publication rules. | Must | P3, P4 |
| FR-15 | Administrators shall be able to review submitted listing details/documents, approve a listing, or reject it with a recorded reason. | Must | P3, P4, P7 |
| FR-16 | Owners/Agents shall be able to request featured promotion and select an available online or offline payment method. | Must | P4, P7 |
| FR-17 | A featured listing shall become active only after the associated payment is verified by the authorized process. | Must | P4, P7 |
| FR-18 | The system shall rank eligible listings using a documented weighted scoring approach that gives appropriate priority to active featured status and other approved factors. | Must | P8 |
| FR-19 | Administrators shall be able to manage user roles, view reports/statistics about listings, users, reservations, and payment records, and inspect payment records. | Must | P3, P4 |
| FR-20 | The system shall retain payment references and verification outcomes and shall not treat a browser redirect or uploaded receipt alone as proof that an online payment succeeded. | Must | P1, P4, P6 |
| ER-01 | As a separately traceable stakeholder enhancement, the search interface may let a customer select latitude/longitude and a radius on a Leaflet map and find nearby geotagged listings. | Confirm baseline | E1; not in proposal |

### 4.1 Functional acceptance notes

- An unapproved or rejected property must not appear in public search.
- Listing rejection must retain a reason visible to its submitting owner/agent.
- Owner/agent listing operations and inquiry responses must be limited to listings they own/manage.
- Payment state changes must be recorded; successful eSewa status must be established through the configured verification mechanism, not the redirect alone.
- The displayed price estimate must include a clear qualification and identify whether its underlying data are real, simulated, or otherwise limited.
- Recommendation and ranking criteria/weights must be documented and reproducible for the academic demonstration.
- Release sign-off requires passing agreed automated and acceptance checks, no unresolved high-severity defects, and documented/accepted lower-severity issues. This is a quality gate, not a promise that software can be proven entirely error-free.
- Key customer, owner/agent, and administrator screens must pass responsive, usability, and approved accessibility checks before handover.
- Administrators shall land in a dedicated dashboard after login; its navigation and visual shell must remain distinct from the public marketplace while providing a clear route back to the public site.

## 5. Non-functional requirements

The proposal identifies accuracy, performance, security, user experience, reliability, and scalability (P5). It gives no numeric service-level targets. Values below are **proposed acceptance targets for discussion**, not claims made by the proposal.

| ID | Quality requirement | Proposed verification / target | Trace |
|---|---|---|---|
| NFR-01 Accuracy | Property fields, availability, search results, recommendations, and price analysis shall use the stored and available listing data and show their limitations. | Test boundary/filter cases and stale/unavailable listing behavior; verify estimator labels and dataset description. | P5 |
| NFR-02 Performance | Search, listing detail, inquiry submission, and ordinary dashboard requests should remain responsive as catalogue size grows. | Proposed target: p95 under 3 seconds at 100 concurrent simulated users and 10,000 listings in a documented test environment; confirm or revise. | P5 |
| NFR-03 Security | Passwords shall be stored using a suitable one-way password hash; authenticated actions shall enforce role and record ownership; sensitive records/documents shall not be publicly exposed without authorization. | Negative authorization tests for every role; secure configuration review before deployment. HTTPS and secret-handling policy to be confirmed for hosting. | P5, P6 |
| NFR-04 Usability | The responsive interface shall provide role-appropriate navigation, validation, and understandable workflow/status feedback. | Task walkthroughs for customer search/reservation, owner listing submission, and admin review. Device/browser matrix to be confirmed. | P5 |
| NFR-05 Reliability and integrity | Validation and transactional updates shall prevent inconsistent listing, reservation, and payment states; backup and restore procedures shall be defined. | Test invalid transitions and database constraints; conduct a documented backup/restore test before production use. Backup frequency and recovery targets require approval. | P5 |
| NFR-06 Scalability | The design shall support growth in users, listings, inquiries, and transactions without redesigning the core role/workflow model. | Index frequent filters and relationships; repeat load test at the agreed dataset and concurrency. Capacity target requires approval. | P5 |
| NFR-07 Compatibility | The web UI shall operate on the agreed modern desktop and mobile browsers with JavaScript enabled. | Browser/device test matrix to be agreed; Bootstrap responsive layouts are the proposal’s UI basis. | P5, P6 |
| NFR-08 Maintainability | Functional modules, business rules, payment verification, and estimator/ranking logic shall be testable and documented separately. | Review module boundaries and execute automated tests for the critical workflows. | P6, P7 |
| NFR-09 Privacy | Personal contact details and submitted property documents shall be available only to roles with a legitimate workflow need. | Permission tests and review of document URLs/retention. Retention and deletion rules require approval. | P5; detailed policy not specified |
| NFR-10 Release quality | Before a release, all agreed automated checks and acceptance tests shall pass. No known blocker, critical, or high-severity defects may remain; lower-severity known issues must be documented and explicitly accepted. Errors on critical workflows shall be recorded for diagnosis and shown as clear, actionable feedback rather than a silent failure. This gate reduces risk but cannot guarantee the complete absence of defects. | Run the documented build, test, and regression suites; exercise critical role-based workflows; review error logs and unresolved-defect list before release. | P5, P7, E2 |
| NFR-11 Professional interface | The interface shall use a consistent visual system, clear hierarchy, readable content, responsive layouts, and role-appropriate navigation, form validation, and status feedback. The administrator dashboard shall have a distinct administration layout and navigation, separate from the public marketplace/customer-facing site. Keyboard and assistive-technology support shall meet the accessibility target approved for the project. | Review representative screens at agreed viewport sizes; verify the administrator and public interfaces remain distinct; perform role-based usability walkthroughs and an accessibility check against the approved standard. | P5, P6, E2, E3 |

## 6. Role-wise use cases

### 6.1 Customer

| Use case | Preconditions | Main success flow | Key exception/alternate flow |
|---|---|---|---|
| UC-C1 Register / log in | User has access to the site. | User submits credentials; system validates and grants a role-appropriate session. | Invalid or duplicate credentials are rejected with actionable feedback. |
| UC-C2 Search and view properties | Public catalogue is available; search is available without login unless access policy says otherwise. | Customer enters filters; system returns approved, available matches; customer opens details. | No matches are returned with a clear empty state; stale/unavailable listing is excluded. |
| UC-C3 Receive recommendations / price estimate | Eligible property data and required preferences/attributes exist. | Customer provides preferences or property inputs; system ranks matches or calculates an estimate and explains its basis. | Insufficient input/data results in an explanation, not a fabricated estimate. |
| UC-C4 Submit inquiry / viewing request | Customer is authenticated if that is the approved policy; listing is contactable. | Customer submits message or requested visit slot; system stores it and notifies the relevant owner/agent. | Invalid or unavailable slot/listing is rejected; contact/notification behavior requires confirmation. |
| UC-C5 Request reservation and pay | Customer is authenticated; listing is eligible; payment requirement and amount are known. | Customer submits reservation; selects payment route if applicable; system records status and confirms only after verification. | Payment pending/fails or listing becomes unavailable: reservation remains unconfirmed and user is informed. Cancellation/refund policy is unresolved. |

### 6.2 Owner/Agent

| Use case | Preconditions | Main success flow | Key exception/alternate flow |
|---|---|---|---|
| UC-O1 Submit listing and documents | Owner/Agent account is active. | User enters listing details, uploads documents/images, submits; system records Pending Review. | Missing/invalid details or files are rejected with field-level errors. |
| UC-O2 Manage own listings | User owns/manages the listing. | User views listings and edits permitted fields; material edits follow the agreed review policy. | Unauthorized listing access is denied; whether edits trigger re-review is unresolved. |
| UC-O3 Respond to inquiry | Inquiry relates to the user's listing. | User reviews inquiry, sends response, and status is updated. | Closed/unauthorized inquiry cannot be modified. |
| UC-O4 Request featured placement | Listing meets eligibility rules; price/duration are known. | User submits promotion request and chooses an available payment route; payment is recorded and verified; approved promotion becomes active for its agreed term. | Payment not verified or listing ineligible: no active featured status. Pricing, approval, and duration rules need confirmation. |

### 6.3 Administrator

| Use case | Preconditions | Main success flow | Key exception/alternate flow |
|---|---|---|---|
| UC-A1 Review listing and documents | Administrator is authenticated and listing is Pending Review. | Admin inspects submission; approves for publication or rejects with a reason; decision is recorded. | Missing evidence leads to rejection or a separately approved “needs changes” state; current proposal only names approve/reject. |
| UC-A2 Manage roles | Administrator has role-management permission. | Admin changes a user's role and the system records the change. | Prevent unauthorized privilege escalation; account suspension/deactivation policy is unresolved. |
| UC-A3 Verify/check payment records | Payment record exists. | Admin inspects offline proof or system verification outcome; records a decision/remarks. | Online payment is not marked successful solely from a client redirect or receipt image. |
| UC-A4 View reports/statistics | Admin is authenticated. | Admin views totals and breakdowns for listings, users, reservations, and payments. | Report date range, export formats, and metric definitions require confirmation. |

## 7. Business rules

| ID | Rule |
|---|---|
| BR-01 | A public listing must have an approved review state and be available. |
| BR-02 | A new owner/agent listing starts in Pending Review and cannot be publicly advertised before approval. |
| BR-03 | Rejection must include a reason and be associated with the reviewing administrator and decision time. |
| BR-04 | Owners/Agents may create/manage only their own listings and respond only to inquiries for listings they manage. |
| BR-05 | Customers may view public listing information; access to personal contact information and supporting documents is restricted according to an approved privacy policy. |
| BR-06 | A reservation is a request until all specified confirmation conditions, including any required verified payment, are met. |
| BR-07 | A payment is associated with a purpose (reservation or featured placement), a method (eSewa or offline), amount, and status. |
| BR-08 | An eSewa online payment is successful only after the server-side verification outcome is accepted. A browser redirect or uploaded receipt alone is insufficient. |
| BR-09 | An offline payment remains pending verification until an authorized reviewer records a verification decision. |
| BR-10 | Featured placement is not active until the associated payment is verified and the request is approved under the agreed rules; it is active only for its agreed start/end period. |
| BR-11 | Recommendation and featured-ranking scores are decision-support outputs based on documented attributes/weights; ranking must not bypass approval or availability eligibility. |
| BR-12 | A machine-learning estimate is approximate, dependent on its training data and inputs, and must not be presented as a guaranteed sale/rent price. |
| BR-13 | Every consequential status transition (listing review, payment verification, reservation confirmation, featured activation) must preserve who/what caused it and when, subject to the approved audit policy. |
| BR-14 | Coordinate search, if approved as an extension, requires a valid latitude/longitude pair; listings without coordinates cannot be asserted to fall within a selected radius. |

## 8. Proposed system architecture

### 8.1 Logical architecture

The proposal specifies one system and one set of role workflows. Following the stakeholder’s later decision, the implementation will expose two independently runnable Django projects: an administrator portal and a public site. Both use the shared domain apps and one authoritative MySQL database and shared media storage so users, listings, reservations, payments, approval states, and uploaded files remain consistent. Each project has its own URL configuration, settings, templates, static assets, WSGI/ASGI entry points, and dependency profile; shared business rules and migrations stay in the common repository. This is a supplementary deployment structure (E4), not a change to the proposal’s roles or business workflows.

```mermaid
flowchart LR
    U[Customer / Owner-Agent] --> SITE[Public site deployment<br/>Django templates and static assets]
    A[Administrator] --> ADMIN_PORTAL[Admin portal deployment<br/>Django templates and static assets]
    SITE -->|HTTPS in deployed environment| CORE[Shared Django domain apps]
    ADMIN_PORTAL -->|HTTPS in deployed environment| CORE
    subgraph APP[Application modules]
      AUTH[Authentication and role access]
      PROP[Property catalogue and review]
      DISC[Search, recommendation and price analysis]
      CONTACT[Inquiries and viewing requests]
      RES[Reservations and payment workflow]
      FEAT[Featured-listing workflow and ranking]
      ADMIN_OPS[Administration and reports]
    end
    CORE --> AUTH
    CORE --> PROP
    CORE --> DISC
    CORE --> CONTACT
    CORE --> RES
    CORE --> FEAT
    CORE --> ADMIN_OPS
    APP --> DB[(MySQL)]
    PROP --> FS[Protected media/document storage]
    RES <-->|Server-side payment status verification| ES[eSewa]
    DISC --> ML[Regression estimator and documented training data]
    SITE -. optional map tiles / geocoding policy .-> MAP[Leaflet and map tile provider]
```

### 8.2 Component responsibilities

- **Public site (`public_site/`):** customer and owner/agent workflows, public marketplace pages, and its own frontend templates and static assets.
- **Administrator portal (`admin_portal/`):** administrator login, review queue, payment verification, reports, and its own frontend templates and static assets.
- **Shared domain (`apps/`):** role authorization, models, validation, transaction rules, recommendations, estimation, and business workflows used by both deployments.
- **Authentication/authorization:** user identity, role checks, object-level ownership checks, session handling.
- **Property domain:** listing attributes, image/document metadata, availability, review decisions, publication eligibility.
- **Discovery:** server-side filters; recommendation scoring; estimator input/output and disclosure; optional coordinate-radius search if retained.
- **Interaction:** customer inquiry, response, and viewing-request workflows.
- **Transaction workflow:** reservation and payment records, eSewa verification boundary, offline verification, state transitions.
- **Promotion:** featured request eligibility, payment association, active period, and deterministic weighted ranking.
- **Administration/reporting:** user-role management, review queue, payment records, aggregate counts.
- **Persistence/media:** MySQL stores relational records; uploaded files are stored separately from database rows with protected access for supporting documents. Both deployments must be configured to use the same persistent/shared media storage.
- **Dependency profiles:** `requirements/admin.txt` and `requirements/site.txt` select the runtime profile for each deployment and include the shared dependency set. Database migrations are managed once from the repository root.

### 8.3 Key sequence: reservation with payment

1. Customer requests reservation for an eligible listing.
2. System checks listing state and reservation rules, then records a pending request.
3. If payment is required, the system creates a purpose-bound payment record.
4. eSewa path: customer completes provider flow; the server verifies the transaction with the provider and stores the result. Offline path: payment evidence/reference is recorded and an authorized user verifies it.
5. Only an accepted verification result can satisfy the payment condition for confirmation.
6. System records reservation status, timestamps, and verification linkage; user receives the outcome.

Failure, timeout, duplicate callback, amount mismatch, cancellation, refund, and reservation expiry handling are not fully defined by the proposal and must be decided before final workflow acceptance.

## 9. Database entity identification and proposed MySQL ER model

The ERD captures the proposal’s workflows. It is a logical model; field lengths, indexes, exact deletion rules, and state enumerations are implementation design decisions to finalize after clarification. `User` represents all three system roles; the `role` attribute controls access.

### 9.1 Entities

| Entity | Purpose | Proposal linkage |
|---|---|---|
| User | Login identity, role, and contact identity for customer, owner/agent, or admin. | P4, P7 |
| UserProfile | Optional extended contact/profile fields; separate from credentials. | P4, P5 (supporting design) |
| Property | Listing description, type, price, location, availability, owner, review status, and audit timestamps. | P3, P4 |
| PropertyImage | One or more property photographs and display order/alt text. | P4 |
| PropertyDocument | Supporting-document metadata and protected storage reference. | P3, P4 |
| Amenity / PropertyAmenity | Reusable property features in a many-to-many relation. | P4 (features); normalized design |
| Inquiry | Customer message tied to a property and owner workflow. | P3, P4 |
| InquiryResponse | Owner/agent response and responder identity. | P4 |
| ViewingRequest | Requested date/time and agreed visit status. | P3, P4 |
| Reservation | Customer request for a property and its lifecycle. | P3, P4 |
| Payment | Amount, purpose, method, transaction/reference, status, and verification outcome. | P3, P4, P7 |
| FeaturedListingRequest | Promotion request, requested duration, payment/review state, and active dates. | P4, P7 |
| RecommendationPreference | Optional customer criteria used by content-based recommendation. | P4, P8 |
| EstimatorModel | Optional model version, training-data provenance, and evaluation metadata. | P8 (recommended for reproducibility) |
| AuditEvent | Actor, action, target, time, and decision details for important transitions. | P5; supporting control |

### 9.2 ER diagram

```mermaid
erDiagram
    USER ||--o| USER_PROFILE : has
    USER ||--o{ PROPERTY : owns_or_manages
    USER o|--o{ PROPERTY : reviews
    PROPERTY ||--o{ PROPERTY_IMAGE : has
    PROPERTY ||--o{ PROPERTY_DOCUMENT : supports
    PROPERTY ||--o{ PROPERTY_AMENITY : has
    AMENITY ||--o{ PROPERTY_AMENITY : categorizes
    USER ||--o{ INQUIRY : submits
    PROPERTY ||--o{ INQUIRY : receives
    INQUIRY ||--o{ INQUIRY_RESPONSE : has
    USER ||--o{ INQUIRY_RESPONSE : responds
    USER ||--o{ VIEWING_REQUEST : submits
    PROPERTY ||--o{ VIEWING_REQUEST : requested_for
    USER ||--o{ RESERVATION : requests
    PROPERTY ||--o{ RESERVATION : subject_of
    USER ||--o{ PAYMENT : pays
    RESERVATION o|--o{ PAYMENT : may_be_paid_by
    FEATURED_LISTING_REQUEST o|--o{ PAYMENT : may_be_paid_by
    PROPERTY ||--o{ FEATURED_LISTING_REQUEST : promoted_by
    USER ||--o{ FEATURED_LISTING_REQUEST : requests
    USER ||--o{ FEATURED_LISTING_REQUEST : reviews
    USER ||--o| RECOMMENDATION_PREFERENCE : configures
    USER o|--o{ AUDIT_EVENT : performs

    USER {
      bigint id PK
      varchar username UK
      varchar email
      varchar role
      boolean is_active
      datetime created_at
    }
    USER_PROFILE {
      bigint id PK
      bigint user_id FK
      varchar phone
      varchar address
    }
    PROPERTY {
      bigint id PK
      bigint owner_id FK
      bigint reviewed_by_id FK
      varchar title
      varchar property_type
      varchar listing_type
      decimal price
      varchar location
      varchar availability
      varchar approval_status
      text rejection_reason
    }
    PROPERTY_IMAGE {
      bigint id PK
      bigint property_id FK
      varchar file_path
      boolean is_primary
    }
    PROPERTY_DOCUMENT {
      bigint id PK
      bigint property_id FK
      varchar title
      varchar protected_file_path
    }
    AMENITY {
      bigint id PK
      varchar name UK
    }
    PROPERTY_AMENITY {
      bigint property_id PK
      bigint amenity_id PK
    }
    INQUIRY {
      bigint id PK
      bigint customer_id FK
      bigint property_id FK
      text message
      varchar status
    }
    INQUIRY_RESPONSE {
      bigint id PK
      bigint inquiry_id FK
      bigint responder_id FK
      text response
    }
    VIEWING_REQUEST {
      bigint id PK
      bigint customer_id FK
      bigint property_id FK
      datetime requested_at
      varchar status
    }
    RESERVATION {
      bigint id PK
      bigint customer_id FK
      bigint property_id FK
      varchar status
      datetime created_at
    }
    PAYMENT {
      bigint id PK
      bigint payer_id FK
      bigint reservation_id FK
      bigint featured_request_id FK
      varchar purpose
      varchar method
      decimal amount
      varchar status
      varchar provider_reference
      bigint verified_by_id FK
    }
    FEATURED_LISTING_REQUEST {
      bigint id PK
      bigint property_id FK
      bigint requester_id FK
      bigint reviewed_by_id FK
      varchar status
      datetime starts_at
      datetime ends_at
    }
    RECOMMENDATION_PREFERENCE {
      bigint id PK
      bigint customer_id FK
      varchar preferred_location
      decimal min_price
      decimal max_price
    }
    ESTIMATOR_MODEL {
      bigint id PK
      varchar version
      varchar dataset_provenance
      datetime trained_at
    }
    AUDIT_EVENT {
      bigint id PK
      bigint actor_id FK
      varchar action
      varchar target_type
      bigint target_id
      datetime occurred_at
    }
```

**ERD constraints to carry into detailed design:** each user profile belongs to one user and `user_id` is unique; payment must reference exactly one applicable target (reservation or featured request); amount/currency and payment purpose must agree; only authorized reviewers may verify; a property must have a single owner/agent account; ownership and reviewer are user relationships with different meanings. The proposal does not specify whether payment can be split/refunded, or whether the same property can have multiple simultaneous reservations; those cardinalities and constraints need stakeholder decisions.

**Coordinate extension:** if E1 is accepted, add nullable `latitude` and `longitude` to `Property` (both present or both absent) and spatial/range support appropriate to the chosen MySQL version. This is not part of the proposal’s stated data requirements.

## 10. Algorithm requirements and data governance

### 10.1 Content-based recommendations

Inputs: customer preferences (location, budget, property type, land area, bedrooms, and other agreed criteria) and approved/available property attributes. The system compares attributes using documented weights, computes a match score, sorts descending, and presents the highest matches. The proposal does not specify exact normalization, weights, tie-breaking, or minimum-data behavior; these require confirmation. Recommendations are explanatory decision support, not guarantees.

### 10.2 Multiple Linear Regression price estimation

Inputs named in the proposal include location, land area, building area, property type, bedrooms, and condition. The model shall be trained on a documented historical dataset; preprocessing, train/test split, evaluation metrics, model version, and limitations should be recorded. The proposal permits simulated verification only as a demonstration if live eSewa integration is unavailable; it does not authorize synthetic prices to be represented as real market evidence. If suitable historical Nepalese data cannot be obtained, the interface and academic report must label any simulated estimator accordingly, or estimation must be deferred.

### 10.3 Featured-property weighted ranking

The proposal identifies active featured status, property relevance, listing recency, and customer interest as possible factors. The exact factors, weights, freshness window, treatment of ties, and whether the same ranking applies in all search contexts must be agreed. Ranking shall operate only over approved, available listings; a paid promotion cannot override moderation or availability.

## 11. Two-iteration implementation roadmap

The proposal’s Gantt chart allocates Iteration 1 to Weeks 1–6, Iteration 2 to Weeks 7–11, final deployment to Week 12, and documentation across the project (P7, P9). The work packages below map that schedule to demonstrable increments.

| Phase | Weeks | Planned scope | Exit evidence |
|---|---:|---|---|
| Iteration 1: baseline platform | 1–6 | Confirm requirements and data model; UI/architecture; authentication and roles; property submission, images/documents, owner dashboard; admin review/approve/reject; public property catalogue, filters, and details; initial validation and test cases. | Role-based end-to-end demo; pending/approved/rejected listing tests; search and detail tests; first review/feedback. |
| Iteration 2: transaction and intelligence workflows | 7–11 | Inquiries/responses and viewing requests; reservation lifecycle; eSewa/offline payment records and verification; featured requests and activation; recommendations; regression estimate with transparent data provenance; weighted listing rank; admin reports/statistics; integrated security and regression testing. | Demonstrable role workflows; payment verification tests (sandbox or explicitly simulated); algorithm/data documentation; requirement traceability and test results. |
| Final deployment and handover | 12 | Deployment/configuration, backup and restore check, final user acceptance, defect resolution, presentation/demo preparation, final documentation. | Release candidate, deployment/runbook, final test report, completed academic documentation. |
| Documentation and evaluation | Throughout | Update SRS/design, diagrams, test evidence, algorithm limitations, and iteration feedback. | Consistent final report and traceable acceptance evidence. |

No phase-2 coding is authorized by this SRS draft. The roadmap is a proposed breakdown of the proposal’s two iterations, not a claim that those weeks have already been completed.

## 12. Clarifications required before baselining

These are intentionally open; none is silently fixed by this draft.

1. **User registration and role assignment:** Can anyone register as Owner/Agent, or must an administrator approve the role? Can users hold multiple roles? Does an administrator account require invitation only?
2. **Listing review and edits:** What documents count as acceptable supporting evidence? Do changes to an approved listing return it to Pending Review? Is a “needs changes” state required, or only approve/reject?
3. **Search scope:** Confirm mandatory filters (district/municipality, price range, property type, sale/rent, land/building area, rooms, amenities, availability). Is map-coordinate/radius search part of the approved baseline or a separate extension? Which map/tile provider and attribution/privacy policy should be used?
4. **Inquiry and viewing flow:** Must a customer log in to contact an owner? Are viewing requests approved, rejected, rescheduled, or simply forwarded? Are email/SMS/in-app notifications required?
5. **Reservation semantics:** What does “reserve” mean operationally; how long is a reservation held; what availability changes occur; can one property have multiple active requests; who can cancel/reject; are refunds or deposits in scope?
6. **Payment policy:** Which reservation types require payment, what are the amounts/currency, and who sets them? What offline methods are accepted and who verifies them? What happens on timeout, duplicate callback, amount mismatch, cancellation, refund, and charge dispute? What eSewa sandbox credentials/docs and test access are available?
7. **Featured listing policy:** What are prices, durations, eligibility, approval steps, renewal/expiry behavior, and whether a verified payment alone or an additional admin approval activates the promotion?
8. **Recommendation/ranking:** Approve attributes, weights, score normalization, tie-breakers, minimum data, and whether results are personalized or query-only.
9. **Price-estimation dataset:** Who supplies historical records, what fields and sample size are available, what geographic/property coverage is acceptable, and what evaluation metric/threshold constitutes a useful demonstration? If real data are unavailable, approve a clearly labeled simulated demonstration or defer the feature.
10. **Reports:** Confirm required definitions/date filters, dashboard metrics, export format, and whether owners/agents also receive reports.
11. **Non-functional targets:** Confirm expected users/listing volume, response-time targets, supported browsers/devices, hosting, availability, backup frequency, recovery objectives, and retention/deletion policy.
12. **Locale and units:** Confirm currency (presumably NPR, but not specified), area units, date/time zone, Nepali/English language requirements, and address hierarchy.
13. **Privacy and audit:** Confirm access to owner contact details/documents, data retention and deletion, audit-log visibility, and any required consent/disclaimer text.
14. **Quality and accessibility gate:** Approve the proposed zero-known-high-severity release gate, handling/acceptance of lower-severity defects, and the accessibility standard to use for UI evaluation.

## 13. Development checklist and Phase 1 approval gate

### Phase 1 review checklist

- [ ] Confirm scope and role definitions (Customer, Owner/Agent, Administrator).
- [ ] Confirm all FRs and explicitly accept or defer E1 map-coordinate search.
- [ ] Resolve the open workflow, payment, promotion, data, and quality-target questions in Section 12.
- [ ] Approve the release-defect gate, professional UI evaluation criteria, and accessibility target.
- [ ] Approve the architecture and proposed logical ER model, including payment-to-purpose linkage.
- [ ] Confirm the historical/simulated dataset policy and disclosures for price estimation.
- [ ] Baseline requirements and acceptance criteria; update the traceability matrix.
- [ ] Approve the two-iteration work breakdown and demonstration exit evidence.

### Phase 2 readiness checklist (after approval)

- [ ] Finalize detailed UI flows, field-level validation, status transitions, and permission matrix.
- [ ] Finalize MySQL schema, constraints, indexes, media/document access, and migration strategy.
- [ ] Obtain eSewa integration documentation/credentials or approve a clearly isolated simulator.
- [ ] Secure and document an appropriate price-estimation dataset or formally defer the estimator.
- [ ] Define test cases for each FR, role authorization, state transition, payment verification, and algorithm limitation.
- [ ] Implement Iteration 1, review feedback, then implement Iteration 2.
- [ ] Complete integration, security, performance, backup/restore, and user-acceptance verification.
- [ ] Prepare deployment, demonstration, and final academic documentation.

**Approval gate:** This is the Phase 1 analysis deliverable. Please review it and answer or approve the decisions above. Phase 2 implementation should begin only after you explicitly approve this baseline; no coding changes are authorized by this document.
