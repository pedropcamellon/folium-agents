# Epic sandbox setup

This guide configures a local, synthetic-data workflow: launch Folium Agents from an Epic patient context, then ask about that authorized patient's supported records. It is not a production or customer-install guide.

## How to test

1. Complete [Prerequisites and registration](#prerequisites-and-registration) and start the app using the linked README instructions.
2. Follow [Launch from Epic](#launch-from-epic) with an authorized synthetic patient. Complete SMART authorization and confirm that the patient chat opens with that patient's context.
3. Ask about the patient's allergies or conditions. Review the cited sources and any retrieval warnings before treating the answer as complete.
4. Ask about available medication information. If retrieval is suppressed or incomplete, confirm that the answer reports the limitation rather than claiming the patient takes no medications.

Verify Claims permissions and retrieval separately; opening chat does not prove either. LaunchPad testing does not validate Hyperdrive or deployment alongside another Epic installation.

## Prerequisites and registration

Follow [Run the Epic sandbox](../README.md#run-the-epic-sandbox) to configure and start the app. You also need access to a non-production Epic sandbox/LaunchPad registration and an authorized synthetic patient.

For this local setup, select **Clinicians or Administrative Users** as the application audience and leave **Is Confidential Client** unchecked. Set `EPIC_CLIENT_ID` to the app's **Non-Production Client ID**. Register the exact redirect URI `http://localhost:8000/api/epic/callback` and use `EPIC_TOKEN_AUTH_METHOD=none`. Do not change another registration's authentication settings without checking its requirements. The launch must be enabled for the intended user type and provide the EHR launch context. At code level, launch authorization requests `openid`, `fhirUser`, `launch`, and read/search scopes for Patient, MedicationRequest, AllergyIntolerance, Condition, and ExplanationOfBenefit. The app must have the corresponding read-only interactions enabled. Requested scopes do not guarantee granted access. Follow the permissions and user-type requirements shown by the target Epic environment.

## Launch from Epic

In Epic LaunchPad, set **Enter launch URL** to:

```text
http://localhost:8000/api/epic/launch
```

This is the launch entry point, not the registered callback. Select the app and an authorized synthetic patient in LaunchPad. Leave optional OAuth context tokens empty and click **Launch**. Epic supplies `iss` and `launch`; do not enter either value manually. After authorization, the app returns to the patient chat. Try a bounded question such as “What allergy or condition information is available for this patient?” Review the cited sources and any retrieval warnings before treating the answer as complete.

The launch uses browser-bound state, PKCE, and a short-lived cookie and pending state. The pending launch is held in API process memory; if the API restarts, begin a fresh launch rather than refreshing or replaying an old callback. Do not save or share authorization URLs, launch handles, codes, tokens, patient identifiers, or raw chart responses.

## Secondary standalone path

The web app's `/patients` route remains available when testing without an EHR launch. It searches by given name, family name, and date of birth, returns candidates rather than a complete patient list, and requires explicit selection followed by separate patient-scoped authorization. An empty result does not prove that no matching patient exists.

## Known issues and solutions

### Missing required query parameter: state

The callback can return:

```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["query", "state"],
      "msg": "Field required",
      "input": null
    }
  ]
}
```

**Cause:** LaunchPad is sending the initial `iss` and `launch` parameters to the callback instead of the launch endpoint. The callback expects `code` and `state` from the authorization response.

**Solution:**

1. Set LaunchPad's **Enter launch URL** to `http://localhost:8000/api/epic/launch`.
2. Keep the registered redirect URI as `http://localhost:8000/api/epic/callback`.
3. Start a fresh launch. Do not refresh the old callback or supply state manually.

The launch endpoint creates the pending authorization state before sending the browser to Epic. A normal authorization response then returns that state to the callback.

### Other launch and retrieval issues

- **Invalid launch request or missing `iss`/`launch`:** verify that LaunchPad points to `/api/epic/launch`, not `/api/epic/callback`. The callback expects OAuth `code` and `state`.
- **Issuer rejected:** the launch issuer must exactly match `EPIC_ISSUER`.
- **Redirect or callback error:** compare the registered redirect URI and `EPIC_REDIRECT_URI` character-for-character. Keep the same hostname from launch through callback.
- **Token exchange or `invalid_client`/`unauthorized_client`:** check the configured Client ID, client-authentication method, callback URI, and non-production registration. Use sanitized backend diagnostics to identify the failure stage; the error alone does not identify a specific setting.
- **Browser-session or state error:** start a new top-level launch. A pending launch expires after five minutes and is lost when the API process restarts.
- **Chat unavailable:** verify `/healthz`, the model endpoint configuration, and whether Epic authorization returned a patient context. Reauthorize by launching again when the connection is unavailable or expired.
- **Suppressed or incomplete chart result:** preserve the warning; it is not a verified empty result. Check the target app's enabled interactions and available synthetic records rather than treating requested scopes as proof of a grant.

## Using this beside an Epic installation

The Epic app does not run inside the Epic server. It is a separate web app opened by a top-level browser launch. The clinician's browser must be able to reach the launch endpoint, callback, frontend, and API; `localhost` refers to that browser's own computer, not the Epic server.

The checked-in Compose setup binds API and frontend ports to `127.0.0.1` and sets the frontend API URL to local addresses. Although the API redirect and frontend-origin settings are configurable, changing only those values does not make this Compose setup reachable from another machine. A site deployment needs a site-approved HTTPS host, reachable frontend/API routing, exact registered callback and Epic issuer, and frontend API settings that point to those reachable URLs. This repository does not provide or verify a general customer-install recipe. The launch is top-level; iframe behavior is unsupported/unverified.

There is an additional current limitation for non-sandbox targets: the ExplanationOfBenefit reader contains a public-Epic-sandbox issuer check. Thus the presence of an `EPIC_ISSUER` setting does not establish that Claims works against a customer Epic endpoint. Claims access and retrieval have not been verified by opening the patient workspace alone.
