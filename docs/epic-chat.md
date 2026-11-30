# Epic patient chat

## Overview

Folium Agents provides read-only, patient-focused chat through EHR connectors. Epic is the first supported connector, using SMART authorization to obtain patient context and FHIR to read supported chart records.

Launch from Epic, ask about the authorized patient's records, and review the answer's citations, retrieval warnings, and coverage limitations. The conversation remains bound to that patient; it does not change the medical record.

![Folium Agents patient chat before an Epic launch](epic-patient-chat.png)

![Folium Agents patient chat showing patient details](patient-chat-overview.png)

![Folium Agents patient chat showing retrieval warnings](patient-chat-retrieval-warning.png)

The workspace requires an authorized patient context before chat is available.

The documented setup uses synthetic sandbox data and is not a production deployment guide. The app does not provide clinician identity authentication, diagnose, recommend treatment, or place orders.

## Using patient chat

Use Epic LaunchPad to open the patient workspace through a top-level SMART launch. Authorization supplies the patient context for chat. See the [README](../README.md#run-the-epic-sandbox) to configure and run the app, and the [Epic guide](./epic-sandbox.md) for registration, launch instructions, and known issues.

The chat can read supported demographics, active medication requests, allergies, and conditions for its selected patient. A missing, suppressed, or incomplete response must remain a warning; it is not evidence that the patient has no such records. Answers expose returned sources and coverage limitations. Chat transcripts are not persisted.

The interface focuses on questions about the current patient. The sidebar shows patient details without connection, access, or session status rows. A footer states that chat is read-only and does not modify the patient chart.

MedicationRequest retrieval can be suppressed or incomplete. Review the warnings before relying on an answer as a complete medication list. LaunchPad supports local sandbox testing; Hyperdrive and deployment alongside another Epic installation remain untested.

There is no workspace navigation bar or Patient Search link. Start from Epic to supply the patient context. The separate standalone search route remains implemented, but is not part of this workflow; its provider-level search grant is not reused for chart reads.

## Open another patient's chat

Chat stays bound to the patient supplied by authorization; it has no **Change patient** action. Close the chat tab, return to Epic, open the other patient's chart, and launch Folium Agents again. In LaunchPad, select the other authorized synthetic patient and start a fresh launch.

The new launch opens a separate patient context and conversation. Changing the chart in Epic does not update an already-open chat. Closing a tab does not revoke the retained connection.

## Claims and financial limitations

The current launch requests ExplanationOfBenefit read/search permission, and the backend retains a patient-bound claims tool and search endpoint. The interface does not promote Financials or claims questions. The repository also contains a synthetic financial investigation implementation; it is not a verified Epic financial workflow.

Opening the workspace does not verify granted Claims permissions or Claims retrieval. ExplanationOfBenefit records describe health-plan claims; they do not prove provider billing, remittance, internal payment posting, or an outstanding balance. Financial actions are not performed.

## Boundaries

- The launch is a top-level browser redirect; iframe behavior is not verified or supported.
- The launch issuer must exactly match the configured Epic issuer, and the browser must be able to reach both the launch URL and the configured frontend.
- Patient context comes from the authorization response. The app does not enumerate patients or accept a model-supplied patient override.
- A successful authorization, requested scope, or HTTP response does not prove that a resource was granted or returned.
- The local Compose configuration is synthetic-data-only and is not production-ready. Site deployment and Hyperdrive integration remain untested.
