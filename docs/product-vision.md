# Folium Agents

## Vision

Make a patient's history easier to understand so healthcare can be more informed, connected, and personalized.

## Mission

Use AI to help clinicians understand patient charts, connect relevant information, and identify questions that deserve closer attention. Our aim is to support personalized care by bringing a patient's history, conditions, medications, and allergies into a clearer clinical picture.

As Folium Agents develops, we want to help clinicians evaluate potential problems, recognize possibly overlooked conditions or allergies, and consider evidence-informed treatment options. These capabilities are intended to support clinical judgment, not replace it.

## Chat with the chart

Ask questions about a patient's records without manually navigating each resource. Folium Agents retrieves supported chart information and uses it to help explain what is documented for that patient.

The Epic integration supports demographics, conditions, allergies, and medication requests. Each conversation stays focused on one authorized patient. Broader chart coverage, including notes, laboratory results, and a longitudinal history, remains a future direction.

## Secure SMART authorization

Start from the patient's chart in Epic and complete SMART authorization. Epic supplies the authorized patient context; the AI does not choose a patient or override that context.

The launch uses a trusted issuer, browser-bound authorization state, and PKCE to protect the authorization exchange. Access tokens stay on the server rather than being exposed to the chat interface. Available records depend on the permissions granted by the EHR and the data it returns, not simply the permissions requested.

## Sources users can verify

Source grounding is a core product priority. Answers should help users understand the chart and verify the evidence behind the response, rather than asking them to trust generated text alone.

The chat presents source references and summaries from returned records alongside retrieval warnings. Users can inspect the cited evidence, compare it with the answer, and identify where further review is needed. A citation is a route back to supporting information, not proof that the chart is complete or that an interpretation is clinically correct.

As the product expands, maintaining this connection between an answer and its supporting evidence remains essential, including for any future clinical suggestions.

## Make information gaps explicit

Missing information is not a negative finding. If medication retrieval is suppressed or incomplete, the response must explain that limitation rather than conclude that the patient takes no medications.

Folium Agents distinguishes available evidence from retrieval warnings and coverage limitations. Users need to understand both what an answer is based on and what the app could not establish before using it to inform further review.

## Keep clinicians in control

Folium Agents supports understanding, not autonomous clinical action. Chat is read-only: it does not currently diagnose conditions, recommend treatments, place orders, or modify the patient chart. Future clinical suggestions must remain reviewable by a qualified clinician.

The documented setup uses synthetic sandbox data. Any future use of real patient information requires appropriate privacy, identity, and access controls, along with validation for the intended clinical use.

See [Epic patient chat](./epic-chat.md) for supported behavior and limitations, and [Epic sandbox setup](./epic-sandbox.md) for testing instructions.

## Where we are going

We aim to support:

- **A clearer patient history:** summarize relevant events and changes over time, bringing together notes, encounters, laboratory results, medications, and other authorized records.
- **Personalized clinical context:** help clinicians connect a patient's history, existing conditions, medications, and allergies when reviewing care options.
- **Potential-problem flags:** highlight possible medication conflicts, allergy-related risks, conflicting records, and missing information that warrant review.
- **Overlooked findings:** surface patterns or possible conditions that deserve further evaluation, without presenting them as confirmed diagnoses.
- **Treatment-option support:** suggest evidence-informed options for clinician consideration, with supporting sources, relevant patient context, and explicit uncertainty.
- **More EHR connections:** extend the patient-focused experience beyond Epic, including OpenEMR, while preserving authorized access and source traceability.

These are future capabilities, not available or clinically validated features. Clinical decision-support features will require appropriate evidence, evaluation, and validation before use in patient care.
